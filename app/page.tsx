'use client'

import { useState, useEffect } from 'react'
import { fetchIndustries, refreshIndustries } from '../data/tools'
import { Industry, Tool } from '../data/tools'
import { ChevronDown, ChevronRight, Copy, Settings, RefreshCw } from 'lucide-react'

export default function Home() {
  const [industries, setIndustries] = useState<Industry[]>([])
  const [selectedIndustry, setSelectedIndustry] = useState<Industry | null>(null)
  const [selectedTool, setSelectedTool] = useState<Tool | null>(null)
  const [loading, setLoading] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [healthStatus, setHealthStatus] = useState<{ [key: string]: any }>({})

  // Load industries on component mount
  useEffect(() => {
    loadIndustries()
  }, [])

  const loadIndustries = async () => {
    try {
      setLoading(true)
      setError(null)
      const data = await fetchIndustries()
      setIndustries(data)

      // Load health status for each industry
      const healthPromises = data.map(async (industry) => {
        try {
          const response = await fetch(`/api/health/${industry.id}`)
          const result = await response.json()
          return { [industry.id]: result }
        } catch (err) {
          return { [industry.id]: { success: false, status: 'error', message: 'Health check failed' } }
        }
      })

      const healthResults = await Promise.all(healthPromises)
      const healthMap = healthResults.reduce((acc, curr) => ({ ...acc, ...curr }), {})
      setHealthStatus(healthMap)

    } catch (err) {
      setError('Failed to load industries')
      console.error('Error loading industries:', err)
    } finally {
      setLoading(false)
    }
  }

  const handleRefresh = async () => {
    try {
      setRefreshing(true)
      setError(null)
      const data = await refreshIndustries()
      setIndustries(data)
    } catch (err) {
      setError('Failed to refresh industries')
      console.error('Error refreshing industries:', err)
    } finally {
      setRefreshing(false)
    }
  }

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text)
  }

  return (
    <div className="min-h-screen bg-neuro-bg pt-16">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <div className="text-center mb-12">
          <div className="neuro-card p-8 mb-8">
            <div className="flex items-center justify-between mb-4">
              <div className="flex-1">
                <h1 className="text-4xl font-bold text-neuro-text mb-4">
                  Open Source Optimization Tools for AI Agents
                </h1>
              </div>
              <div className="flex items-center space-x-4">
                <div className="neuro-card px-4 py-2 bg-neuro-bg-light">
                  <span className="text-sm font-medium text-neuro-text">
                    {industries.reduce((total, industry) => total + industry.tools.length, 0)} Tools Available
                  </span>
                </div>
                <button
                  onClick={handleRefresh}
                  disabled={refreshing}
                  className={`neuro-button p-3 rounded-neuro-sm ${refreshing ? 'opacity-50 cursor-not-allowed' : ''}`}
                  title="Refresh MCP servers"
                >
                  <RefreshCw className={`w-5 h-5 text-neuro-text-muted ${refreshing ? 'animate-spin' : ''}`} />
                </button>
              </div>
            </div>
            <p className="text-xl text-neuro-text-light max-w-3xl mx-auto">
              Industry-specific optimization tools for AI assistants. Explore powerful operations research algorithms
              organized by industry for easy integration with your AI workflows.
            </p>
            {error && (
              <div className="mt-4 p-3 bg-neuro-bg-dark rounded-neuro-sm shadow-neuro-subtle">
                <p className="text-neuro-text text-sm">{error}</p>
              </div>
            )}
            {loading && (
              <div className="mt-4 p-3 bg-neuro-bg-light rounded-neuro-sm shadow-neuro-subtle">
                <p className="text-neuro-text-light text-sm">Scanning for MCP servers...</p>
              </div>
            )}
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Industry Sidebar */}
          <div className="lg:col-span-1">
            <div className="neuro-card p-6">
              <h2 className="text-2xl font-semibold text-neuro-text mb-6">Industries</h2>
              <div className="space-y-4">
                {loading ? (
                  <div className="space-y-4">
                    {[1, 2, 3].map((i) => (
                      <div key={i} className="neuro-input p-4 animate-pulse">
                        <div className="flex items-center space-x-3">
                          <div className="w-8 h-8 bg-neuro-bg-dark rounded-neuro-sm"></div>
                          <div className="flex-1">
                            <div className="h-4 bg-neuro-bg-dark rounded w-3/4 mb-2"></div>
                            <div className="h-3 bg-neuro-bg-dark rounded w-1/2"></div>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                ) : industries.length === 0 ? (
                  <div className="neuro-input p-4 text-center">
                    <p className="text-neuro-text-muted">No MCP servers found</p>
                    <p className="text-sm text-neuro-text-light mt-1">
                      Make sure you have MCP servers in the agent_tools directory
                    </p>
                  </div>
                ) : (
                  industries.map((industry) => (
                  <div
                    key={industry.id}
                    className={`p-4 rounded-neuro cursor-pointer transition-all duration-250 ${
                      selectedIndustry?.id === industry.id
                        ? 'neuro-pressed'
                        : 'neuro-raised hover:shadow-neuro-hover'
                    }`}
                    onClick={() => {
                      setSelectedIndustry(industry)
                      setSelectedTool(null)
                    }}
                  >
                    <div className="flex items-center justify-between">
                      <div className="flex items-center space-x-3">
                        <div className="w-12 h-12 bg-neuro-bg-dark rounded-neuro-sm flex items-center justify-center shadow-neuro-subtle">
                          <span className="text-xs font-bold text-neuro-text">{industry.icon}</span>
                        </div>
                        <div>
                          <h3 className="font-semibold text-neuro-text">{industry.name}</h3>
                          <p className="text-sm text-neuro-text-light">{industry.tools.length} tools</p>
                        </div>
                      </div>
                      <div className="flex flex-col space-y-1">
                        {healthStatus[industry.id] && (
                          <div className={`px-2 py-1 rounded-neuro-sm text-xs shadow-neuro-subtle ${
                            healthStatus[industry.id].success
                              ? 'bg-neuro-bg-light text-neuro-text'
                              : 'bg-neuro-bg-dark text-neuro-text'
                          }`}>
                            {healthStatus[industry.id].success ? 'Ready' : 'Error'}
                          </div>
                        )}
                      </div>
                    </div>
                    <p className="text-sm text-neuro-text-light mt-2">{industry.description}</p>
                  </div>
                )))}
              </div>
            </div>
          </div>

          {/* Main Content */}
          <div className="lg:col-span-2">
            {selectedIndustry ? (
              <div className="neuro-card p-6">
                <div className="flex items-center justify-between mb-6">
                  <div className="flex items-center space-x-3">
                    <div className="w-16 h-16 bg-neuro-bg-dark rounded-neuro-sm flex items-center justify-center shadow-neuro-subtle">
                      <span className="text-sm font-bold text-neuro-text">{selectedIndustry.icon}</span>
                    </div>
                    <div>
                      <h2 className="text-2xl font-semibold text-neuro-text">{selectedIndustry.name}</h2>
                      <p className="text-neuro-text-light">{selectedIndustry.description}</p>
                    </div>
                  </div>
                  <button
                    onClick={() => {
                      const mcpConfig = {
                        mcpServers: {
                          [`${selectedIndustry.id}-optimizer`]: {
                            command: "python",
                            args: [selectedIndustry.serverPath || `agent_tools/${selectedIndustry.id}/${selectedIndustry.id}_optimizer.py`]
                          }
                        }
                      };
                      copyToClipboard(JSON.stringify(mcpConfig, null, 2));
                    }}
                    className="neuro-button px-4 py-2 rounded-neuro-sm flex items-center space-x-2"
                    title="Copy MCP server configuration JSON"
                  >
                    <Copy className="w-4 h-4 text-neuro-text-muted" />
                    <span className="text-sm font-medium text-neuro-text">Copy JSON</span>
                  </button>
                </div>

                {/* Tools List */}
                <div className="space-y-4">
                  <h3 className="text-xl font-semibold text-neuro-text">Available Tools</h3>
                  {selectedIndustry.tools.map((tool, index) => (
                    <div
                      key={index}
                      className={`p-4 cursor-pointer transition-all duration-250 rounded-neuro ${
                        selectedTool?.name === tool.name
                          ? 'neuro-pressed'
                          : 'neuro-raised hover:shadow-neuro-hover'
                      }`}
                      onClick={() => setSelectedTool(selectedTool?.name === tool.name ? null : tool)}
                    >
                      <div className="flex items-center justify-between">
                        <div>
                          <h4 className="font-semibold text-neuro-text text-lg">{tool.name}</h4>
                          <p className="text-neuro-text-light mt-1">{tool.description}</p>
                        </div>
                        {selectedTool?.name === tool.name ? (
                          <ChevronDown className="w-5 h-5 text-neuro-text-muted" />
                        ) : (
                          <ChevronRight className="w-5 h-5 text-neuro-text-muted" />
                        )}
                      </div>

                      {selectedTool?.name === tool.name && (
                        <div className="mt-6 space-y-6">
                          {/* Parameters */}
                          <div>
                            <h5 className="font-semibold text-neuro-text mb-3">Parameters</h5>
                            <div className="space-y-3">
                              {tool.parameters.map((param, paramIndex) => (
                                <div key={paramIndex} className="neuro-input p-3">
                                  <div className="flex items-center space-x-2 flex-wrap">
                                    <code className="text-sm font-mono bg-neuro-bg-dark px-2 py-1 rounded-neuro-sm shadow-neuro-subtle">
                                      {param.name}
                                    </code>
                                    <span className="text-sm text-neuro-text-light">({param.type})</span>
                                    {param.required && (
                                      <span className="text-xs bg-neuro-bg-light text-neuro-text px-2 py-1 rounded-neuro-sm shadow-neuro-subtle">
                                        required
                                      </span>
                                    )}
                                    {param.default !== undefined && (
                                      <span className="text-xs bg-neuro-bg-light text-neuro-text px-2 py-1 rounded-neuro-sm shadow-neuro-subtle">
                                        default: {param.default}
                                      </span>
                                    )}
                                  </div>
                                  <p className="text-sm text-neuro-text-light mt-2">{param.description}</p>
                                </div>
                              ))}
                            </div>
                          </div>

                          {/* Returns */}
                          <div>
                            <h5 className="font-semibold text-neuro-text mb-2">Returns</h5>
                            <div className="neuro-input p-3">
                              <p className="text-neuro-text-light">{tool.returns}</p>
                            </div>
                          </div>

                          {/* Use Cases */}
                          <div>
                            <h5 className="font-semibold text-neuro-text mb-3">Use Cases</h5>
                            <div className="flex flex-wrap gap-3">
                              {tool.useCases.map((useCase, useCaseIndex) => (
                                <span
                                  key={useCaseIndex}
                                  className="bg-neuro-bg-light text-neuro-text text-sm px-3 py-2 rounded-neuro-sm shadow-neuro-subtle"
                                >
                                  {useCase}
                                </span>
                              ))}
                            </div>
                          </div>

                          {/* Example */}
                          <div>
                            <h5 className="font-semibold text-neuro-text mb-3">Example</h5>
                            <div className="space-y-4">
                              <div>
                                <div className="flex items-center justify-between mb-3">
                                  <h6 className="font-medium text-neuro-text">Input</h6>
                                  <button
                                    onClick={() => copyToClipboard(JSON.stringify(tool.example.input, null, 2))}
                                    className="neuro-button p-2 rounded-neuro-sm"
                                  >
                                    <Copy className="w-4 h-4 text-neuro-text-muted" />
                                  </button>
                                </div>
                                <pre className="code-block text-sm overflow-x-auto">
                                  {JSON.stringify(tool.example.input, null, 2)}
                                </pre>
                              </div>
                              <div>
                                <div className="flex items-center justify-between mb-3">
                                  <h6 className="font-medium text-neuro-text">Output</h6>
                                  <button
                                    onClick={() => copyToClipboard(JSON.stringify(tool.example.output, null, 2))}
                                    className="neuro-button p-2 rounded-neuro-sm"
                                  >
                                    <Copy className="w-4 h-4 text-neuro-text-muted" />
                                  </button>
                                </div>
                                <pre className="code-block text-sm overflow-x-auto">
                                  {JSON.stringify(tool.example.output, null, 2)}
                                </pre>
                              </div>
                            </div>
                          </div>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            ) : (
              <div className="neuro-card p-12 text-center">
                <Settings className="w-16 h-16 text-neuro-text-muted mx-auto mb-4" />
                <h3 className="text-xl font-semibold text-neuro-text mb-2">Select an Industry</h3>
                <p className="text-neuro-text-light">
                  Choose an industry from the sidebar to explore available optimization tools and their documentation.
                </p>
              </div>
            )}
          </div>
        </div>


      </div>
    </div>
  )
}
