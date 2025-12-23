import { useState, useEffect } from 'react'
import Layout from '../components/Layout'
import { Card, CardHeader, CardContent } from '../components/Card'
import { StatusBadge } from '../components/Badge'
import { Play, Square, RefreshCw, Activity, Database, AlertTriangle, GitBranch, Cloud, BarChart3, FileText, Settings } from 'lucide-react'

interface PipelineConfig {
  devopsPipeline: boolean
  devopsChanges: boolean
  cloudLogs: boolean
  cloudActivity: boolean
  cloudMetrics: boolean
}

export default function Pipeline() {
  const [status, setStatus] = useState<{
    running: boolean;
    lastRun: string | null;
    stats: { processed_count?: number; error_count?: number }
  }>({ running: false, lastRun: null, stats: {} })
  const [logs, setLogs] = useState<{ timestamp: string; message: string }[]>([])
  const [config, setConfig] = useState<PipelineConfig>({
    devopsPipeline: true,
    devopsChanges: true,
    cloudLogs: true,
    cloudActivity: true,
    cloudMetrics: true
  })

  useEffect(() => {
    fetchStatus()
    fetchLogs()
  }, [])

  const fetchStatus = async () => {
    try {
      const response = await fetch('/api/v1/pipeline/status')
      const data = await response.json()
      setStatus(data)
    } catch (error) {
      console.error('Failed to fetch status')
    }
  }

  const fetchLogs = async () => {
    try {
      const response = await fetch('/api/v1/pipeline/logs')
      const data = await response.json()
      setLogs(data.logs || [])
    } catch (error) {
      console.error('Failed to fetch logs')
    }
  }

  const startPipeline = async () => {
    try {
      await fetch('/api/v1/pipeline/start', { method: 'POST' })
      fetchStatus()
    } catch (error) {
      alert('Failed to start pipeline')
    }
  }

  const stopPipeline = async () => {
    try {
      await fetch('/api/v1/pipeline/stop', { method: 'POST' })
      fetchStatus()
    } catch (error) {
      alert('Failed to stop pipeline')
    }
  }

  const updateConfig = (key: keyof PipelineConfig, value: boolean) => {
    setConfig(prev => ({ ...prev, [key]: value }))
  }

  const saveConfig = async () => {
    try {
      await fetch('/api/v1/pipeline/config', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(config)
      })
      alert('Configuration saved successfully!')
    } catch (error) {
      alert('Failed to save configuration')
    }
  }

  const breadcrumbs = [
    { label: 'Dashboard', href: '/' },
    { label: 'Pipeline', href: '/pipeline' }
  ]

  return (
    <Layout>
      <main className="p-6 space-y-6">
        <div className="flex justify-between items-center mb-6">
          <div></div>
          <div className="flex items-center space-x-3">
            <Database className="w-5 h-5 text-slate-600 dark:text-slate-400" />
            <button
              onClick={fetchStatus}
              className="flex items-center space-x-2 px-4 py-2 bg-gradient-to-r from-blue-600 to-indigo-600 text-white rounded-lg font-semibold shadow-lg hover:shadow-xl transition-all duration-200 transform hover:-translate-y-0.5"
            >
              <RefreshCw className="w-4 h-4" />
              <span>Refresh</span>
            </button>
          </div>
        </div>

        {/* Pipeline Status Card */}
        <Card variant="glass">
          <CardHeader
            title="Pipeline Control"
            icon={<Activity className="w-5 h-5" />}
          />
          <CardContent>
            <div className="flex justify-between items-center mb-6">
              <div className="flex items-center space-x-3">
                <StatusBadge
                  status={status.running ? 'running' : 'pending'}
                />
                <span className="font-medium text-slate-700 dark:text-slate-300">
                  Pipeline is {status.running ? 'running' : 'stopped'}
                </span>
              </div>
              <div className="flex space-x-3">
                <button
                  onClick={startPipeline}
                  disabled={status.running}
                  className="flex items-center space-x-2 px-4 py-2 bg-gradient-to-r from-green-600 to-emerald-700 text-white rounded-lg font-semibold shadow-lg hover:shadow-xl transition-all duration-200 transform hover:-translate-y-0.5 disabled:opacity-50 disabled:cursor-not-allowed disabled:transform-none"
                >
                  <Play className="w-4 h-4" />
                  <span>Start</span>
                </button>
                <button
                  onClick={stopPipeline}
                  disabled={!status.running}
                  className="flex items-center space-x-2 px-4 py-2 bg-gradient-to-r from-red-600 to-rose-700 text-white rounded-lg font-semibold shadow-lg hover:shadow-xl transition-all duration-200 transform hover:-translate-y-0.5 disabled:opacity-50 disabled:cursor-not-allowed disabled:transform-none"
                >
                  <Square className="w-4 h-4" />
                  <span>Stop</span>
                </button>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <div className="bg-gradient-to-br from-blue-50 to-indigo-50 dark:from-blue-900/20 dark:to-indigo-900/20 rounded-xl p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <div className="text-xl font-bold text-blue-600 dark:text-blue-400">{status.stats?.processed_count || 0}</div>
                    <div className="text-sm font-medium text-blue-600/70 dark:text-blue-400/70">Events Processed</div>
                  </div>
                  <div className="p-3 bg-blue-100 dark:bg-blue-800/50 rounded-lg">
                    <Database className="w-6 h-6 text-blue-600 dark:text-blue-400" />
                  </div>
                </div>
              </div>

              <div className="bg-gradient-to-br from-red-50 to-rose-50 dark:from-red-900/20 dark:to-rose-900/20 rounded-xl p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <div className="text-xl font-bold text-red-600 dark:text-red-400">{status.stats?.error_count || 0}</div>
                    <div className="text-sm font-medium text-red-600/70 dark:text-red-400/70">Errors</div>
                  </div>
                  <div className="p-3 bg-red-100 dark:bg-red-800/50 rounded-lg">
                    <AlertTriangle className="w-6 h-6 text-red-600 dark:text-red-400" />
                  </div>
                </div>
              </div>

              <div className="bg-gradient-to-br from-green-50 to-emerald-50 dark:from-green-900/20 dark:to-emerald-900/20 rounded-xl p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <div className="text-xl font-bold text-green-700 dark:text-green-400">
                      {status.running ? 'Active' : 'Inactive'}
                    </div>
                    <div className="text-sm font-medium text-green-700/70 dark:text-green-400/70">Status</div>
                  </div>
                  <div className="p-3 bg-green-100 dark:bg-green-800/50 rounded-lg">
                    <Activity className="w-6 h-6 text-green-600 dark:text-green-400" />
                  </div>
                </div>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Pipeline Configuration Card */}
        <Card variant="elevated">
          <CardHeader
            title="Data Sources Configuration"
            icon={<Settings className="w-5 h-5" />}
          />
          <CardContent>
            <div className="space-y-6">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {/* DevOps Sources */}
                <div className="space-y-4">
                  <h3 className="text-lg font-semibold text-slate-900 dark:text-white flex items-center">
                    <GitBranch className="w-5 h-5 mr-2 text-green-600 dark:text-green-400" />
                    DevOps Sources
                  </h3>

                  <div className="space-y-3">
                    <div className="flex items-center">
                      <label className="flex items-center space-x-3 cursor-pointer">
                        <input
                          type="checkbox"
                          checked={config.devopsPipeline}
                          onChange={(e) => updateConfig('devopsPipeline', e.target.checked)}
                          className="w-4 h-4 text-green-600 bg-gray-100 border-gray-300 rounded focus:ring-green-500 dark:focus:ring-green-600 dark:ring-offset-gray-800 focus:ring-2 dark:bg-gray-700 dark:border-gray-600"
                        />
                        <GitBranch className="w-4 h-4 text-green-600 dark:text-green-400" />
                        <span className="text-sm font-medium text-slate-700 dark:text-slate-300">DevOps Pipeline Events</span>
                      </label>
                    </div>

                    <div className="flex items-center">
                      <label className="flex items-center space-x-3 cursor-pointer">
                        <input
                          type="checkbox"
                          checked={config.devopsChanges}
                          onChange={(e) => updateConfig('devopsChanges', e.target.checked)}
                          className="w-4 h-4 text-green-600 bg-gray-100 border-gray-300 rounded focus:ring-green-500 dark:focus:ring-green-600 dark:ring-offset-gray-800 focus:ring-2 dark:bg-gray-700 dark:border-gray-600"
                        />
                        <FileText className="w-4 h-4 text-green-600 dark:text-green-400" />
                        <span className="text-sm font-medium text-slate-700 dark:text-slate-300">DevOps Changes</span>
                      </label>
                    </div>
                  </div>
                </div>

                {/* Cloud Sources */}
                <div className="space-y-4">
                  <h3 className="text-lg font-semibold text-slate-900 dark:text-white flex items-center">
                    <Cloud className="w-5 h-5 mr-2 text-blue-600 dark:text-blue-400" />
                    Cloud Sources
                  </h3>

                  <div className="space-y-3">
                    <div className="flex items-center">
                      <label className="flex items-center space-x-3 cursor-pointer">
                        <input
                          type="checkbox"
                          checked={config.cloudLogs}
                          onChange={(e) => updateConfig('cloudLogs', e.target.checked)}
                          className="w-4 h-4 text-blue-600 bg-gray-100 border-gray-300 rounded focus:ring-blue-500 dark:focus:ring-blue-600 dark:ring-offset-gray-800 focus:ring-2 dark:bg-gray-700 dark:border-gray-600"
                        />
                        <FileText className="w-4 h-4 text-blue-600 dark:text-blue-400" />
                        <span className="text-sm font-medium text-slate-700 dark:text-slate-300">Cloud Logs</span>
                      </label>
                    </div>

                    <div className="flex items-center">
                      <label className="flex items-center space-x-3 cursor-pointer">
                        <input
                          type="checkbox"
                          checked={config.cloudActivity}
                          onChange={(e) => updateConfig('cloudActivity', e.target.checked)}
                          className="w-4 h-4 text-blue-600 bg-gray-100 border-gray-300 rounded focus:ring-blue-500 dark:focus:ring-blue-600 dark:ring-offset-gray-800 focus:ring-2 dark:bg-gray-700 dark:border-gray-600"
                        />
                        <Activity className="w-4 h-4 text-blue-600 dark:text-blue-400" />
                        <span className="text-sm font-medium text-slate-700 dark:text-slate-300">Cloud Activity</span>
                      </label>
                    </div>

                    <div className="flex items-center">
                      <label className="flex items-center space-x-3 cursor-pointer">
                        <input
                          type="checkbox"
                          checked={config.cloudMetrics}
                          onChange={(e) => updateConfig('cloudMetrics', e.target.checked)}
                          className="w-4 h-4 text-blue-600 bg-gray-100 border-gray-300 rounded focus:ring-blue-500 dark:focus:ring-blue-600 dark:ring-offset-gray-800 focus:ring-2 dark:bg-gray-700 dark:border-gray-600"
                        />
                        <BarChart3 className="w-4 h-4 text-blue-600 dark:text-blue-400" />
                        <span className="text-sm font-medium text-slate-700 dark:text-slate-300">Cloud Metrics</span>
                      </label>
                    </div>
                  </div>
                </div>
              </div>

              <div className="flex justify-end pt-4 border-t border-slate-200 dark:border-slate-700">
                <button
                  onClick={saveConfig}
                  className="flex items-center space-x-2 px-6 py-2 bg-gradient-to-r from-blue-600 to-indigo-600 text-white rounded-lg font-semibold shadow-lg hover:shadow-xl transition-all duration-200 transform hover:-translate-y-0.5"
                >
                  <Settings className="w-4 h-4" />
                  <span>Save Configuration</span>
                </button>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Logs Card */}
        <Card variant="elevated">
          <CardHeader
            title="Recent Logs"
            icon={<RefreshCw className="w-5 h-5" />}
          />
          <CardContent>
            <div className="bg-slate-50 dark:bg-slate-900 rounded-xl p-4 h-64 overflow-y-auto font-mono text-sm border border-slate-200 dark:border-slate-700">
              {logs.length > 0 ? (
                logs.map((log, index) => (
                  <div key={index} className="mb-2 text-green-600 dark:text-green-400">
                    <span className="text-slate-600 dark:text-slate-400">{log.timestamp}</span> - <span className="text-slate-900 dark:text-white">{log.message}</span>
                  </div>
                ))
              ) : (
                <div className="text-slate-500 dark:text-slate-400 flex items-center justify-center h-full">
                  No logs available
                </div>
              )}
            </div>
          </CardContent>
        </Card>

      </main>
    </Layout>
  )
}