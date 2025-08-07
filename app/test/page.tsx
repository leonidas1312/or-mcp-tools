'use client'

import { useState } from 'react'

export default function TestPage() {
  const [result, setResult] = useState('')
  const [loading, setLoading] = useState(false)

  const testModels = async () => {
    setLoading(true)
    try {
      const response = await fetch('/api/models')
      const data = await response.json()
      setResult(JSON.stringify(data, null, 2))
    } catch (error) {
      setResult(`Error: ${error}`)
    } finally {
      setLoading(false)
    }
  }

  const testChat = async () => {
    setLoading(true)
    try {
      const response = await fetch('/api/test-chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({}),
      })
      const data = await response.json()
      setResult(JSON.stringify(data, null, 2))
    } catch (error) {
      setResult(`Error: ${error}`)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-neuro-bg pt-16">
      <div className="container mx-auto px-4 py-8">
        <div className="neuro-card p-6">
          <h1 className="text-2xl font-bold text-neuro-text mb-6">API Test Page</h1>
          
          <div className="space-y-4 mb-6">
            <button
              onClick={testModels}
              disabled={loading}
              className="neuro-button px-4 py-2 rounded-neuro-sm disabled:opacity-50"
            >
              Test Models API
            </button>
            
            <button
              onClick={testChat}
              disabled={loading}
              className="neuro-button px-4 py-2 rounded-neuro-sm disabled:opacity-50"
            >
              Test Chat API
            </button>
          </div>

          {loading && (
            <div className="text-neuro-text">Loading...</div>
          )}

          {result && (
            <div className="neuro-input p-4">
              <pre className="text-sm overflow-auto max-h-96">
                {result}
              </pre>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
