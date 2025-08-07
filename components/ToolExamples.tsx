'use client'

import { useState } from 'react'
import { Copy, ChevronDown, ChevronRight, Download } from 'lucide-react'

const exampleTools = [
  {
    name: "Weather Tool",
    description: "Get current weather information for any location",
    json: {
      "type": "function",
      "function": {
        "name": "get_current_weather",
        "description": "Get the current weather in a given location",
        "parameters": {
          "type": "object",
          "properties": {
            "location": {
              "type": "string",
              "description": "The city and state, e.g. San Francisco, CA"
            },
            "unit": {
              "type": "string",
              "enum": ["celsius", "fahrenheit"],
              "description": "Temperature unit"
            }
          },
          "required": ["location"]
        }
      }
    }
  },
  {
    name: "Supply Chain Optimizer",
    description: "Optimize supply chain logistics using OR-Tools",
    json: {
      "type": "function",
      "function": {
        "name": "optimize_supply_chain",
        "description": "Optimize supply chain logistics and transportation",
        "parameters": {
          "type": "object",
          "properties": {
            "suppliers": {
              "type": "array",
              "items": {
                "type": "object",
                "properties": {
                  "name": {"type": "string"},
                  "location": {"type": "string"},
                  "capacity": {"type": "number"}
                }
              },
              "description": "List of suppliers with their details"
            },
            "demand_points": {
              "type": "array",
              "items": {
                "type": "object",
                "properties": {
                  "name": {"type": "string"},
                  "location": {"type": "string"},
                  "demand": {"type": "number"}
                }
              },
              "description": "List of demand points"
            }
          },
          "required": ["suppliers", "demand_points"]
        }
      }
    }
  },
  {
    name: "Math Calculator",
    description: "Perform complex mathematical calculations",
    json: {
      "type": "function",
      "function": {
        "name": "calculate",
        "description": "Perform mathematical calculations and solve equations",
        "parameters": {
          "type": "object",
          "properties": {
            "expression": {
              "type": "string",
              "description": "Mathematical expression to evaluate"
            },
            "operation": {
              "type": "string",
              "enum": ["evaluate", "solve", "derivative", "integral"],
              "description": "Type of mathematical operation"
            }
          },
          "required": ["expression"]
        }
      }
    }
  }
]

interface ToolExamplesProps {
  onToolSelect: (toolJson: string) => void
}

export default function ToolExamples({ onToolSelect }: ToolExamplesProps) {
  const [expandedTool, setExpandedTool] = useState<number | null>(null)

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text)
  }

  const convertToGptOssFormat = (tool: any) => {
    // Convert OpenAI format to GPT-OSS harmony format
    return {
      name: tool.function.name,
      description: tool.function.description,
      parameters: tool.function.parameters
    }
  }

  return (
    <div className="space-y-4">
      <h3 className="font-semibold text-neuro-text mb-3">Example Tools</h3>
      <p className="text-sm text-neuro-text-light mb-4">
        Click the copy button for OpenAI format or the download button for GPT-OSS format.
        Then paste the JSON schema in the "Add Tool" section above.
      </p>
      
      {exampleTools.map((tool, index) => (
        <div key={index} className="neuro-input p-3">
          <div 
            className="flex items-center justify-between cursor-pointer"
            onClick={() => setExpandedTool(expandedTool === index ? null : index)}
          >
            <div>
              <h4 className="font-medium text-neuro-text">{tool.name}</h4>
              <p className="text-sm text-neuro-text-light">{tool.description}</p>
            </div>
            <div className="flex items-center space-x-2">
              <button
                onClick={(e) => {
                  e.stopPropagation()
                  const jsonString = JSON.stringify(tool.json, null, 2)
                  copyToClipboard(jsonString)
                  onToolSelect(jsonString)
                }}
                className="neuro-button p-2 rounded-neuro-sm"
                title="Copy OpenAI format"
              >
                <Copy className="w-3 h-3 text-neuro-text-muted" />
              </button>
              <button
                onClick={(e) => {
                  e.stopPropagation()
                  const gptOssFormat = convertToGptOssFormat(tool.json)
                  const jsonString = JSON.stringify(gptOssFormat, null, 2)
                  copyToClipboard(jsonString)
                  onToolSelect(jsonString)
                }}
                className="neuro-button p-2 rounded-neuro-sm"
                title="Copy GPT-OSS format"
              >
                <Download className="w-3 h-3 text-neuro-text-muted" />
              </button>
              {expandedTool === index ? (
                <ChevronDown className="w-4 h-4 text-neuro-text-muted" />
              ) : (
                <ChevronRight className="w-4 h-4 text-neuro-text-muted" />
              )}
            </div>
          </div>
          
          {expandedTool === index && (
            <div className="mt-3 pt-3 border-t border-neuro-bg-dark">
              <pre className="code-block text-xs overflow-x-auto">
                {JSON.stringify(tool.json, null, 2)}
              </pre>
            </div>
          )}
        </div>
      ))}
    </div>
  )
}
