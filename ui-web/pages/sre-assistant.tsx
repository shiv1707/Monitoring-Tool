import { useState, useEffect } from 'react'
import Layout from '../components/Layout'
import { Card, CardHeader, CardContent } from '../components/Card'
import { SeverityBadge } from '../components/Badge'
import { AlertCircle, Search, FileText, Shield, Brain, RefreshCw } from 'lucide-react'

interface Alert {
  id: string
  name: string
  resource: string
  timestamp: string
  severity: 'Critical' | 'Warning' | 'Info'
}

export default function SREAssistant() {
  const [alerts, setAlerts] = useState<Alert[]>([])
  const [selectedAlert, setSelectedAlert] = useState<Alert | null>(null)
  const [rca, setRca] = useState('')
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    fetchAlerts()
  }, [])

  const fetchAlerts = async () => {
    try {
      const response = await fetch('/api/v1/sre/alerts')
      const data = await response.json()
      setAlerts(data.alerts || [])
    } catch (error) {
      console.error('Failed to fetch alerts')
    }
  }

  const generateRCA = async (alert: Alert) => {
    setSelectedAlert(alert)
    setLoading(true)
    setRca('')
    
    try {
      const response = await fetch('/api/v1/sre/rca', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ alert_id: alert.id, alert_data: alert })
      })
      const data = await response.json()
      setRca(data.rca || 'Unable to generate RCA')
    } catch (error) {
      setRca('Error generating RCA')
    } finally {
      setLoading(false)
    }
  }

  const breadcrumbs = [
    { label: 'Dashboard', href: '/' },
    { label: 'SRE Assistant', href: '/sre-assistant' }
  ]

  return (
    <Layout>
      <main className="p-6 space-y-6">
        <div className="flex justify-between items-center mb-6">
          <div></div>
          <div className="flex items-center space-x-3">
            <Shield className="w-5 h-5 text-slate-600 dark:text-slate-400" />
            <button
              onClick={fetchAlerts}
              className="flex items-center space-x-2 px-4 py-2 bg-gradient-to-r from-blue-600 to-indigo-600 text-white rounded-lg font-semibold shadow-lg hover:shadow-xl transition-all duration-200 transform hover:-translate-y-0.5"
            >
              <RefreshCw className="w-4 h-4" />
              <span>Refresh</span>
            </button>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          
          {/* Alerts Panel */}
          <Card variant="glass">
            <CardHeader
              title="Azure Alerts"
              icon={<AlertCircle className="w-5 h-5" />}
            />
            <CardContent>
              <div className="space-y-3 max-h-96 overflow-y-auto">
                {alerts.length > 0 ? (
                  alerts.map((alert, index) => (
                    <div
                      key={index}
                      onClick={() => generateRCA(alert)}
                      className="group border border-slate-200 rounded-xl p-4 cursor-pointer hover:border-blue-300 hover:shadow-lg transition-all duration-200 transform hover:-translate-y-0.5"
                    >
                      <div className="flex items-start space-x-3">
                        <AlertCircle 
                          className={`h-5 w-5 mt-0.5 ${
                            alert.severity === 'Critical' ? 'text-red-600' :
                            alert.severity === 'Warning' ? 'text-yellow-600' :
                            'text-blue-600'
                          }`}
                        />
                        <div className="flex-1 min-w-0">
                          <h4 className="font-semibold text-slate-800 dark:text-white text-sm group-hover:text-blue-600 transition-colors">
                            {alert.name}
                          </h4>
                          <p className="text-slate-600 dark:text-slate-400 text-xs mt-1 truncate">{alert.resource}</p>
                          <p className="text-slate-500 dark:text-slate-400 text-xs mt-1">{alert.timestamp}</p>
                        </div>
                        <div className="flex-shrink-0">
                          <SeverityBadge 
                            severity={
                              alert.severity === 'Critical' ? 'high' : 
                              alert.severity === 'Warning' ? 'medium' : 'low'
                            } 
                          />
                        </div>
                      </div>
                    </div>
                  ))
                ) : (
                  <div className="text-center py-12">
                    <AlertCircle className="w-12 h-12 text-slate-400 mx-auto mb-3" />
                    <div className="text-slate-500 dark:text-slate-400">No alerts found</div>
                  </div>
                )}
              </div>
            </CardContent>
          </Card>

          {/* RCA Panel */}
          <Card variant="elevated">
            <CardHeader
              title="Root Cause Analysis"
              icon={<Brain className="w-5 h-5" />}
            />
            <CardContent>
              {selectedAlert ? (
                <div className="space-y-6">
                  {/* Alert Summary */}
                  <div className="bg-gradient-to-r from-blue-50 to-indigo-50 rounded-xl p-4 border border-blue-100">
                    <div className="flex items-start space-x-3">
                      <AlertCircle className="w-5 h-5 text-blue-600 mt-0.5" />
                      <div className="flex-1">
                        <h4 className="font-semibold text-blue-800">{selectedAlert.name}</h4>
                        <p className="text-blue-600 text-sm mt-1">{selectedAlert.resource}</p>
                        <p className="text-blue-500 text-xs mt-1">{selectedAlert.timestamp}</p>
                      </div>
                      <SeverityBadge 
                        severity={
                          selectedAlert.severity === 'Critical' ? 'high' : 
                          selectedAlert.severity === 'Warning' ? 'medium' : 'low'
                        } 
                      />
                    </div>
                  </div>
                  
                  {/* RCA Content */}
                  <div className="border border-slate-200 dark:border-slate-700 rounded-xl overflow-hidden">
                    <div className="bg-slate-50 dark:bg-slate-800 px-4 py-3 border-b border-slate-200 dark:border-slate-700">
                      <div className="flex items-center space-x-2">
                        <FileText className="w-4 h-4 text-slate-600 dark:text-slate-400" />
                        <span className="font-medium text-slate-700 dark:text-slate-300">Analysis Report</span>
                      </div>
                    </div>
                    
                    <div className="p-4">
                      {loading ? (
                        <div className="flex items-center justify-center py-12">
                          <div className="relative">
                            <div className="animate-spin rounded-full h-10 w-10 border-4 border-blue-200 border-t-blue-600"></div>
                            <Brain className="w-5 h-5 text-blue-600 absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2" />
                          </div>
                          <span className="ml-4 text-slate-600 dark:text-slate-400 font-medium">AI analyzing incident...</span>
                        </div>
                      ) : rca ? (
                        <div className="prose max-w-none">
                          <div className="bg-slate-900 rounded-lg p-4 font-mono text-sm text-green-400 whitespace-pre-wrap border border-slate-200">
                            {rca}
                          </div>
                        </div>
                      ) : null}
                    </div>
                  </div>
                </div>
              ) : (
                <div className="text-center py-16">
                  <Brain className="w-16 h-16 text-slate-400 mx-auto mb-4" />
                  <div className="text-slate-500 dark:text-slate-400 font-medium mb-2">Ready for Analysis</div>
                  <div className="text-slate-400 text-sm">Select an alert to generate AI-powered root cause analysis</div>
                </div>
              )}
            </CardContent>
          </Card>

        </div>
      </main>
    </Layout>
  )
}