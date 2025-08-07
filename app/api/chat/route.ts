import { NextRequest, NextResponse } from 'next/server'
import OpenAI from 'openai'

interface ChatMessage {
  role: 'user' | 'assistant'
  content: string
}

interface ChatRequest {
  messages: ChatMessage[]
  tools?: any[]
}

// Function to extract reasoning/chain of thought from GPT-OSS response
function extractReasoning(content: string | null): string | undefined {
  if (!content) return undefined

  // GPT-OSS uses harmony format with reasoning sections
  // Look for reasoning patterns in the response
  const reasoningPatterns = [
    /(?:Let me think|I need to|First,|To solve this|My approach)/i,
    /(?:Step \d+|Analysis:|Reasoning:|Chain of thought:)/i
  ]

  for (const pattern of reasoningPatterns) {
    if (pattern.test(content)) {
      // Extract the reasoning part (this is a simplified extraction)
      const lines = content.split('\n')
      const reasoningLines = lines.filter(line =>
        line.includes('think') ||
        line.includes('analyze') ||
        line.includes('step') ||
        line.includes('approach')
      )

      if (reasoningLines.length > 0) {
        return reasoningLines.join('\n')
      }
    }
  }

  return undefined
}

export async function POST(request: NextRequest) {
  try {
    const { messages, tools }: ChatRequest = await request.json()

    // Get HF_TOKEN from Authorization header or environment variables
    const authHeader = request.headers.get('authorization')
    let hfToken = process.env.HF_TOKEN

    if (authHeader && authHeader.startsWith('Bearer ')) {
      hfToken = authHeader.substring(7) // Remove 'Bearer ' prefix
    }

    if (!hfToken) {
      return NextResponse.json(
        { error: 'HF_TOKEN not provided. Please set your Hugging Face token.' },
        { status: 401 }
      )
    }

    // Initialize OpenAI client with Hugging Face endpoint
    const client = new OpenAI({
      baseURL: "https://router.huggingface.co/v1",
      apiKey: hfToken,
    })

    // Prepare the request parameters
    const requestParams: any = {
      model: "openai/gpt-oss-120b:fireworks-ai",
      messages: messages,
      max_tokens: 1000,
      temperature: 0.7,
    }

    // Add tools if provided
    if (tools && tools.length > 0) {
      requestParams.tools = tools
      requestParams.tool_choice = "auto"
    }

    const completion = await client.chat.completions.create(requestParams)

    // Extract the assistant's response
    const assistantMessage = completion.choices?.[0]?.message
    if (!assistantMessage) {
      return NextResponse.json(
        { error: 'No response from the model' },
        { status: 500 }
      )
    }

    // Handle tool calls if present
    if (assistantMessage.tool_calls) {
      return NextResponse.json({
        content: assistantMessage.content || 'I need to use some tools to help you.',
        tool_calls: assistantMessage.tool_calls,
        reasoning: extractReasoning(assistantMessage.content)
      })
    }

    return NextResponse.json({
      content: assistantMessage.content || 'I apologize, but I couldn\'t generate a response.',
      reasoning: extractReasoning(assistantMessage.content)
    })

  } catch (error: any) {
    console.error('Chat API error:', error)
    console.error('Error details:', {
      status: error.status,
      message: error.message,
      body: error.body,
      headers: error.headers
    })

    // Handle specific OpenAI/HF errors
    if (error.status === 400) {
      return NextResponse.json(
        { error: 'Bad request. The model or request format may be incorrect. Please try again.' },
        { status: 400 }
      )
    }

    if (error.status === 401) {
      return NextResponse.json(
        { error: 'Invalid HF_TOKEN. Please check your Hugging Face token.' },
        { status: 401 }
      )
    }

    if (error.status === 429) {
      return NextResponse.json(
        { error: 'Rate limit exceeded. Please try again later.' },
        { status: 429 }
      )
    }

    return NextResponse.json(
      { error: error.message || 'Internal server error' },
      { status: 500 }
    )
  }
}
