import { NextRequest, NextResponse } from 'next/server'
import OpenAI from 'openai'

export async function POST(request: NextRequest) {
  try {
    // Get HF_TOKEN from environment variables
    const hfToken = process.env.HF_TOKEN
    if (!hfToken) {
      return NextResponse.json(
        { error: 'HF_TOKEN environment variable is not set. Please set your Hugging Face token.' },
        { status: 500 }
      )
    }

    console.log('HF_TOKEN found:', hfToken.substring(0, 10) + '...')

    // Initialize OpenAI client with Hugging Face endpoint
    const client = new OpenAI({
      baseURL: "https://router.huggingface.co/v1",
      apiKey: hfToken,
    })

    // Try different models to see which ones work
    const modelsToTry = [
      "meta-llama/Llama-3.2-3B-Instruct",
      "microsoft/DialoGPT-medium",
      "HuggingFaceH4/zephyr-7b-beta",
      "mistralai/Mistral-7B-Instruct-v0.1"
    ]

    const requestParams = {
      model: modelsToTry[0], // Try first option
      messages: [
        { role: "user" as const, content: "Hello! Can you tell me a short joke?" }
      ],
      max_tokens: 100,
      temperature: 0.7,
    }

    console.log('Making request with params:', JSON.stringify(requestParams, null, 2))

    const completion = await client.chat.completions.create(requestParams)
    
    console.log('Response received:', JSON.stringify(completion, null, 2))
    
    // Extract the assistant's response
    const assistantMessage = completion.choices?.[0]?.message
    if (!assistantMessage) {
      return NextResponse.json(
        { error: 'No response from the model' },
        { status: 500 }
      )
    }

    return NextResponse.json({
      content: assistantMessage.content || 'I apologize, but I couldn\'t generate a response.',
      success: true
    })

  } catch (error: any) {
    console.error('Test Chat API error:', error)
    console.error('Error details:', {
      status: error.status,
      message: error.message,
      code: error.code,
      type: error.type,
      param: error.param,
      headers: error.headers
    })

    // Try to make a direct fetch to see the raw error
    try {
      const directResponse = await fetch('https://router.huggingface.co/v1/chat/completions', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${process.env.HF_TOKEN}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          model: "meta-llama/Llama-3.2-3B-Instruct",
          messages: [{ role: "user", content: "Hello!" }],
          max_tokens: 50
        }),
      })

      const responseText = await directResponse.text()
      console.error('Direct fetch response:', {
        status: directResponse.status,
        statusText: directResponse.statusText,
        body: responseText
      })
    } catch (directError) {
      console.error('Direct fetch error:', directError)
    }

    return NextResponse.json(
      {
        error: error.message || 'Internal server error',
        status: error.status,
        details: {
          code: error.code,
          type: error.type,
          param: error.param
        }
      },
      { status: error.status || 500 }
    )
  }
}
