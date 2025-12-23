import { useState, useEffect } from 'react'
import Layout from '../components/Layout'
import { Card, CardHeader, CardContent } from '../components/Card'
import { StatusBadge } from '../components/Badge'
import { Plus, Save, Play, Edit, Trash2, Bot, Code, RefreshCw, Terminal, Wand2, Sparkles } from 'lucide-react'
import Editor from '@monaco-editor/react'

interface Script {
  id: string
  name: string
  description: string
  content: string
  language: 'powershell' | 'bash' | 'python'
  tags: string[]
  lastModified: string
}

export default function Automation() {
  const [scripts, setScripts] = useState<Script[]>([])
  const [showEditor, setShowEditor] = useState(false)
  const [showAIAssistant, setShowAIAssistant] = useState(false)
  const [aiPrompt, setAiPrompt] = useState('')
  const [isDarkMode, setIsDarkMode] = useState(false)
  const [currentScript, setCurrentScript] = useState<Script>({
    id: '',
    name: '',
    description: '',
    content: '# PowerShell Script\n# Enter your automation script here\n\n',
    language: 'powershell',
    tags: [],
    lastModified: ''
  })

  useEffect(() => {
    // Check if dark mode is enabled
    setIsDarkMode(document.documentElement.classList.contains('dark'))
    
    // Listen for theme changes
    const observer = new MutationObserver(() => {
      setIsDarkMode(document.documentElement.classList.contains('dark'))
    })
    
    observer.observe(document.documentElement, {
      attributes: true,
      attributeFilter: ['class']
    })
    
    return () => observer.disconnect()
  }, [])

  useEffect(() => {
    fetchScripts()
  }, [])

  const getDefaultContent = (language: 'powershell' | 'bash' | 'python') => {
    switch (language) {
      case 'powershell':
        return '# PowerShell Script\n# Enter your automation script here\n\n'
      case 'bash':
        return '#!/bin/bash\n# Bash Script\n# Enter your automation script here\n\n'
      case 'python':
        return '#!/usr/bin/env python3\n# Python Script\n# Enter your automation script here\n\n'
      default:
        return '# Enter your automation script here\n\n'
    }
  }

  const getMonacoLanguage = (language: 'powershell' | 'bash' | 'python') => {
    switch (language) {
      case 'powershell':
        return 'powershell'
      case 'bash':
        return 'shell'
      case 'python':
        return 'python'
      default:
        return 'shell'
    }
  }

  const generateWithAI = async () => {
    if (!aiPrompt.trim()) return
    
    try {
      const response = await fetch('/api/v1/automation/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
          prompt: aiPrompt,
          language: currentScript.language 
        })
      })
      const data = await response.json()
      
      if (data.script) {
        setCurrentScript(prev => ({
          ...prev,
          content: data.script,
          name: data.name || prev.name,
          description: data.description || prev.description
        }))
        setShowAIAssistant(false)
        setAiPrompt('')
      }
    } catch (error) {
      alert('Failed to generate script with AI')
    }
  }

  const fetchScripts = async () => {
    try {
      const response = await fetch('/api/v1/automation/scripts')
      const data = await response.json()
      setScripts(data.scripts || [])
    } catch (error) {
      console.error('Failed to fetch scripts')
    }
  }

  const saveScript = async () => {
    try {
      const response = await fetch('/api/v1/automation/scripts', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(currentScript)
      })
      if (response.ok) {
        setShowEditor(false)
        setCurrentScript({ 
          id: '', 
          name: '', 
          description: '', 
          content: getDefaultContent('powershell'), 
          language: 'powershell',
          tags: [], 
          lastModified: '' 
        })
        fetchScripts()
        alert('Script saved successfully!')
      }
    } catch (error) {
      alert('Failed to save script')
    }
  }

  const runScript = async (script: Script) => {
    try {
      const response = await fetch('/api/v1/automation/execute', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ script_id: script.id })
      })
      const data = await response.json()
      alert(`Script executed: ${data.status}`)
    } catch (error) {
      alert('Failed to execute script')
    }
  }

  const deleteScript = async (scriptId: string) => {
    if (confirm('Are you sure you want to delete this script?')) {
      try {
        await fetch(`/api/v1/automation/scripts/${scriptId}`, { method: 'DELETE' })
        fetchScripts()
      } catch (error) {
        alert('Failed to delete script')
      }
    }
  }

  const breadcrumbs = [
    { label: 'Dashboard', href: '/' },
    { label: 'Automation', href: '/automation' }
  ]

  return (
    <Layout>
      <main className="p-6 space-y-6">
        <div className="flex justify-between items-center mb-6">
          <div></div>
          <div className="flex items-center space-x-3">
            <Bot className="w-5 h-5 text-slate-600 dark:text-slate-400" />
            <button
              onClick={() => setShowEditor(!showEditor)}
              className="flex items-center space-x-2 px-4 py-2 bg-gradient-to-r from-green-600 to-emerald-600 text-white rounded-lg font-semibold shadow-lg hover:shadow-xl transition-all duration-200 transform hover:-translate-y-0.5"
            >
              <Plus className="w-4 h-4" />
              <span>New Script</span>
            </button>
            <button
              onClick={fetchScripts}
              className="flex items-center space-x-2 px-4 py-2 bg-gradient-to-r from-blue-600 to-indigo-600 text-white rounded-lg font-semibold shadow-lg hover:shadow-xl transition-all duration-200 transform hover:-translate-y-0.5"
            >
              <RefreshCw className="w-4 h-4" />
              <span>Refresh</span>
            </button>
          </div>
        </div>

        {/* Script Editor */}
        {showEditor && (
          <Card variant="glass">
            <CardHeader
              title="Script Editor"
              icon={<Code className="w-5 h-5" />}
            />
            <CardContent>
              <div className="space-y-6">
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                  <div>
                    <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">Script Name</label>
                    <input
                      type="text"
                      value={currentScript.name}
                      onChange={(e) => setCurrentScript({...currentScript, name: e.target.value})}
                      className="w-full rounded-lg border border-slate-300 dark:border-slate-600 dark:bg-slate-800 dark:text-white shadow-sm px-3 py-2 focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                      placeholder="Enter script name"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">Language</label>
                    <select
                      value={currentScript.language}
                      onChange={(e) => {
                        const newLanguage = e.target.value as 'powershell' | 'bash' | 'python'
                        setCurrentScript({
                          ...currentScript, 
                          language: newLanguage,
                          content: currentScript.content || getDefaultContent(newLanguage)
                        })
                      }}
                      className="w-full rounded-lg border border-slate-300 dark:border-slate-600 dark:bg-slate-800 dark:text-white shadow-sm px-3 py-2 focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                    >
                      <option value="powershell">PowerShell</option>
                      <option value="bash">Bash</option>
                      <option value="python">Python</option>
                    </select>
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">Description</label>
                    <input
                      type="text"
                      value={currentScript.description}
                      onChange={(e) => setCurrentScript({...currentScript, description: e.target.value})}
                      className="w-full rounded-lg border border-slate-300 dark:border-slate-600 dark:bg-slate-800 dark:text-white shadow-sm px-3 py-2 focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                      placeholder="Enter description"
                    />
                  </div>
                </div>

                <div className="flex justify-between items-center">
                  <h3 className="text-lg font-medium text-slate-900 dark:text-white">Script Content</h3>
                  <button
                    onClick={() => setShowAIAssistant(true)}
                    className="flex items-center space-x-2 px-4 py-2 bg-gradient-to-r from-purple-600 to-indigo-600 text-white rounded-lg font-medium shadow-lg hover:shadow-xl transition-all duration-200"
                  >
                    <Wand2 className="w-4 h-4" />
                    <span>AI Generate</span>
                  </button>
                </div>

                <div>
                  <div className="rounded-lg border border-slate-300 dark:border-slate-600 overflow-hidden">
                    <Editor
                      height="400px"
                      language={getMonacoLanguage(currentScript.language)}
                      value={currentScript.content}
                      onChange={(value) => setCurrentScript({...currentScript, content: value || ''})}
                      theme={isDarkMode ? "vs-dark" : "light"}
                      options={{
                        minimap: { enabled: false },
                        scrollBeyondLastLine: false,
                        fontSize: 14,
                        lineNumbers: 'on',
                        roundedSelection: false,
                        selectOnLineNumbers: true,
                        automaticLayout: true,
                        tabSize: 2,
                        insertSpaces: true,
                        wordWrap: 'on',
                        contextmenu: true,
                        matchBrackets: 'always',
                        renderWhitespace: 'selection'
                      }}
                    />
                  </div>
                </div>

                <div className="flex justify-end space-x-3">
                  <button
                    onClick={() => setShowEditor(false)}
                    className="px-6 py-2 bg-slate-200 dark:bg-slate-700 text-slate-700 dark:text-slate-300 rounded-lg font-medium hover:bg-slate-300 dark:hover:bg-slate-600 transition-colors"
                  >
                    Cancel
                  </button>
                  <button
                    onClick={saveScript}
                    className="flex items-center space-x-2 px-6 py-2 bg-gradient-to-r from-green-600 to-emerald-600 text-white rounded-lg font-semibold shadow-lg hover:shadow-xl transition-all duration-200 transform hover:-translate-y-0.5"
                  >
                    <Save className="w-4 h-4" />
                    <span>Save Script</span>
                  </button>
                </div>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Scripts Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {scripts.length > 0 ? (
            scripts.map((script, index) => (
              <Card key={index} variant="elevated">
                <CardContent>
                  <div className="flex justify-between items-start mb-4">
                    <div className="flex items-start space-x-3 flex-1">
                      <div className="p-2 bg-blue-100 rounded-lg">
                        <Code className="w-5 h-5 text-blue-600" />
                      </div>
                      <div className="flex-1 min-w-0">
                        <h4 className="font-semibold text-slate-800 dark:text-white truncate">{script.name}</h4>
                        <p className="text-slate-600 dark:text-slate-400 text-sm mt-1 line-clamp-2">{script.description}</p>
                      </div>
                    </div>
                  </div>

                  <div className="flex items-center justify-between mt-4 pt-4 border-t border-slate-200">
                    <div className="text-xs text-slate-500 dark:text-slate-400">
                      {script.lastModified ? `Modified: ${script.lastModified}` : 'New script'}
                    </div>
                    <div className="flex space-x-2">
                      <button
                        onClick={() => runScript(script)}
                        className="p-2 text-green-600 hover:bg-green-50 rounded-lg transition-colors"
                        title="Run script"
                      >
                        <Play className="w-4 h-4" />
                      </button>
                      <button
                        onClick={() => {
                          setCurrentScript(script)
                          setShowEditor(true)
                        }}
                        className="p-2 text-blue-600 hover:bg-blue-50 rounded-lg transition-colors"
                        title="Edit script"
                      >
                        <Edit className="w-4 h-4" />
                      </button>
                      <button
                        onClick={() => deleteScript(script.id)}
                        className="p-2 text-red-600 hover:bg-red-50 rounded-lg transition-colors"
                        title="Delete script"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </div>
                  </div>
                </CardContent>
              </Card>
            ))
          ) : (
            <div className="col-span-full">
              <Card variant="glass">
                <CardContent>
                  <div className="text-center py-12">
                    <Bot className="w-16 h-16 text-slate-400 mx-auto mb-4" />
                    <div className="text-slate-500 dark:text-slate-400 font-medium mb-2">No Scripts Found</div>
                    <div className="text-slate-400 text-sm mb-6">Create your first automation script to get started!</div>
                    <button
                      onClick={() => setShowEditor(true)}
                      className="inline-flex items-center space-x-2 px-6 py-3 bg-gradient-to-r from-blue-600 to-indigo-600 text-white rounded-lg font-semibold shadow-lg hover:shadow-xl transition-all duration-200 transform hover:-translate-y-0.5"
                    >
                      <Plus className="w-4 h-4" />
                      <span>Create First Script</span>
                    </button>
                  </div>
                </CardContent>
              </Card>
            </div>
          )}
        </div>

        {/* AI Assistant Modal */}
        {showAIAssistant && (
          <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
            <div className="bg-white dark:bg-slate-800 rounded-xl p-6 max-w-2xl w-full mx-4 max-h-[90vh] overflow-y-auto border-2 border-purple-200 dark:border-purple-800">
              <div className="flex items-center justify-between mb-6">
                <h3 className="text-lg font-semibold text-purple-900 dark:text-purple-100 flex items-center">
                  <Sparkles className="w-5 h-5 mr-2 text-purple-600 dark:text-purple-400" />
                  AI Script Generator
                </h3>
                <button
                  onClick={() => {
                    setShowAIAssistant(false)
                    setAiPrompt('')
                  }}
                  className="p-2 text-slate-500 hover:text-slate-700 dark:text-slate-400 dark:hover:text-slate-300"
                >
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                  </svg>
                </button>
              </div>

              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
                    Describe what you want the script to do
                  </label>
                  <textarea
                    value={aiPrompt}
                    onChange={(e) => setAiPrompt(e.target.value)}
                    rows={4}
                    className="w-full rounded-lg border border-slate-300 dark:border-slate-600 dark:bg-slate-800 dark:text-white shadow-sm px-3 py-2 focus:ring-2 focus:ring-purple-500 focus:border-purple-500"
                    placeholder={`Example: Create a ${currentScript.language} script that monitors disk usage and sends an alert when usage exceeds 80%`}
                  />
                </div>

                <div className="bg-purple-50 dark:bg-purple-900/20 p-4 rounded-lg">
                  <div className="flex items-start space-x-3">
                    <Bot className="w-5 h-5 text-purple-600 dark:text-purple-400 mt-0.5" />
                    <div className="text-sm text-purple-800 dark:text-purple-200">
                      <div className="font-medium mb-1">AI will generate a {currentScript.language} script based on your description.</div>
                      <div className="text-purple-600 dark:text-purple-300">Be specific about requirements, parameters, and expected outputs for best results.</div>
                    </div>
                  </div>
                </div>

                <div className="flex justify-end space-x-3 pt-4">
                  <button
                    onClick={() => {
                      setShowAIAssistant(false)
                      setAiPrompt('')
                    }}
                    className="px-4 py-2 text-slate-600 dark:text-slate-400 hover:text-slate-800 dark:hover:text-slate-200 transition-colors"
                  >
                    Cancel
                  </button>
                  <button
                    onClick={generateWithAI}
                    disabled={!aiPrompt.trim()}
                    className="flex items-center space-x-2 px-6 py-2 bg-gradient-to-r from-purple-600 to-indigo-600 text-white rounded-lg font-medium shadow-lg hover:shadow-xl transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    <Wand2 className="w-4 h-4" />
                    <span>Generate Script</span>
                  </button>
                </div>
              </div>
            </div>
          </div>
        )}

      </main>
    </Layout>
  )
}