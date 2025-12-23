"""
RAG (Retrieval-Augmented Generation) Assistant Bot for AIOps Assistant
Provides intelligent text and voice assistance using Azure OpenAI and Cognitive Search
Searches through ingested logs, metrics, and Azure documentation for insights
"""
import asyncio
import logging
from datetime import datetime
from typing import Dict, Any, List, Optional
import json
import os
from azure.identity import DefaultAzureCredential
from azure.search.documents import SearchClient
from azure.search.documents.models import QueryType
from azure.cognitiveservices.speech import SpeechConfig, SpeechRecognizer, AudioConfig
from azure.cognitiveservices.speech.audio import AudioInputStream
import openai

logger = logging.getLogger(__name__)

class RAGAssistant:
    """
    RAG-based AI assistant that provides intelligent responses
    using Azure OpenAI and searches through AIOps data
    """
    
    def __init__(self):
        """Initialize RAG assistant with Azure services"""
        self.credential = DefaultAzureCredential()
        
        # Azure OpenAI configuration
        self.openai_endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
        self.openai_api_key = os.getenv("AZURE_OPENAI_API_KEY")
        self.openai_deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-4")
        
        # Azure Cognitive Search configuration
        self.search_endpoint = os.getenv("AZURE_SEARCH_ENDPOINT")
        self.search_api_key = os.getenv("AZURE_SEARCH_API_KEY")
        self.search_index = os.getenv("AZURE_SEARCH_INDEX_NAME", "aiops-knowledge")
        
        # Azure Speech Services configuration
        self.speech_key = os.getenv("AZURE_SPEECH_KEY")
        self.speech_region = os.getenv("AZURE_SPEECH_REGION")
        
        # Initialize clients
        self.search_client = None
        self.openai_client = None
        self.speech_config = None
        
        # Initialize OpenAI client
        if self.openai_endpoint and self.openai_api_key:
            openai.api_type = "azure"
            openai.api_base = self.openai_endpoint
            openai.api_key = self.openai_api_key
            openai.api_version = "2023-12-01-preview"
        
        # Initialize search client
        if self.search_endpoint:
            self.search_client = SearchClient(
                endpoint=self.search_endpoint,
                index_name=self.search_index,
                credential=self.credential if not self.search_api_key else self.search_api_key
            )
        
        # Initialize speech services
        if self.speech_key and self.speech_region:
            self.speech_config = SpeechConfig(
                subscription=self.speech_key,
                region=self.speech_region
            )
            self.speech_config.speech_recognition_language = "en-US"
        
        logger.info("RAG Assistant initialized")
    
    async def search_knowledge_base(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Search the knowledge base for relevant information"""
        try:
            if not self.search_client:
                logger.warning("Search client not initialized")
                return []
            
            # Perform semantic search
            search_results = self.search_client.search(
                search_text=query,
                query_type=QueryType.SEMANTIC,
                semantic_configuration_name="default",
                top=top_k,
                include_total_count=True
            )
            
            # Process search results
            results = []
            for result in search_results:
                results.append({
                    "content": result.get("content", ""),
                    "title": result.get("title", ""),
                    "source": result.get("source", ""),
                    "score": result.get("@search.score", 0),
                    "highlights": result.get("@search.highlights", {}),
                    "timestamp": result.get("timestamp", "")
                })
            
            logger.info(f"Found {len(results)} relevant documents for query: {query[:100]}")
            return results
            
        except Exception as e:
            logger.error(f"Error searching knowledge base: {str(e)}")
            return []
    
    async def generate_response(self, query: str, context_documents: List[Dict[str, Any]]) -> str:
        """Generate AI response using Azure OpenAI with retrieved context"""
        try:
            # Build context from retrieved documents
            context = "\n\n".join([
                f"Source: {doc['source']}\nTitle: {doc['title']}\nContent: {doc['content'][:500]}..."
                for doc in context_documents[:3]  # Use top 3 documents
            ])
            
            # Create system prompt
            system_prompt = """
            You are an expert Azure AIOps assistant. You help users with Azure monitoring, 
            troubleshooting, and operations. Use the provided context from Azure logs, metrics, 
            and documentation to give accurate, helpful responses.
            
            Guidelines:
            - Focus on actionable insights and recommendations
            - Reference specific Azure services and best practices
            - If the context doesn't contain relevant information, say so clearly
            - Provide step-by-step guidance when appropriate
            - Include relevant Azure CLI commands or PowerShell scripts when helpful
            """
            
            # Create user prompt with context
            user_prompt = f"""
            Context from Azure monitoring data and documentation:
            {context}
            
            User Question: {query}
            
            Please provide a helpful response based on the context above.
            """
            
            # Generate response using Azure OpenAI
            response = await asyncio.to_thread(
                openai.ChatCompletion.create,
                engine=self.openai_deployment,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                max_tokens=1000,
                top_p=0.9
            )
            
            generated_text = response.choices[0].message.content.strip()
            
            # Add source references
            if context_documents:
                sources = "\n\nSources:\n" + "\n".join([
                    f"- {doc['title']} ({doc['source']})"
                    for doc in context_documents[:3]
                ])
                generated_text += sources
            
            return generated_text
            
        except Exception as e:
            logger.error(f"Error generating AI response: {str(e)}")
            return (
                "I apologize, but I'm having trouble generating a response right now. "
                "Please try again later or contact support if the issue persists."
            )
    
    async def process_text_query(self, query: str) -> Dict[str, Any]:
        """Process a text query and return AI response with sources"""
        try:
            logger.info(f"Processing text query: {query[:100]}")
            
            # Search for relevant context
            context_documents = await self.search_knowledge_base(query)
            
            # Generate AI response
            response = await self.generate_response(query, context_documents)
            
            return {
                "query": query,
                "response": response,
                "sources": context_documents,
                "timestamp": datetime.utcnow().isoformat(),
                "type": "text"
            }
            
        except Exception as e:
            logger.error(f"Error processing text query: {str(e)}")
            return {
                "query": query,
                "response": "I encountered an error processing your request. Please try again.",
                "sources": [],
                "timestamp": datetime.utcnow().isoformat(),
                "type": "text",
                "error": str(e)
            }
    
    async def process_voice_query(self, audio_data: bytes) -> Dict[str, Any]:
        """Process a voice query by converting speech to text, then processing"""
        try:
            if not self.speech_config:
                return {
                    "error": "Speech services not configured",
                    "response": "Voice queries are not available. Please use text input.",
                    "timestamp": datetime.utcnow().isoformat(),
                    "type": "voice"
                }
            
            logger.info("Processing voice query")
            
            # Convert speech to text
            text_query = await self.speech_to_text(audio_data)
            
            if not text_query:
                return {
                    "error": "Could not transcribe audio",
                    "response": "I couldn't understand your voice query. Please try again or use text input.",
                    "timestamp": datetime.utcnow().isoformat(),
                    "type": "voice"
                }
            
            # Process as text query
            result = await self.process_text_query(text_query)
            result["type"] = "voice"
            result["transcribed_text"] = text_query
            
            return result
            
        except Exception as e:
            logger.error(f"Error processing voice query: {str(e)}")
            return {
                "error": str(e),
                "response": "I encountered an error processing your voice query. Please try text input.",
                "timestamp": datetime.utcnow().isoformat(),
                "type": "voice"
            }
    
    async def speech_to_text(self, audio_data: bytes) -> Optional[str]:
        """Convert speech audio to text using Azure Speech Services"""
        try:
            # Create audio input stream from bytes
            audio_input = AudioInputStream.create_from_stream(audio_data)
            audio_config = AudioConfig.from_stream_input(audio_input)
            
            # Create speech recognizer
            speech_recognizer = SpeechRecognizer(
                speech_config=self.speech_config,
                audio_config=audio_config
            )
            
            # Perform recognition
            result = await asyncio.to_thread(speech_recognizer.recognize_once)
            
            if result.reason == speechsdk.ResultReason.RecognizedSpeech:
                return result.text
            else:
                logger.warning(f"Speech recognition failed: {result.reason}")
                return None
                
        except Exception as e:
            logger.error(f"Error in speech to text conversion: {str(e)}")
            return None
    
    async def process_query(self, query: str, query_type: str = "text") -> str:
        """Main method to process queries (for API compatibility)"""
        try:
            if query_type == "text":
                result = await self.process_text_query(query)
                return result["response"]
            else:
                # For now, treat everything as text
                result = await self.process_text_query(query)
                return result["response"]
                
        except Exception as e:
            logger.error(f"Error processing query: {str(e)}")
            return "I encountered an error processing your request. Please try again."
    
    async def get_suggested_queries(self) -> List[str]:
        """Get suggested queries based on common AIOps scenarios"""
        return [
            "What Azure resources are currently unhealthy?",
            "Show me recent alerts and their resolutions",
            "How can I optimize my Azure costs?",
            "What are the most common errors in my application logs?",
            "How do I set up monitoring for my web app?",
            "What's the current status of my virtual machines?",
            "How can I improve my application's performance?",
            "Show me security recommendations for my resources",
            "What storage accounts need attention?",
            "How do I configure auto-scaling for my services?"
        ]
    
    def get_capabilities(self) -> Dict[str, Any]:
        """Get assistant capabilities and configuration status"""
        return {
            "text_queries": True,
            "voice_queries": self.speech_config is not None,
            "knowledge_search": self.search_client is not None,
            "ai_generation": self.openai_endpoint is not None,
            "features": [
                "Azure resource monitoring insights",
                "Log analysis and troubleshooting",
                "Best practices recommendations",
                "Step-by-step guidance",
                "Azure CLI and PowerShell examples"
            ]
        }

async def test_rag_assistant():
    """Test RAG assistant functionality"""
    logger.info("Testing RAG assistant from environment configuration")
    
    try:
        assistant = RAGAssistant()
        capabilities = assistant.get_capabilities()
        logger.info(f"RAG Assistant capabilities: {capabilities}")
        
        # Test with a simple query
        test_query = "What are the available Azure services?"
        result = await assistant.process_text_query(test_query)
        logger.info(f"Test query successful: {result['response'][:100]}...")
        
        return capabilities
    except Exception as e:
        logger.error(f"RAG assistant test failed: {str(e)}")
        raise

# For testing purposes
if __name__ == "__main__":
    async def main():
        await test_rag_assistant()
    
    asyncio.run(main())