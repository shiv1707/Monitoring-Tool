import { useState } from 'react'
import Layout from '../components/Layout'
import { Card, CardHeader, CardContent } from '../components/Card'
import { Button } from '../components/Button'
import { Settings, Save, Cloud, GitBranch, Key, Database, Plus, Edit, Trash2, X, Server, Globe, Shield, Github } from 'lucide-react'

interface CloudAccount {
  id: string
  name: string
  provider: 'azure' | 'aws' | 'gcp'
  isDefault: boolean
  config: any
}

interface DevOpsAccount {
  id: string
  name: string
  provider: 'github' | 'gitlab' | 'azureDevops'
  isDefault: boolean
  config: any
}

export default function Config() {
  // Helper function to get provider-specific icons
  const getCloudProviderIcon = (provider: 'azure' | 'aws' | 'gcp') => {
    switch (provider) {
      case 'azure':
        return <Server className="w-4 h-4 text-white" />
      case 'aws':
        return <Cloud className="w-4 h-4 text-white" />
      case 'gcp':
        return <Globe className="w-4 h-4 text-white" />
      default:
        return <Cloud className="w-4 h-4 text-white" />
    }
  }

  const getDevOpsProviderIcon = (provider: 'github' | 'gitlab' | 'azureDevops') => {
    switch (provider) {
      case 'github':
        return <Github className="w-4 h-4 text-white" />
      case 'gitlab':
        return <Database className="w-4 h-4 text-white" />
      case 'azureDevops':
        return <Shield className="w-4 h-4 text-white" />
      default:
        return <GitBranch className="w-4 h-4 text-white" />
    }
  }

  const [cloudAccounts, setCloudAccounts] = useState<CloudAccount[]>([
    {
      id: '1',
      name: 'Production Azure',
      provider: 'azure',
      isDefault: true,
      config: { clientId: '', clientSecret: '', tenantId: '', subscriptionId: '', resourceGroup: '' }
    }
  ])

  const [devopsAccounts, setDevopsAccounts] = useState<DevOpsAccount[]>([
    {
      id: '1',
      name: 'Main GitHub',
      provider: 'github',
      isDefault: true,
      config: { token: '', organization: '', username: '' }
    }
  ])

  const [showCloudWizard, setShowCloudWizard] = useState(false)
  const [showDevOpsWizard, setShowDevOpsWizard] = useState(false)
  const [editingCloud, setEditingCloud] = useState<CloudAccount | null>(null)
  const [editingDevOps, setEditingDevOps] = useState<DevOpsAccount | null>(null)

  const [wizardStep, setWizardStep] = useState(1)
  const [wizardData, setWizardData] = useState<any>({})

  const handleSaveCloudAccount = (account: CloudAccount) => {
    if (editingCloud) {
      setCloudAccounts(prev => prev.map(a => a.id === account.id ? account : a))
    } else {
      setCloudAccounts(prev => [...prev, { ...account, id: Date.now().toString() }])
    }
    setShowCloudWizard(false)
    setEditingCloud(null)
    setWizardData({})
    setWizardStep(1)
  }

  const handleSaveDevOpsAccount = (account: DevOpsAccount) => {
    if (editingDevOps) {
      setDevopsAccounts(prev => prev.map(a => a.id === account.id ? account : a))
    } else {
      setDevopsAccounts(prev => [...prev, { ...account, id: Date.now().toString() }])
    }
    setShowDevOpsWizard(false)
    setEditingDevOps(null)
    setWizardData({})
    setWizardStep(1)
  }

  const deleteCloudAccount = (id: string) => {
    setCloudAccounts(prev => prev.filter(a => a.id !== id))
  }

  const deleteDevOpsAccount = (id: string) => {
    setDevopsAccounts(prev => prev.filter(a => a.id !== id))
  }

  const startEditCloud = (account: CloudAccount) => {
    setEditingCloud(account)
    setWizardData({ ...account })
    setShowCloudWizard(true)
  }

  const startEditDevOps = (account: DevOpsAccount) => {
    setEditingDevOps(account)
    setWizardData({ ...account })
    setShowDevOpsWizard(true)
  }

  return (
    <Layout>
      <main className="p-6 space-y-6">
        <div className="flex justify-between items-center mb-6">
          <div></div>
        </div>

        {/* Two Column Layout */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Cloud Accounts - Left Column */}
          <Card variant="elevated" padding="lg" className="border-blue-200 dark:border-blue-800">
            <CardHeader
              title="Cloud Accounts"
              icon={<Cloud className="w-5 h-5 dark:text-blue-400" />}
              actions={
                <Button
                  onClick={() => setShowCloudWizard(true)}
                  className="bg-blue-600 hover:bg-blue-700 text-white dark:bg-blue-700 dark:hover:bg-blue-600"
                  size="sm"
                >
                  <Plus className="w-4 h-4 mr-2" />
                  Add Cloud Account
                </Button>
              }
            />
            <CardContent>
              <div className="space-y-4">
                {cloudAccounts.map((account) => (
                  <div
                    key={account.id}
                    className="p-4 rounded-lg border border-blue-200 dark:border-blue-800 bg-blue-50 dark:bg-blue-900/20"
                  >
                    <div className="flex items-center justify-between">
                      <div className="flex items-center space-x-3">
                        <div className={`p-2 rounded-lg ${
                          account.provider === 'azure' ? 'bg-blue-600 dark:bg-blue-500' :
                          account.provider === 'aws' ? 'bg-orange-500 dark:bg-orange-400' :
                          'bg-green-500 dark:bg-green-400'
                        }`}>
                          {getCloudProviderIcon(account.provider)}
                        </div>
                        <div>
                          <div className="flex items-center space-x-2">
                            <h3 className="text-sm font-semibold text-slate-900 dark:text-white">
                              {account.name}
                            </h3>
                            {account.isDefault && (
                              <span className="px-2 py-1 text-xs bg-blue-100 dark:bg-blue-900/40 text-blue-700 dark:text-blue-300 rounded-full">
                                Default
                              </span>
                            )}
                          </div>
                          <p className="text-xs text-slate-600 dark:text-slate-400 capitalize">
                            {account.provider} Cloud
                          </p>
                        </div>
                      </div>
                      <div className="flex items-center space-x-2">
                        <button
                          onClick={() => startEditCloud(account)}
                          className="p-2 text-slate-500 hover:text-blue-600 dark:text-slate-400 dark:hover:text-blue-400 rounded-lg hover:bg-blue-100 dark:hover:bg-blue-800/30"
                        >
                          <Edit className="w-4 h-4" />
                        </button>
                        {!account.isDefault && (
                          <button
                            onClick={() => deleteCloudAccount(account.id)}
                            className="p-2 text-slate-500 hover:text-red-600 dark:text-slate-400 dark:hover:text-red-400 rounded-lg hover:bg-red-100 dark:hover:bg-red-800/30"
                          >
                            <Trash2 className="w-4 h-4" />
                          </button>
                        )}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          {/* DevOps Accounts - Right Column */}
          <Card variant="elevated" padding="lg" className="border-green-200 dark:border-green-800">
            <CardHeader
              title="DevOps Accounts"
              icon={<GitBranch className="w-5 h-5 dark:text-green-400" />}
              actions={
                <Button
                  onClick={() => setShowDevOpsWizard(true)}
                  className="text-white"
                  size="sm"
                >
                  <Plus className="w-4 h-4 mr-2" />
                  Add DevOps Account
                </Button>
              }
            />
            <CardContent>
              <div className="space-y-4">
                {devopsAccounts.map((account) => (
                  <div
                    key={account.id}
                    className="p-4 rounded-lg border border-green-200 dark:border-green-800 bg-green-50 dark:bg-green-900/20"
                  >
                    <div className="flex items-center justify-between">
                      <div className="flex items-center space-x-3">
                        <div className={`p-2 rounded-lg ${
                          account.provider === 'github' ? 'bg-gray-800 dark:bg-gray-700' :
                          account.provider === 'gitlab' ? 'bg-orange-500 dark:bg-orange-400' :
                          'bg-blue-600 dark:bg-blue-500'
                        }`}>
                          {getDevOpsProviderIcon(account.provider)}
                        </div>
                        <div>
                          <div className="flex items-center space-x-2">
                            <h3 className="text-sm font-semibold text-slate-900 dark:text-white">
                              {account.name}
                            </h3>
                            {account.isDefault && (
                              <span className="px-2 py-1 text-xs bg-green-100 dark:bg-green-900/40 text-green-700 dark:text-green-300 rounded-full">
                                Default
                              </span>
                            )}
                          </div>
                          <p className="text-xs text-slate-600 dark:text-slate-400 capitalize">
                            {account.provider === 'azureDevops' ? 'Azure DevOps' : account.provider}
                          </p>
                        </div>
                      </div>
                      <div className="flex items-center space-x-2">
                        <button
                          onClick={() => startEditDevOps(account)}
                          className="p-2 text-slate-500 hover:text-green-600 dark:text-slate-400 dark:hover:text-green-400 rounded-lg hover:bg-green-100 dark:hover:bg-green-800/30"
                        >
                          <Edit className="w-4 h-4" />
                        </button>
                        {!account.isDefault && (
                          <button
                            onClick={() => deleteDevOpsAccount(account.id)}
                            className="p-2 text-slate-500 hover:text-red-600 dark:text-slate-400 dark:hover:text-red-400 rounded-lg hover:bg-red-100 dark:hover:bg-red-800/30"
                          >
                            <Trash2 className="w-4 h-4" />
                          </button>
                        )}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Cloud Account Wizard Modal */}
        {showCloudWizard && (
          <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
            <div className="bg-white dark:bg-slate-800 rounded-xl p-6 max-w-md w-full mx-4 max-h-[90vh] overflow-y-auto border-2 border-blue-200 dark:border-blue-800">
              <div className="flex items-center justify-between mb-6">
                <h3 className="text-lg font-semibold text-blue-900 dark:text-blue-100 flex items-center">
                  <Cloud className="w-5 h-5 mr-2 text-blue-600 dark:text-blue-400" />
                  {editingCloud ? 'Edit' : 'Add'} Cloud Account
                </h3>
                <button
                  onClick={() => {
                    setShowCloudWizard(false)
                    setEditingCloud(null)
                    setWizardData({})
                    setWizardStep(1)
                  }}
                  className="p-2 text-slate-500 hover:text-slate-700 dark:text-slate-400 dark:hover:text-slate-300"
                >
                  <X className="w-5 h-5" />
                </button>
              </div>

              {wizardStep === 1 && (
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
                      Account Name
                    </label>
                    <input
                      type="text"
                      value={wizardData.name || ''}
                      onChange={(e) => setWizardData({...wizardData, name: e.target.value})}
                      className="w-full rounded-lg border border-slate-300 dark:border-slate-600 dark:bg-slate-800 dark:text-white shadow-sm px-3 py-2 focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                      placeholder="e.g., Production Azure"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-3">
                      Cloud Provider
                    </label>
                    <div className="grid grid-cols-3 gap-2">
                      {[
                        {
                          id: 'azure',
                          label: 'Azure',
                          icon: <Server className="w-4 h-4 text-white" />,
                          bgColor: 'bg-blue-600 dark:bg-blue-500'
                        },
                        {
                          id: 'aws',
                          label: 'AWS',
                          icon: <Cloud className="w-4 h-4 text-white" />,
                          bgColor: 'bg-orange-500 dark:bg-orange-400'
                        },
                        {
                          id: 'gcp',
                          label: 'GCP',
                          icon: <Globe className="w-4 h-4 text-white" />,
                          bgColor: 'bg-green-500 dark:bg-green-400'
                        }
                      ].map((provider) => (
                        <button
                          key={provider.id}
                          onClick={() => setWizardData({...wizardData, provider: provider.id})}
                          className={`p-3 rounded-lg text-sm font-medium border transition-all duration-200 flex flex-col items-center space-y-2 ${
                            wizardData.provider === provider.id
                              ? 'bg-blue-50 dark:bg-blue-900/20 border-blue-200 dark:border-blue-700 text-blue-700 dark:text-blue-300'
                              : 'border-slate-200 dark:border-slate-600 text-slate-600 dark:text-slate-400 hover:border-blue-300 dark:hover:border-blue-500'
                          }`}
                        >
                          <div className={`p-2 rounded-lg ${provider.bgColor}`}>
                            {provider.icon}
                          </div>
                          {provider.label}
                        </button>
                      ))}
                    </div>
                  </div>
                  <div className="flex justify-end space-x-3 pt-4">
                    <Button
                      onClick={() => setWizardStep(2)}
                      variant="primary"
                      disabled={!wizardData.name || !wizardData.provider}
                    >
                      Next
                    </Button>
                  </div>
                </div>
              )}

              {wizardStep === 2 && (
                <div className="space-y-4">
                  <div className="text-sm text-slate-600 dark:text-slate-400 mb-4">
                    Configure {wizardData.provider?.toUpperCase()} credentials for "{wizardData.name}"
                  </div>

                  {wizardData.provider === 'azure' && (
                    <div className="space-y-4">
                      <div>
                        <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
                          Client ID
                        </label>
                        <input
                          type="text"
                          value={wizardData.config?.clientId || ''}
                          onChange={(e) => setWizardData({
                            ...wizardData,
                            config: {...(wizardData.config || {}), clientId: e.target.value}
                          })}
                          className="w-full rounded-lg border border-slate-300 dark:border-slate-600 dark:bg-slate-800 dark:text-white shadow-sm px-3 py-2 focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                          placeholder="Service Principal Client ID"
                        />
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
                          Client Secret
                        </label>
                        <input
                          type="password"
                          value={wizardData.config?.clientSecret || ''}
                          onChange={(e) => setWizardData({
                            ...wizardData,
                            config: {...(wizardData.config || {}), clientSecret: e.target.value}
                          })}
                          className="w-full rounded-lg border border-slate-300 dark:border-slate-600 dark:bg-slate-800 dark:text-white shadow-sm px-3 py-2 focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                          placeholder="Service Principal Client Secret"
                        />
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
                          Tenant ID
                        </label>
                        <input
                          type="text"
                          value={wizardData.config?.tenantId || ''}
                          onChange={(e) => setWizardData({
                            ...wizardData,
                            config: {...(wizardData.config || {}), tenantId: e.target.value}
                          })}
                          className="w-full rounded-lg border border-slate-300 dark:border-slate-600 dark:bg-slate-800 dark:text-white shadow-sm px-3 py-2 focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                          placeholder="Azure AD Tenant ID"
                        />
                      </div>
                    </div>
                  )}

                  <div className="flex justify-between space-x-3 pt-4">
                    <Button
                      onClick={() => setWizardStep(1)}
                      variant="secondary"
                    >
                      Back
                    </Button>
                    <Button
                      onClick={() => handleSaveCloudAccount({
                        ...wizardData,
                        id: editingCloud?.id || '',
                        isDefault: editingCloud?.isDefault || false
                      })}
                      variant="primary"
                    >
                      <Save className="w-4 h-4 mr-2" />
                      Save Account
                    </Button>
                  </div>
                </div>
              )}
            </div>
          </div>
        )}

        {/* DevOps Account Wizard Modal */}
        {showDevOpsWizard && (
          <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
            <div className="bg-white dark:bg-slate-800 rounded-xl p-6 max-w-md w-full mx-4 max-h-[90vh] overflow-y-auto border-2 border-green-200 dark:border-green-800">
              <div className="flex items-center justify-between mb-6">
                <h3 className="text-lg font-semibold text-green-900 dark:text-green-100 flex items-center">
                  <GitBranch className="w-5 h-5 mr-2 text-green-600 dark:text-green-400" />
                  {editingDevOps ? 'Edit' : 'Add'} DevOps Account
                </h3>
                <button
                  onClick={() => {
                    setShowDevOpsWizard(false)
                    setEditingDevOps(null)
                    setWizardData({})
                    setWizardStep(1)
                  }}
                  className="p-2 text-slate-500 hover:text-slate-700 dark:text-slate-400 dark:hover:text-slate-300"
                >
                  <X className="w-5 h-5" />
                </button>
              </div>

              {wizardStep === 1 && (
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
                      Account Name
                    </label>
                    <input
                      type="text"
                      value={wizardData.name || ''}
                      onChange={(e) => setWizardData({...wizardData, name: e.target.value})}
                      className="w-full rounded-lg border border-slate-300 dark:border-slate-600 dark:bg-slate-800 dark:text-white shadow-sm px-3 py-2 focus:ring-2 focus:ring-green-500 focus:border-green-500"
                      placeholder="e.g., Main GitHub"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-3">
                      DevOps Platform
                    </label>
                    <div className="space-y-2">
                      {[
                        {
                          id: 'github',
                          label: 'GitHub',
                          icon: <Github className="w-4 h-4 text-white" />,
                          bgColor: 'bg-gray-800 dark:bg-gray-700'
                        },
                        {
                          id: 'gitlab',
                          label: 'GitLab',
                          icon: <Database className="w-4 h-4 text-white" />,
                          bgColor: 'bg-orange-500 dark:bg-orange-400'
                        },
                        {
                          id: 'azureDevops',
                          label: 'Azure DevOps',
                          icon: <Shield className="w-4 h-4 text-white" />,
                          bgColor: 'bg-blue-600 dark:bg-blue-500'
                        }
                      ].map((provider) => (
                        <button
                          key={provider.id}
                          onClick={() => setWizardData({...wizardData, provider: provider.id})}
                          className={`w-full p-3 rounded-lg text-sm font-medium border transition-all duration-200 flex items-center space-x-3 ${
                            wizardData.provider === provider.id
                              ? 'bg-green-50 dark:bg-green-900/20 border-green-200 dark:border-green-700 text-green-700 dark:text-green-300'
                              : 'border-slate-200 dark:border-slate-600 text-slate-600 dark:text-slate-400 hover:border-green-300 dark:hover:border-green-500'
                          }`}
                        >
                          <div className={`p-2 rounded-lg ${provider.bgColor}`}>
                            {provider.icon}
                          </div>
                          <span>{provider.label}</span>
                        </button>
                      ))}
                    </div>
                  </div>
                  <div className="flex justify-end space-x-3 pt-4">
                    <Button
                      onClick={() => setWizardStep(2)}
                      variant="primary"
                      disabled={!wizardData.name || !wizardData.provider}
                    >
                      Next
                    </Button>
                  </div>
                </div>
              )}

              {wizardStep === 2 && (
                <div className="space-y-4">
                  <div className="text-sm text-slate-600 dark:text-slate-400 mb-4">
                    Configure {wizardData.provider === 'azureDevops' ? 'Azure DevOps' : wizardData.provider} credentials for "{wizardData.name}"
                  </div>

                  <div className="space-y-4">
                    <div>
                      <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
                        Repository URL
                      </label>
                      <input
                        type="url"
                        value={wizardData.config?.url || ''}
                        onChange={(e) => setWizardData({
                          ...wizardData,
                          config: {...(wizardData.config || {}), url: e.target.value}
                        })}
                        className="w-full rounded-lg border border-slate-300 dark:border-slate-600 dark:bg-slate-800 dark:text-white shadow-sm px-3 py-2 focus:ring-2 focus:ring-green-500 focus:border-green-500"
                        placeholder={
                          wizardData.provider === 'github' ? 'https://github.com' :
                          wizardData.provider === 'gitlab' ? 'https://gitlab.com' :
                          'https://dev.azure.com/your-org'
                        }
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
                        Username
                      </label>
                      <input
                        type="text"
                        value={wizardData.config?.username || ''}
                        onChange={(e) => setWizardData({
                          ...wizardData,
                          config: {...(wizardData.config || {}), username: e.target.value}
                        })}
                        className="w-full rounded-lg border border-slate-300 dark:border-slate-600 dark:bg-slate-800 dark:text-white shadow-sm px-3 py-2 focus:ring-2 focus:ring-green-500 focus:border-green-500"
                        placeholder={`${wizardData.provider === 'azureDevops' ? 'Azure DevOps' : wizardData.provider} Username`}
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
                        Personal Access Token
                      </label>
                      <input
                        type="password"
                        value={wizardData.config?.token || ''}
                        onChange={(e) => setWizardData({
                          ...wizardData,
                          config: {...(wizardData.config || {}), token: e.target.value}
                        })}
                        className="w-full rounded-lg border border-slate-300 dark:border-slate-600 dark:bg-slate-800 dark:text-white shadow-sm px-3 py-2 focus:ring-2 focus:ring-green-500 focus:border-green-500"
                        placeholder={`${wizardData.provider === 'azureDevops' ? 'Azure DevOps' : wizardData.provider} Personal Access Token`}
                      />
                    </div>
                  </div>

                  <div className="flex justify-between space-x-3 pt-4">
                    <Button
                      onClick={() => setWizardStep(1)}
                      variant="secondary"
                    >
                      Back
                    </Button>
                    <Button
                      onClick={() => handleSaveDevOpsAccount({
                        ...wizardData,
                        id: editingDevOps?.id || '',
                        isDefault: editingDevOps?.isDefault || false
                      })}
                      variant="primary"
                    >
                      <Save className="w-4 h-4 mr-2" />
                      Save Account
                    </Button>
                  </div>
                </div>
              )}
            </div>
          </div>
        )}
      </main>
    </Layout>
  );
}