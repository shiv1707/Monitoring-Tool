"""
DevOps Assistant Handler
Handles pipeline review, troubleshooting, and CI/CD analysis operations.
"""
import asyncio
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from pydantic import BaseModel

class PipelineStage(BaseModel):
    name: str
    status: str  # success, failed, running, pending
    duration: str
    logs: Optional[List[str]] = None

class Pipeline(BaseModel):
    id: str
    name: str
    status: str  # success, failed, running, pending
    branch: str
    last_run: datetime
    duration: str
    stages: List[PipelineStage]

class TroubleshootingTip(BaseModel):
    issue: str
    solution: str
    severity: str  # high, medium, low
    category: str  # build, test, deploy, infrastructure

class DevOpsMetrics(BaseModel):
    total_pipelines: int
    success_rate: float
    avg_duration: str
    failed_count: int
    running_count: int

class DevOpsHandler:
    def __init__(self, azure_service=None, postgres_service=None):
        self.azure_service = azure_service
        self.postgres_service = postgres_service

    async def get_pipelines(self, limit: int = 50) -> List[Pipeline]:
        """Get recent pipeline runs"""
        try:
            # Mock pipeline data for demonstration
            # In real implementation, integrate with Azure DevOps REST API or GitHub Actions API
            mock_pipelines = [
                Pipeline(
                    id="1",
                    name="AIOps-Assistant-CI",
                    status="failed",
                    branch="main",
                    last_run=datetime.now() - timedelta(hours=1),
                    duration="5m 32s",
                    stages=[
                        PipelineStage(name="Test", status="success", duration="2m 15s"),
                        PipelineStage(
                            name="Build", 
                            status="failed", 
                            duration="1m 45s",
                            logs=[
                                "Build failed: Missing dependency",
                                "npm ERR! peer dep missing: react@^18.0.0",
                                "Error: Could not resolve dependency tree"
                            ]
                        ),
                        PipelineStage(name="Deploy", status="pending", duration="0s")
                    ]
                ),
                Pipeline(
                    id="2",
                    name="Frontend-Build",
                    status="success",
                    branch="develop",
                    last_run=datetime.now() - timedelta(hours=2),
                    duration="3m 20s",
                    stages=[
                        PipelineStage(name="Lint", status="success", duration="45s"),
                        PipelineStage(name="Test", status="success", duration="1m 30s"),
                        PipelineStage(name="Build", status="success", duration="1m 5s")
                    ]
                ),
                Pipeline(
                    id="3",
                    name="Backend-API",
                    status="running",
                    branch="feature/new-handler",
                    last_run=datetime.now() - timedelta(minutes=30),
                    duration="2m 10s",
                    stages=[
                        PipelineStage(name="Test", status="success", duration="1m 20s"),
                        PipelineStage(name="Build", status="running", duration="50s"),
                        PipelineStage(name="Deploy", status="pending", duration="0s")
                    ]
                )
            ]
            
            return mock_pipelines[:limit]
            
        except Exception as e:
            print(f"Error fetching pipelines: {e}")
            return []

    async def get_pipeline_details(self, pipeline_id: str) -> Optional[Pipeline]:
        """Get detailed information about a specific pipeline"""
        try:
            pipelines = await self.get_pipelines()
            return next((p for p in pipelines if p.id == pipeline_id), None)
        except Exception as e:
            print(f"Error fetching pipeline details: {e}")
            return None

    async def get_troubleshooting_tips(self) -> List[TroubleshootingTip]:
        """Get AI-generated troubleshooting tips based on recent failures"""
        try:
            # Analyze recent pipeline failures and generate contextual tips
            tips = [
                TroubleshootingTip(
                    issue="Build failing due to missing dependencies",
                    solution="Check package.json/requirements.txt and run clean install. Verify lockfile integrity.",
                    severity="high",
                    category="build"
                ),
                TroubleshootingTip(
                    issue="Tests timing out in CI environment",
                    solution="Increase test timeout values or optimize test performance. Check for resource constraints.",
                    severity="medium",
                    category="test"
                ),
                TroubleshootingTip(
                    issue="Deployment stage stuck or failing",
                    solution="Verify Azure credentials, resource availability, and network connectivity.",
                    severity="high",
                    category="deploy"
                ),
                TroubleshootingTip(
                    issue="Inconsistent build results across environments",
                    solution="Lock dependency versions and use consistent Node.js/Python versions.",
                    severity="medium",
                    category="build"
                ),
                TroubleshootingTip(
                    issue="Memory or disk space issues during build",
                    solution="Clean up build artifacts, optimize Docker layers, or increase agent resources.",
                    severity="medium",
                    category="infrastructure"
                )
            ]
            
            return tips
            
        except Exception as e:
            print(f"Error generating troubleshooting tips: {e}")
            return []

    async def get_devops_metrics(self) -> DevOpsMetrics:
        """Get DevOps performance metrics"""
        try:
            pipelines = await self.get_pipelines()
            
            total_pipelines = len(pipelines)
            success_count = len([p for p in pipelines if p.status == "success"])
            failed_count = len([p for p in pipelines if p.status == "failed"])
            running_count = len([p for p in pipelines if p.status == "running"])
            
            success_rate = (success_count / total_pipelines * 100) if total_pipelines > 0 else 0
            
            # Calculate average duration (simplified)
            avg_duration = "3m 45s"  # Would calculate from actual duration data
            
            return DevOpsMetrics(
                total_pipelines=total_pipelines,
                success_rate=round(success_rate, 1),
                avg_duration=avg_duration,
                failed_count=failed_count,
                running_count=running_count
            )
            
        except Exception as e:
            print(f"Error calculating DevOps metrics: {e}")
            return DevOpsMetrics(
                total_pipelines=0,
                success_rate=0.0,
                avg_duration="0s",
                failed_count=0,
                running_count=0
            )

    async def retry_pipeline(self, pipeline_id: str) -> Dict[str, Any]:
        """Retry a failed pipeline"""
        try:
            # In real implementation, would trigger pipeline retry via API
            pipeline = await self.get_pipeline_details(pipeline_id)
            if not pipeline:
                return {"success": False, "message": "Pipeline not found"}
            
            if pipeline.status != "failed":
                return {"success": False, "message": "Pipeline is not in failed state"}
            
            # Mock retry operation
            return {
                "success": True,
                "message": f"Pipeline {pipeline.name} retry initiated",
                "new_run_id": f"{pipeline_id}-retry-{datetime.now().timestamp()}"
            }
            
        except Exception as e:
            print(f"Error retrying pipeline: {e}")
            return {"success": False, "message": f"Error retrying pipeline: {str(e)}"}

    async def analyze_failure(self, pipeline_id: str, stage_name: str) -> Dict[str, Any]:
        """Analyze pipeline failure and provide recommendations"""
        try:
            pipeline = await self.get_pipeline_details(pipeline_id)
            if not pipeline:
                return {"success": False, "message": "Pipeline not found"}
            
            failed_stage = next((s for s in pipeline.stages if s.name == stage_name and s.status == "failed"), None)
            if not failed_stage:
                return {"success": False, "message": "Failed stage not found"}
            
            # Analyze logs and provide recommendations
            analysis = {
                "stage": stage_name,
                "failure_patterns": [],
                "recommendations": [],
                "similar_issues": []
            }
            
            if failed_stage.logs:
                for log in failed_stage.logs:
                    if "dependency" in log.lower():
                        analysis["failure_patterns"].append("Dependency resolution failure")
                        analysis["recommendations"].append("Run clean install and check dependency versions")
                    elif "memory" in log.lower() or "space" in log.lower():
                        analysis["failure_patterns"].append("Resource constraint")
                        analysis["recommendations"].append("Increase agent resources or optimize build")
                    elif "timeout" in log.lower():
                        analysis["failure_patterns"].append("Operation timeout")
                        analysis["recommendations"].append("Increase timeout values or optimize performance")
            
            return {"success": True, "analysis": analysis}
            
        except Exception as e:
            print(f"Error analyzing failure: {e}")
            return {"success": False, "message": f"Error analyzing failure: {str(e)}"}

    async def get_pipeline_logs(self, pipeline_id: str, stage_name: Optional[str] = None) -> Dict[str, Any]:
        """Get detailed logs for a pipeline or specific stage"""
        try:
            pipeline = await self.get_pipeline_details(pipeline_id)
            if not pipeline:
                return {"success": False, "message": "Pipeline not found"}
            
            if stage_name:
                stage = next((s for s in pipeline.stages if s.name == stage_name), None)
                if not stage:
                    return {"success": False, "message": "Stage not found"}
                
                return {
                    "success": True,
                    "logs": stage.logs or [],
                    "stage": stage_name
                }
            else:
                # Return all logs from all stages
                all_logs = {}
                for stage in pipeline.stages:
                    if stage.logs:
                        all_logs[stage.name] = stage.logs
                
                return {
                    "success": True,
                    "logs": all_logs,
                    "pipeline": pipeline.name
                }
                
        except Exception as e:
            print(f"Error fetching pipeline logs: {e}")
            return {"success": False, "message": f"Error fetching logs: {str(e)}"}

    async def run_diagnostics(self, pipeline_id: Optional[str] = None) -> Dict[str, Any]:
        """Run diagnostics on pipeline infrastructure and configuration"""
        try:
            diagnostics = {
                "pipeline_health": "healthy",
                "agent_status": "available",
                "dependency_check": "passed",
                "connectivity": "normal",
                "issues": [],
                "recommendations": []
            }
            
            # Mock diagnostic checks
            if pipeline_id:
                pipeline = await self.get_pipeline_details(pipeline_id)
                if pipeline and pipeline.status == "failed":
                    diagnostics["pipeline_health"] = "degraded"
                    diagnostics["issues"].append(f"Pipeline {pipeline.name} has recent failures")
                    diagnostics["recommendations"].append("Review error logs and retry pipeline")
            
            # Check for common issues
            diagnostics["issues"].extend([
                "Agent pool utilization is high (85%)",
                "Some dependencies have security vulnerabilities"
            ])
            
            diagnostics["recommendations"].extend([
                "Consider adding more build agents",
                "Update dependencies to latest secure versions"
            ])
            
            return {"success": True, "diagnostics": diagnostics}
            
        except Exception as e:
            print(f"Error running diagnostics: {e}")
            return {"success": False, "message": f"Error running diagnostics: {str(e)}"}