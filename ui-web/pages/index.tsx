import Layout from '../components/Layout'
import { Card, CardHeader, CardContent } from '../components/Card'
import Link from 'next/link'
import { Settings, Activity, AlertTriangle, Bot, Code, TrendingUp, BarChart3, Users, Server } from 'lucide-react'

export default function Home() {
  const stats = [
    { name: 'Active Pipelines', value: '12', icon: Activity, color: 'text-emerald-600' },
    { name: 'System Alerts', value: '3', icon: AlertTriangle, color: 'text-amber-600' },
    { name: 'Resources Monitored', value: '47', icon: Server, color: 'text-blue-600' },
    { name: 'SRE Actions', value: '8', icon: Bot, color: 'text-purple-600' },
  ];

  const quickActions = [
    {
      title: 'Azure Configuration',
      description: 'Configure Azure credentials and settings',
      href: '/config',
      icon: Settings,
      color: 'from-slate-500 to-slate-600',
      bgColor: 'from-slate-50 to-slate-100'
    },
    {
      title: 'Pipeline Status',
      description: 'View pipeline status and logs',
      href: '/pipeline',
      icon: Activity,
      color: 'from-emerald-500 to-green-600',
      bgColor: 'from-emerald-50 to-green-100'
    },
    {
      title: 'Monitoring',
      description: 'Alerts, scaling, and cost monitoring',
      href: '/monitoring',
      icon: AlertTriangle,
      color: 'from-amber-500 to-orange-500',
      bgColor: 'from-amber-50 to-orange-100'
    },
    {
      title: 'DevOps Assistant',
      description: 'Pipeline review and troubleshooting',
      href: '/devops-assistant',
      icon: Code,
      color: 'from-purple-500 to-violet-600',
      bgColor: 'from-purple-50 to-violet-100'
    },
    {
      title: 'SRE Assistant',
      description: 'AI-powered root cause analysis',
      href: '/sre-assistant',
      icon: Bot,
      color: 'from-indigo-500 to-blue-600',
      bgColor: 'from-indigo-50 to-blue-100'
    },
    {
      title: 'Automation',
      description: 'Automated scaling and optimization',
      href: '/automation',
      icon: TrendingUp,
      color: 'from-slate-500 to-slate-600',
      bgColor: 'from-slate-50 to-slate-100'
    },
  ];

  return (
    <Layout>
      <main className="p-6 space-y-6">
        <div className="space-y-8">
          {/* Welcome Section */}
          <div className="text-center">
            <h2 className="text-2xl font-bold bg-gradient-to-r from-slate-900 to-slate-700 dark:from-white dark:to-slate-300 bg-clip-text text-transparent mb-4">
              Welcome to AIOps Assistant
            </h2>
            <p className="text-sm text-slate-600 dark:text-slate-400 max-w-3xl mx-auto">
              Monitor, analyze, and automate your cloud infrastructure with intelligent insights.
            </p>
          </div>
        
        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {stats.map((stat) => {
            const Icon = stat.icon;
            return (
              <Card key={stat.name} variant="elevated" padding="lg">
                <div className="flex items-center">
                  <div className={`p-3 rounded-xl bg-gradient-to-r ${
                    stat.color === 'text-emerald-600' ? 'from-emerald-500 to-green-600' :
                    stat.color === 'text-amber-600' ? 'from-amber-500 to-orange-500' :
                    stat.color === 'text-blue-600' ? 'from-blue-500 to-indigo-600' :
                    'from-purple-500 to-violet-600'
                  } shadow-lg`}>
                    <Icon className="w-6 h-6 text-white" />
                  </div>
                  <div className="ml-4">
                    <p className="text-xl font-bold text-slate-900 dark:text-white">{stat.value}</p>
                    <p className="text-sm text-slate-600 dark:text-slate-400">{stat.name}</p>
                  </div>
                </div>
              </Card>
            );
          })}
        </div>

        {/* Quick Actions */}
        <Card variant="glass" padding="lg">
          <CardHeader
            title="Quick Actions"
            icon={<BarChart3 className="w-5 h-5" />}
          />
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {quickActions.map((action) => {
                const Icon = action.icon;
                return (
                  <Link
                    key={action.title}
                    href={action.href}
                    className="group block"
                  >
                    <div className={`p-6 rounded-xl bg-gradient-to-br ${action.bgColor} dark:from-slate-800 dark:to-slate-700 border border-white/60 dark:border-slate-600 shadow-sm h-32`}>
                      <div className="flex items-center space-x-4 h-full">
                        <div className={`p-3 rounded-xl bg-gradient-to-r ${action.color} shadow-lg flex-shrink-0`}>
                          <Icon className="w-6 h-6 text-white" />
                        </div>
                        <div className="flex-1 min-w-0">
                          <h3 className="text-base font-semibold text-slate-900 dark:text-white">{action.title}</h3>
                          <p className="text-sm text-slate-600 dark:text-slate-400 mt-1 line-clamp-2">{action.description}</p>
                        </div>
                      </div>
                    </div>
                  </Link>
                );
              })}
            </div>
          </CardContent>
        </Card>
      </div>
    </main>
    </Layout>
  );
}