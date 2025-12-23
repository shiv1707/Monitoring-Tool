import { useState, useEffect } from 'react'
import Layout from '../components/Layout'
import { Card, CardHeader, CardContent } from '../components/Card'
import { StatusBadge, SeverityBadge } from '../components/Badge'
import { AlertTriangle, TrendingUp, DollarSign, Monitor, TrendingDown, Target } from 'lucide-react'

interface Alert {
  name: string
  description: string
  severity: 'Critical' | 'Warning' | 'Info'
  prediction: string
}

interface ScalingItem {
  resource: string
  current: string
  recommended: string
  confidence: number
  savings: string
}

interface CostItem {
  service: string
  current: string
  predicted: string
  trend: 'up' | 'down'
  change: string
}

export default function Monitoring() {
  const [activeTab, setActiveTab] = useState('alerts')
  const [data, setData] = useState<{ 
    alerts: Alert[], 
    scaling: ScalingItem[], 
    cost: CostItem[] 
  }>({ alerts: [], scaling: [], cost: [] })

  useEffect(() => {
    fetchData()
  }, [activeTab])

  const fetchData = async () => {
    try {
      const response = await fetch(`/api/v1/monitoring/${activeTab}`)
      const result = await response.json()
      setData({...data, [activeTab]: result.data || []})
    } catch (error) {
      console.error('Failed to fetch data')
    }
  }

  const tabs = [
    { id: 'alerts', name: 'Alerts', icon: AlertTriangle, color: 'text-red-600' },
    { id: 'scaling', name: 'Scaling', icon: TrendingUp, color: 'text-blue-600' },
    { id: 'cost', name: 'Cost', icon: DollarSign, color: 'text-green-600' }
  ]

  const breadcrumbs = [
    { label: 'Dashboard', href: '/' },
    { label: 'Monitoring', href: '/monitoring' }
  ]

  return (
    <Layout>
      <main className="p-6 space-y-6">
        <div className="flex justify-between items-center mb-6">
          <div></div>
          <div className="flex items-center space-x-3">
            <Monitor className="w-5 h-5 text-slate-600 dark:text-slate-400 dark:text-slate-400" />
            <button
              onClick={fetchData}
              className="px-4 py-2 bg-gradient-to-r from-blue-600 to-indigo-600 text-white rounded-lg font-semibold shadow-lg hover:shadow-xl transition-all duration-200 transform hover:-translate-y-0.5"
            >
              Refresh
            </button>
          </div>
        </div>

        {/* Tabs */}
        <div className="bg-white/80 dark:bg-slate-900/80 backdrop-blur-sm rounded-xl border border-slate-200 dark:border-slate-700 shadow-lg">
          <div className="border-b border-slate-200">
            <nav className="flex space-x-8 px-6">
              {tabs.map((tab) => {
                const Icon = tab.icon
                return (
                  <button
                    key={tab.id}
                    onClick={() => setActiveTab(tab.id)}
                    className={`flex items-center space-x-2 py-4 px-2 border-b-2 font-medium text-sm transition-all duration-200 ${
                      activeTab === tab.id
                        ? `border-blue-500 ${tab.color}`
                        : 'border-transparent text-slate-500 dark:text-slate-400 hover:text-slate-700 dark:text-slate-300 hover:border-slate-300'
                    }`}
                  >
                    <Icon className="w-5 h-5" />
                    <span>{tab.name}</span>
                  </button>
                )
              })}
            </nav>
          </div>

          <div className="p-6">
            {activeTab === 'alerts' && (
              <div className="space-y-4">
                <div className="flex items-center space-x-2 mb-6">
                  <AlertTriangle className="w-6 h-6 text-red-600" />
                  <h3 className="text-lg font-semibold text-slate-800 dark:text-white">Alert Analysis with Predictions</h3>
                </div>
                
                {data.alerts.length > 0 ? (
                  <div className="grid gap-4">
                    {data.alerts.map((alert, index) => (
                      <Card key={index} variant="elevated">
                        <CardContent>
                          <div className="flex justify-between items-start">
                            <div className="flex-1">
                              <div className="flex items-start space-x-3">
                                <AlertTriangle className="w-5 h-5 text-red-500 mt-1" />
                                <div>
                                  <h4 className="font-semibold text-slate-800 dark:text-white mb-1">{alert.name}</h4>
                                  <p className="text-slate-600 dark:text-slate-400 mb-3">{alert.description}</p>
                                  <SeverityBadge severity={
                                    alert.severity === 'Critical' ? 'high' : 
                                    alert.severity === 'Warning' ? 'medium' : 'low'
                                  } />
                                </div>
                              </div>
                            </div>
                            <div className="text-right ml-6">
                              <div className="text-sm font-medium text-slate-500 dark:text-slate-400 mb-1">AI Prediction</div>
                              <div className="bg-gradient-to-r from-purple-50 to-blue-50 dark:from-purple-900/20 dark:to-blue-900/20 px-3 py-2 rounded-lg border border-purple-100 dark:border-purple-800/50">
                                <div className="font-semibold text-purple-700">{alert.prediction || 'Low Risk'}</div>
                              </div>
                            </div>
                          </div>
                        </CardContent>
                      </Card>
                    ))}
                  </div>
                ) : (
                  <div className="text-center py-12">
                    <AlertTriangle className="w-12 h-12 text-slate-400 mx-auto mb-3" />
                    <div className="text-slate-500 dark:text-slate-400">No alerts found</div>
                  </div>
                )}
              </div>
            )}

            {activeTab === 'scaling' && (
              <div className="space-y-4">
                <div className="flex items-center space-x-2 mb-6">
                  <TrendingUp className="w-6 h-6 text-blue-600" />
                  <h3 className="text-lg font-semibold text-slate-800 dark:text-white">Scaling Recommendations</h3>
                </div>
                
                {data.scaling.length > 0 ? (
                  <div className="grid gap-4">
                    {data.scaling.map((item, index) => (
                      <Card key={index} variant="glass">
                        <CardContent>
                          <div className="flex justify-between items-start">
                            <div className="flex-1">
                              <div className="flex items-start space-x-3">
                                <Target className="w-5 h-5 text-blue-500 mt-1" />
                                <div>
                                  <h4 className="font-semibold text-slate-800 dark:text-white mb-1">{item.resource}</h4>
                                  <div className="flex items-center space-x-4 text-sm text-slate-600 dark:text-slate-400">
                                    <span>Current: <span className="font-medium">{item.current}</span></span>
                                    <span>→</span>
                                    <span>Recommended: <span className="font-medium text-blue-600">{item.recommended}</span></span>
                                  </div>
                                </div>
                              </div>
                            </div>
                            <div className="text-right ml-6 space-y-2">
                              <div className="bg-gradient-to-r from-green-50 to-emerald-50 dark:from-green-900/20 dark:to-emerald-900/20 px-3 py-2 rounded-lg border border-green-100 dark:border-green-800/50">
                                <div className="font-semibold text-green-700">{item.confidence}% Confidence</div>
                              </div>
                              <div className="text-sm text-slate-600 dark:text-slate-400">
                                Predicted savings: <span className="font-medium text-green-600">{item.savings}</span>
                              </div>
                            </div>
                          </div>
                        </CardContent>
                      </Card>
                    ))}
                  </div>
                ) : (
                  <div className="text-center py-12">
                    <TrendingUp className="w-12 h-12 text-slate-400 mx-auto mb-3" />
                    <div className="text-slate-500 dark:text-slate-400">No scaling recommendations</div>
                  </div>
                )}
              </div>
            )}

            {activeTab === 'cost' && (
              <div className="space-y-4">
                <div className="flex items-center space-x-2 mb-6">
                  <DollarSign className="w-6 h-6 text-green-600" />
                  <h3 className="text-lg font-semibold text-slate-800 dark:text-white">Cost Analysis & Predictions</h3>
                </div>
                
                {data.cost.length > 0 ? (
                  <div className="grid gap-4">
                    {data.cost.map((item, index) => (
                      <Card key={index} variant="elevated">
                        <CardContent>
                          <div className="flex justify-between items-start">
                            <div className="flex-1">
                              <div className="flex items-start space-x-3">
                                <DollarSign className="w-5 h-5 text-green-500 mt-1" />
                                <div>
                                  <h4 className="font-semibold text-slate-800 dark:text-white mb-1">{item.service}</h4>
                                  <p className="text-slate-600 dark:text-slate-400">
                                    Current Month: <span className="font-medium">${item.current}</span>
                                  </p>
                                </div>
                              </div>
                            </div>
                            <div className="text-right ml-6 space-y-2">
                              <div className="bg-gradient-to-r from-indigo-50 to-purple-50 dark:from-indigo-900/20 dark:to-purple-900/20 px-3 py-2 rounded-lg border border-indigo-100 dark:border-indigo-800/50">
                                <div className="text-sm font-medium text-slate-500 dark:text-slate-400 mb-1">Next Month Prediction</div>
                                <div className="font-semibold text-indigo-700">${item.predicted}</div>
                              </div>
                              <div className={`flex items-center space-x-1 text-sm font-medium ${
                                item.trend === 'up' ? 'text-red-600' : 'text-green-600'
                              }`}>
                                {item.trend === 'up' ? (
                                  <TrendingUp className="w-4 h-4" />
                                ) : (
                                  <TrendingDown className="w-4 h-4" />
                                )}
                                <span>{item.change}</span>
                              </div>
                            </div>
                          </div>
                        </CardContent>
                      </Card>
                    ))}
                  </div>
                ) : (
                  <div className="text-center py-12">
                    <DollarSign className="w-12 h-12 text-slate-400 mx-auto mb-3" />
                    <div className="text-slate-500 dark:text-slate-400">No cost data available</div>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>

      </main>
    </Layout>
  )
}