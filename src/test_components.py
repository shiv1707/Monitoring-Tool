"""
Test Components Module for AIOps Assistant
Tests all components with environment configuration
"""
import asyncio
import logging
import sys
import os
import importlib.util

logger = logging.getLogger(__name__)

async def test_azure_connectivity():
    """Test connectivity to Azure services"""
    try:
        # Import Azure configuration module directly
        config_path = os.path.join(os.path.dirname(__file__), '..', 'config', 'azure.py')
        spec = importlib.util.spec_from_file_location("aiops_azure_config", config_path)
        if spec and spec.loader:
            azure_config_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(azure_config_module)
            
            azure_client = azure_config_module.get_azure_clients()
            
            # Test basic connectivity
            results = await azure_client.test_connectivity()
            
            # Check if at least resource graph works (which is what we actually use)
            if results.get("resource_graph", {}).get("status") == "success":
                resources_found = results["resource_graph"]["resources_found"]
                logger.info(f"✅ Azure Resource Graph connectivity successful - found {resources_found} resources")
                return True
            else:
                logger.error("❌ Failed to connect to Azure Resource Graph")
                return False
        else:
            raise ImportError("Could not load Azure configuration module")

    except Exception as e:
        logger.error(f"❌ Failed to connect to Azure: {str(e)}")
        return False

async def test_rag_assistant():
    """Test RAG assistant functionality"""
    try:
        # Import RAG assistant
        rag_path = os.path.join(os.path.dirname(__file__), 'rag_bot.py')
        spec = importlib.util.spec_from_file_location("rag_bot", rag_path)
        if spec and spec.loader:
            rag_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(rag_module)
            
            await rag_module.test_rag_assistant()
            logger.info("✅ RAG Assistant test completed")
            return True
        else:
            logger.warning("⚠️  Could not load RAG Assistant module")
            return False
    except Exception as e:
        logger.warning(f"⚠️  RAG Assistant test failed: {str(e)}")
        return False

async def test_sre_agent():
    """Test SRE agent functionality"""
    try:
        # Import SRE agent
        sre_path = os.path.join(os.path.dirname(__file__), 'sre_agent.py')
        spec = importlib.util.spec_from_file_location("sre_agent", sre_path)
        if spec and spec.loader:
            sre_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(sre_module)
            
            await sre_module.test_sre_agent()
            logger.info("✅ SRE Agent test completed")
            return True
        else:
            logger.warning("⚠️  Could not load SRE Agent module")
            return False
    except Exception as e:
        logger.warning(f"⚠️  SRE Agent test failed: {str(e)}")
        return False

async def test_all_components():
    """Test all AIOps Assistant components"""
    logger.info("🔧 Testing AIOps Assistant components...")
    
    results = {}
    
    # Test Azure connectivity (required)
    results["azure_connectivity"] = await test_azure_connectivity()
    if not results["azure_connectivity"]:
        logger.error("❌ Azure connectivity test failed - this is required for the application to work")
        return False
    
    # Test optional components
    results["rag_assistant"] = await test_rag_assistant()
    results["sre_agent"] = await test_sre_agent()
    
    # Summary
    passed = sum(1 for result in results.values() if result)
    total = len(results)
    
    logger.info(f"📊 Component test results: {passed}/{total} passed")
    
    if results["azure_connectivity"]:
        logger.info("✅ All core components tested successfully")
        return True
    else:
        logger.error("❌ Core component tests failed")
        return False

if __name__ == "__main__":
    import asyncio
    
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    asyncio.run(test_all_components())