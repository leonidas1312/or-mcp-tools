import { NextRequest, NextResponse } from 'next/server'

export async function GET(request: NextRequest) {
  try {
    // Get HF_TOKEN from environment variables
    const hfToken = process.env.HF_TOKEN
    if (!hfToken) {
      return NextResponse.json(
        { error: 'HF_TOKEN environment variable is not set.' },
        { status: 500 }
      )
    }

    // Fetch available models from Hugging Face
    const response = await fetch('https://router.huggingface.co/v1/models', {
      headers: {
        'Authorization': `Bearer ${hfToken}`,
        'Content-Type': 'application/json',
      },
    })

    if (!response.ok) {
      const errorText = await response.text()
      console.error('Models API error:', errorText)
      return NextResponse.json(
        { error: `Models API error: ${response.status} ${response.statusText}` },
        { status: response.status }
      )
    }

    const data = await response.json()
    
    // Filter for GPT-OSS models
    const gptOssModels = data.data?.filter((model: any) => 
      model.id?.includes('gpt-oss') || model.id?.includes('openai')
    ) || []

    return NextResponse.json({
      all_models: data.data || [],
      gpt_oss_models: gptOssModels,
      total_models: data.data?.length || 0
    })

  } catch (error: any) {
    console.error('Models API error:', error)
    return NextResponse.json(
      { error: error.message || 'Internal server error' },
      { status: 500 }
    )
  }
}
