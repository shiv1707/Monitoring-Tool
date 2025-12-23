import { useState, useEffect } from 'react';
import Layout from '../components/Layout';
import { Card, CardHeader, CardContent } from '../components/Card';
import { StatusBadge, IconBadge, SeverityBadge } from '../components/Badge';
import { Button } from '../components/Button';
import {
  Code,
  GitBranch,
  AlertCircle,
  CheckCircle,
  Clock,
  Terminal,
  FileText,
  Settings,
  Zap,
  RefreshCw
} from 'lucide-react';

interface Pipeline {
  id: string;
  name: string;
  status: 'success' | 'failed' | 'running' | 'pending';
  branch: string;
  lastRun: string;
  duration: string;
  stages: PipelineStage[];
}

interface PipelineStage {
  name: string;
  status: 'success' | 'failed' | 'running' | 'pending';
  duration: string;
  logs?: string[];
}

interface TroubleshootingTip {
  issue: string;
  solution: string;
  severity: 'high' | 'medium' | 'low';
}

export default function DevOpsAssistant() {
  const [pipelines, setPipelines] = useState<Pipeline[]>([]);
  const [selectedPipeline, setSelectedPipeline] = useState<Pipeline | null>(null);
  const [troubleshootingTips, setTroubleshootingTips] = useState<TroubleshootingTip[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Simulate fetching pipeline data
    const fetchPipelines = async () => {
      // Mock data for demonstration
      const mockPipelines: Pipeline[] = [
        {
          id: '1',
          name: 'AIOps-Assistant-CI',
          status: 'failed',
          branch: 'main',
          lastRun: '2025-10-03T10:30:00Z',
          duration: '5m 32s',
          stages: [
            { name: 'Test', status: 'success', duration: '2m 15s' },
            { name: 'Build', status: 'failed', duration: '1m 45s', logs: ['Build failed: Missing dependency', 'npm ERR! peer dep missing'] },
            { name: 'Deploy', status: 'pending', duration: '0s' }
          ]
        },
        {
          id: '2',
          name: 'Frontend-Build',
          status: 'success',
          branch: 'develop',
          lastRun: '2025-10-03T09:15:00Z',
          duration: '3m 20s',
          stages: [
            { name: 'Lint', status: 'success', duration: '45s' },
            { name: 'Test', status: 'success', duration: '1m 30s' },
            { name: 'Build', status: 'success', duration: '1m 5s' }
          ]
        },
        {
          id: '3',
          name: 'Backend-API',
          status: 'running',
          branch: 'feature/new-handler',
          lastRun: '2025-10-03T10:45:00Z',
          duration: '2m 10s',
          stages: [
            { name: 'Test', status: 'success', duration: '1m 20s' },
            { name: 'Build', status: 'running', duration: '50s' },
            { name: 'Deploy', status: 'pending', duration: '0s' }
          ]
        }
      ];

      const mockTips: TroubleshootingTip[] = [
        {
          issue: 'Build failing due to missing dependencies',
          solution: 'Check package.json and run npm install or pip install -r requirements.txt',
          severity: 'high'
        },
        {
          issue: 'Tests timing out',
          solution: 'Increase test timeout values or optimize test performance',
          severity: 'medium'
        },
        {
          issue: 'Deployment stage stuck',
          solution: 'Verify Azure credentials and resource availability',
          severity: 'high'
        }
      ];

      setPipelines(mockPipelines);
      setTroubleshootingTips(mockTips);
      setLoading(false);
    };

    fetchPipelines();
  }, []);

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'success':
        return <IconBadge icon={<CheckCircle className="w-4 h-4" />} variant="success" />;
      case 'failed':
        return <IconBadge icon={<AlertCircle className="w-4 h-4" />} variant="danger" />;
      case 'running':
        return <IconBadge icon={<RefreshCw className="w-4 h-4 animate-spin" />} variant="primary" />;
      case 'pending':
        return <IconBadge icon={<Clock className="w-4 h-4" />} variant="secondary" />;
      default:
        return <IconBadge icon={<Clock className="w-4 h-4" />} variant="secondary" />;
    }
  };

  const getStatusColor = (status: string) => {
    // This function is no longer needed as we use StatusBadge component
    return '';
  };

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'high':
        return 'border-red-200 dark:border-red-700 bg-red-50 dark:bg-red-900/20';
      case 'medium':
        return 'border-yellow-200 dark:border-yellow-700 bg-yellow-50 dark:bg-yellow-900/20';
      case 'low':
        return 'border-blue-200 dark:border-blue-700 bg-blue-50 dark:bg-blue-900/20';
      default:
        return 'border-gray-200 dark:border-gray-700 bg-gray-50 dark:bg-gray-800';
    }
  };

  if (loading) {
    return (
      <Layout>
        <main className="p-6 space-y-6">
          <div className="flex items-center justify-center h-64">
            <div className="text-center">
              <RefreshCw className="w-8 h-8 animate-spin text-blue-500 mx-auto mb-4" />
              <h3 className="text-base font-medium text-gray-900 mb-2">Loading DevOps Data</h3>
              <p className="text-sm text-gray-600">Analyzing pipeline data and generating insights...</p>
            </div>
          </div>
        </main>
      </Layout>
    );
  }

  return (
    <Layout>
      <main className="p-6 space-y-6">
        <div className="flex justify-between items-center mb-6">
          <div></div>
          <div className="flex items-center space-x-3">
            <Button onClick={() => {}} variant="primary" size="sm">
              <RefreshCw className="w-4 h-4 mr-2" />
              Refresh All
            </Button>
            <Button onClick={() => {}} variant="secondary" size="sm">
              <Settings className="w-4 h-4 mr-2" />
              Configure
            </Button>
          </div>
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Pipeline List */}
          <div className="lg:col-span-2">
            <Card variant="elevated" padding="lg">
              <CardHeader
                title="Active Pipelines"
                icon={<GitBranch className="w-5 h-5" />}
              />
              <CardContent>
                <div className="space-y-4">
                  {pipelines.map((pipeline) => (
                    <div
                      key={pipeline.id}
                      className={`p-4 border rounded-xl cursor-pointer transition-all duration-200 hover:shadow-md ${
                        selectedPipeline?.id === pipeline.id
                          ? 'bg-gradient-to-r from-blue-50 to-indigo-50 dark:from-blue-900/20 dark:to-indigo-900/20 border-blue-200 dark:border-blue-800/50 shadow-sm'
                          : 'border-slate-200 hover:border-slate-300'
                      }`}
                      onClick={() => setSelectedPipeline(pipeline)}
                    >
                      <div className="flex items-center justify-between">
                        <div className="flex items-center space-x-3">
                          {getStatusIcon(pipeline.status)}
                          <div>
                            <h3 className="font-semibold text-slate-900 dark:text-white text-sm">{pipeline.name}</h3>
                            <div className="flex items-center space-x-2 mt-1">
                              <span className="text-xs text-slate-600 dark:text-slate-400 flex items-center">
                                <GitBranch className="w-3 h-3 mr-1" />
                                {pipeline.branch}
                              </span>
                              <span className="text-xs text-slate-500 dark:text-slate-400">
                                {new Date(pipeline.lastRun).toLocaleString()}
                              </span>
                            </div>
                          </div>
                        </div>
                        <div className="flex items-center space-x-3">
                          <StatusBadge status={pipeline.status as any} />
                          <div className="text-right">
                            <div className="text-sm font-semibold text-slate-900 dark:text-white">{pipeline.duration}</div>
                            <div className="text-xs text-slate-500 dark:text-slate-400">Duration</div>
                          </div>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>

            {/* Pipeline Details */}
            {selectedPipeline && (
              <Card variant="glass" padding="lg" className="mt-6">
                <CardHeader
                  title={`Pipeline Analysis: ${selectedPipeline.name}`}
                  icon={<Terminal className="w-5 h-5" />}
                />
                <CardContent>
                  <div className="space-y-3">
                    {selectedPipeline.stages.map((stage, index) => (
                      <div key={index} className="flex items-center justify-between p-4 border border-slate-200 dark:border-slate-700 rounded-xl bg-gradient-to-r from-white to-slate-50/50 dark:from-slate-800 dark:to-slate-900/50">
                        <div className="flex items-center space-x-3">
                          {getStatusIcon(stage.status)}
                          <div>
                            <span className="font-semibold text-slate-900 dark:text-white text-sm">{stage.name}</span>
                            <div className="text-xs text-slate-600 dark:text-slate-400">Stage {index + 1}</div>
                          </div>
                        </div>
                        <div className="flex items-center space-x-3">
                          <StatusBadge status={stage.status as any} />
                          <div className="text-right">
                            <div className="text-sm font-semibold text-slate-900 dark:text-white">{stage.duration}</div>
                            <div className="text-xs text-slate-500 dark:text-slate-400">Duration</div>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>

                  {/* Show logs for failed stages */}
                  {selectedPipeline.stages.some(stage => stage.status === 'failed' && stage.logs) && (
                    <div className="mt-6">
                      <div className="flex items-center mb-4">
                        <IconBadge icon={<FileText className="w-4 h-4" />} variant="danger" />
                        <h4 className="text-sm font-semibold text-slate-900 dark:text-white ml-3">Error Diagnostics</h4>
                      </div>
                      <div className="bg-slate-50 dark:bg-slate-900 text-slate-900 dark:text-emerald-400 p-4 rounded-xl font-mono text-xs shadow-lg">
                        {selectedPipeline.stages
                          .filter(stage => stage.status === 'failed' && stage.logs)
                          .map((stage, stageIndex) => (
                            <div key={stageIndex} className="mb-3 last:mb-0">
                              <div className="text-red-400 font-semibold mb-2 flex items-center">
                                <span className="bg-red-500/20 px-2 py-1 rounded text-xs mr-2">FAILED</span>
                                Stage: {stage.name}
                              </div>
                              <div className="pl-3 border-l-2 border-red-500/30">
                                {stage.logs?.map((log, logIndex) => (
                                  <div key={logIndex} className="mb-1 text-slate-700 dark:text-slate-300">{log}</div>
                                ))}
                              </div>
                            </div>
                          ))}
                      </div>
                    </div>
                  )}
                </CardContent>
              </Card>
            )}
          </div>

          {/* Troubleshooting Tips */}
          <div className="space-y-6">
            {/* Quick Actions */}
            <Card variant="elevated" padding="lg">
              <CardHeader
                title="Quick Actions"
                icon={<Settings className="w-5 h-5" />}
              />
              <CardContent>
                <div className="space-y-3">
                  <Button onClick={() => {}} variant="primary" fullWidth>
                    <RefreshCw className="w-4 h-4 mr-2" />
                    Retry Failed Pipeline
                  </Button>
                  <Button onClick={() => {}} variant="success" fullWidth>
                    <FileText className="w-4 h-4 mr-2" />
                    View Full Logs
                  </Button>
                  <Button onClick={() => {}} variant="warning" fullWidth>
                    <Zap className="w-4 h-4 mr-2" />
                    Run Diagnostics
                  </Button>
                </div>
              </CardContent>
            </Card>

            <Card variant="default" padding="lg">
              <CardHeader
                title="Smart Diagnostics"
                icon={<Zap className="w-5 h-5 text-white" />}
              />
              <CardContent>
                <div className="space-y-4">
                  {troubleshootingTips.map((tip, index) => (
                    <div key={index} className={`p-4 border rounded-lg ${getSeverityColor(tip.severity)}`}>
                      <div className="flex items-start space-x-3">
                        <IconBadge
                          icon={<AlertCircle className="w-4 h-4" />}
                          variant={tip.severity === 'high' ? 'danger' : tip.severity === 'medium' ? 'warning' : 'primary'}
                        />
                        <div className="flex-1">
                          <h4 className="font-medium text-gray-900 dark:text-white text-sm">{tip.issue}</h4>
                          <p className="text-gray-700 dark:text-gray-300 text-sm mt-1 leading-relaxed">{tip.solution}</p>
                          <div className="flex items-center justify-between mt-3">
                            <SeverityBadge severity={tip.severity as any} />
                            <Button onClick={() => {}} variant="primary" size="sm">
                              Apply Fix →
                            </Button>
                          </div>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      </main>
    </Layout>
  );
}