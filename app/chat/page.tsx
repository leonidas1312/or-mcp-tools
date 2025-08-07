'use client'

import { useState, useRef, useEffect } from 'react'
import { Send, Bot, User, Copy, Settings, Plus, Trash2, Key, Eye, EyeOff } from 'lucide-react'
import ToolExamples from '../../components/ToolExamples'

interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  timestamp: Date
  toolCalls?: any[]
  reasoning?: string
}

interface Tool {
  name: string
  description: string
  schema: any
}

export default function ChatPage() {
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [tools, setTools] = useState<Tool[]>([])
  const [showToolsPanel, setShowToolsPanel] = useState(false)
  const [newToolJson, setNewToolJson] = useState('')
  const [hfToken, setHfToken] = useState('')
  const [showTokenInput, setShowTokenInput] = useState(true)
  const [showToken, setShowToken] = useState(false)
  const [isTokenValid, setIsTokenValid] = useState(false)
  const messagesEndRef = useRef<HTMLDivElement>(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  // Check if token is valid on component mount
  useEffect(() => {
    if (hfToken && hfToken.startsWith('hf_') && hfToken.length > 10) {
      setIsTokenValid(true)
      setShowTokenInput(false)
    } else {
      setIsTokenValid(false)
    }
  }, [hfToken])

  const validateAndSetToken = () => {
    if (hfToken && hfToken.startsWith('hf_') && hfToken.length > 10) {
      setIsTokenValid(true)
      setShowTokenInput(false)
    } else {
      alert('Please enter a valid Hugging Face token (starts with hf_)')
    }
  }

  const sendMessage = async () => {
    if (!input.trim() || isLoading || !isTokenValid) return

    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: input,
      timestamp: new Date()
    }

    setMessages(prev => [...prev, userMessage])
    setInput('')
    setIsLoading(true)

    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${hfToken}`,
        },
        body: JSON.stringify({
          messages: [...messages, userMessage].map(m => ({
            role: m.role,
            content: m.content
          })),
          tools: tools.length > 0 ? tools.map(t => t.schema) : undefined
        }),
      })

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.error || 'Failed to send message')
      }

      const data = await response.json()

      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: data.content,
        timestamp: new Date(),
        toolCalls: data.tool_calls,
        reasoning: data.reasoning
      }

      setMessages(prev => [...prev, assistantMessage])

      // Handle tool calls if present
      if (data.tool_calls && data.tool_calls.length > 0) {
        // For now, just show that tools were called
        // In a real implementation, you'd execute the tools and continue the conversation
        console.log('Tool calls detected:', data.tool_calls)
      }
    } catch (error: any) {
      console.error('Error sending message:', error)
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: `Error: ${error.message}`,
        timestamp: new Date()
      }
      setMessages(prev => [...prev, errorMessage])
    } finally {
      setIsLoading(false)
    }
  }

  const addTool = () => {
    try {
      const toolSchema = JSON.parse(newToolJson)
      const newTool: Tool = {
        name: toolSchema.function?.name || toolSchema.name || 'Unnamed Tool',
        description: toolSchema.function?.description || toolSchema.description || 'No description',
        schema: toolSchema
      }
      setTools(prev => [...prev, newTool])
      setNewToolJson('')
    } catch (error) {
      alert('Invalid JSON format. Please check your tool definition.')
    }
  }

  const removeTool = (index: number) => {
    setTools(prev => prev.filter((_, i) => i !== index))
  }

  const clearChat = () => {
    setMessages([])
  }

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text)
  }

  return (
    <div className="min-h-screen bg-neuro-bg pt-16">
      <div className="container mx-auto px-4 py-8 h-screen flex">
        {/* Main Chat Area */}
        <div className="flex-1 flex flex-col mr-4">
          {/* Chat Header */}
          <div className="neuro-card p-4 mb-4 flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div className="neuro-card p-2">
                <Bot className="w-6 h-6 text-neuro-text" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-neuro-text">GPT-OSS Chat</h1>
                <p className="text-sm text-neuro-text-light">
                  Powered by Hugging Face Inference
                  {isTokenValid && <span className="ml-2 text-green-500">✓ Connected</span>}
                </p>
              </div>
            </div>
            <div className="flex items-center space-x-2">
              <button
                onClick={() => setShowTokenInput(!showTokenInput)}
                className={`neuro-button px-3 py-2 rounded-neuro-sm flex items-center space-x-2 ${
                  showTokenInput ? 'neuro-pressed' : ''
                }`}
              >
                <Key className="w-4 h-4 text-neuro-text-muted" />
                <span className="text-sm text-neuro-text">Token</span>
              </button>
              <button
                onClick={() => setShowToolsPanel(!showToolsPanel)}
                className={`neuro-button px-3 py-2 rounded-neuro-sm flex items-center space-x-2 ${
                  showToolsPanel ? 'neuro-pressed' : ''
                }`}
              >
                <Settings className="w-4 h-4 text-neuro-text-muted" />
                <span className="text-sm text-neuro-text">Tools ({tools.length})</span>
              </button>
              <button
                onClick={clearChat}
                className="neuro-button px-3 py-2 rounded-neuro-sm flex items-center space-x-2"
              >
                <Trash2 className="w-4 h-4 text-neuro-text-muted" />
                <span className="text-sm text-neuro-text">Clear</span>
              </button>
            </div>
          </div>

          {/* Token Input Panel */}
          {showTokenInput && (
            <div className="neuro-card p-4 mb-4">
              <h3 className="font-semibold text-neuro-text mb-3">Hugging Face Token</h3>
              <p className="text-sm text-neuro-text-light mb-3">
                Enter your Hugging Face token to access GPT-OSS models.
                <a
                  href="https://huggingface.co/settings/tokens/new?ownUserPermissions=inference.serverless.write&tokenType=fineGrained"
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-blue-400 hover:text-blue-300 ml-1"
                >
                  Get your token here
                </a>
              </p>
              <div className="flex space-x-3">
                <div className="flex-1 relative">
                  <input
                    type={showToken ? "text" : "password"}
                    value={hfToken}
                    onChange={(e) => setHfToken(e.target.value)}
                    placeholder="hf_..."
                    className="w-full neuro-input p-3 text-neuro-text placeholder-neuro-text-muted pr-10"
                  />
                  <button
                    onClick={() => setShowToken(!showToken)}
                    className="absolute right-2 top-1/2 transform -translate-y-1/2 text-neuro-text-muted hover:text-neuro-text"
                  >
                    {showToken ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                  </button>
                </div>
                <button
                  onClick={validateAndSetToken}
                  className="neuro-button px-6 py-3 rounded-neuro-sm"
                >
                  Connect
                </button>
              </div>
            </div>
          )}

          {/* Messages */}
          <div className="flex-1 neuro-card p-4 overflow-y-auto mb-4">
            {messages.length === 0 ? (
              <div className="text-center py-12">
                <Bot className="w-16 h-16 text-neuro-text-muted mx-auto mb-4" />
                <h3 className="text-lg font-semibold text-neuro-text mb-2">Start a conversation</h3>
                <p className="text-neuro-text-light">
                  Ask me anything! I'm powered by GPT-OSS and can help with optimization, coding, and more.
                </p>
              </div>
            ) : (
              <div className="space-y-4">
                {messages.map((message) => (
                  <div
                    key={message.id}
                    className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
                  >
                    <div
                      className={`max-w-[80%] p-4 rounded-neuro ${
                        message.role === 'user'
                          ? 'neuro-pressed bg-neuro-bg-light'
                          : 'neuro-raised'
                      }`}
                    >
                      <div className="flex items-start space-x-3">
                        <div className="neuro-card p-2 flex-shrink-0">
                          {message.role === 'user' ? (
                            <User className="w-4 h-4 text-neuro-text" />
                          ) : (
                            <Bot className="w-4 h-4 text-neuro-text" />
                          )}
                        </div>
                        <div className="flex-1">
                          <div className="flex items-center justify-between mb-2">
                            <span className="text-sm font-medium text-neuro-text">
                              {message.role === 'user' ? 'You' : 'GPT-OSS'}
                            </span>
                            <button
                              onClick={() => copyToClipboard(message.content)}
                              className="neuro-button p-1 rounded-neuro-sm"
                            >
                              <Copy className="w-3 h-3 text-neuro-text-muted" />
                            </button>
                          </div>
                          {/* Reasoning (Chain of Thought) */}
                          {message.reasoning && (
                            <div className="mb-3 p-3 neuro-input rounded-neuro-sm border-l-4 border-blue-400">
                              <div className="text-xs font-semibold text-blue-400 mb-1">Chain of Thought</div>
                              <div className="text-sm text-neuro-text-light whitespace-pre-wrap">
                                {message.reasoning}
                              </div>
                            </div>
                          )}

                          {/* Tool Calls */}
                          {message.toolCalls && message.toolCalls.length > 0 && (
                            <div className="mb-3 space-y-2">
                              {message.toolCalls.map((toolCall, index) => (
                                <div key={index} className="p-3 neuro-input rounded-neuro-sm border-l-4 border-orange-400">
                                  <div className="text-xs font-semibold text-orange-400 mb-1">
                                    Tool Call: {toolCall.function?.name || toolCall.name}
                                  </div>
                                  <div className="text-sm text-neuro-text-light">
                                    <pre className="whitespace-pre-wrap">
                                      {JSON.stringify(toolCall.function?.arguments || toolCall.arguments, null, 2)}
                                    </pre>
                                  </div>
                                </div>
                              ))}
                            </div>
                          )}

                          <div className="text-neuro-text whitespace-pre-wrap">
                            {message.content}
                          </div>
                          <div className="text-xs text-neuro-text-muted mt-2">
                            {message.timestamp.toLocaleTimeString()}
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                ))}
                {isLoading && (
                  <div className="flex justify-start">
                    <div className="max-w-[80%] p-4 rounded-neuro neuro-raised">
                      <div className="flex items-center space-x-3">
                        <div className="neuro-card p-2">
                          <Bot className="w-4 h-4 text-neuro-text animate-pulse" />
                        </div>
                        <div className="text-neuro-text">Thinking...</div>
                      </div>
                    </div>
                  </div>
                )}
                <div ref={messagesEndRef} />
              </div>
            )}
          </div>

          {/* Input */}
          <div className="neuro-card p-4">
            {!isTokenValid && (
              <div className="mb-3 p-3 bg-yellow-500/10 border border-yellow-500/20 rounded-neuro-sm">
                <p className="text-sm text-yellow-400">
                  Please enter your Hugging Face token above to start chatting.
                </p>
              </div>
            )}
            <div className="flex space-x-3">
              <input
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyPress={(e) => e.key === 'Enter' && sendMessage()}
                placeholder={isTokenValid ? "Type your message..." : "Enter your HF token first..."}
                className="flex-1 neuro-input p-3 text-neuro-text placeholder-neuro-text-muted"
                disabled={isLoading || !isTokenValid}
              />
              <button
                onClick={sendMessage}
                disabled={isLoading || !input.trim() || !isTokenValid}
                className="neuro-button px-6 py-3 rounded-neuro-sm disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <Send className="w-5 h-5 text-neuro-text" />
              </button>
            </div>
          </div>
        </div>

        {/* Tools Panel */}
        {showToolsPanel && (
          <div className="w-96 flex flex-col">
            <div className="neuro-card p-4 mb-4">
              <h2 className="text-lg font-semibold text-neuro-text mb-4">Tools</h2>
              
              {/* Export Tools */}
              {tools.length > 0 && (
                <div className="mb-4 p-3 neuro-input">
                  <h3 className="font-medium text-neuro-text mb-3">Export Tools</h3>
                  <div className="flex space-x-2">
                    <button
                      onClick={() => {
                        const openaiFormat = tools.map(t => t.schema)
                        copyToClipboard(JSON.stringify(openaiFormat, null, 2))
                      }}
                      className="flex-1 neuro-button py-2 rounded-neuro-sm flex items-center justify-center space-x-2"
                    >
                      <Copy className="w-3 h-3 text-neuro-text" />
                      <span className="text-xs text-neuro-text">OpenAI Format</span>
                    </button>
                    <button
                      onClick={() => {
                        const gptOssFormat = tools.map(t => ({
                          name: t.schema.function.name,
                          description: t.schema.function.description,
                          parameters: t.schema.function.parameters
                        }))
                        copyToClipboard(JSON.stringify(gptOssFormat, null, 2))
                      }}
                      className="flex-1 neuro-button py-2 rounded-neuro-sm flex items-center justify-center space-x-2"
                    >
                      <Copy className="w-3 h-3 text-neuro-text" />
                      <span className="text-xs text-neuro-text">GPT-OSS Format</span>
                    </button>
                  </div>
                </div>
              )}

              {/* Current Tools */}
              <div className="space-y-3 mb-4">
                {tools.map((tool, index) => (
                  <div key={index} className="neuro-input p-3">
                    <div className="flex items-center justify-between mb-2">
                      <span className="font-medium text-neuro-text">{tool.name}</span>
                      <button
                        onClick={() => removeTool(index)}
                        className="neuro-button p-1 rounded-neuro-sm"
                      >
                        <Trash2 className="w-3 h-3 text-neuro-text-muted" />
                      </button>
                    </div>
                    <p className="text-sm text-neuro-text-light">{tool.description}</p>
                  </div>
                ))}
              </div>

              {/* Add New Tool */}
              <div className="space-y-3">
                <h3 className="font-medium text-neuro-text">Add Tool</h3>
                <textarea
                  value={newToolJson}
                  onChange={(e) => setNewToolJson(e.target.value)}
                  placeholder="Paste tool JSON schema here..."
                  className="w-full h-32 neuro-input p-3 text-sm text-neuro-text placeholder-neuro-text-muted resize-none"
                />
                <button
                  onClick={addTool}
                  disabled={!newToolJson.trim()}
                  className="w-full neuro-button py-2 rounded-neuro-sm disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center space-x-2"
                >
                  <Plus className="w-4 h-4 text-neuro-text" />
                  <span className="text-sm text-neuro-text">Add Tool</span>
                </button>
              </div>

              {/* Tool Examples */}
              <div className="mt-6 pt-6 border-t border-neuro-bg-dark">
                <ToolExamples onToolSelect={setNewToolJson} />
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
