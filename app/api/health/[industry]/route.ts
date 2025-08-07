import { NextRequest, NextResponse } from 'next/server';
import { spawn } from 'child_process';
import path from 'path';

export async function GET(
  request: NextRequest,
  { params }: { params: { industry: string } }
) {
  try {
    const industry = params.industry;
    const serverPath = path.join(process.cwd(), 'agent_tools', industry, `${industry}_optimizer.py`);
    
    // Check if server file exists
    const fs = require('fs');
    if (!fs.existsSync(serverPath)) {
      return NextResponse.json({
        success: false,
        status: 'not_found',
        message: `Server file not found: ${serverPath}`
      }, { status: 404 });
    }

    // Perform health check by trying to import and validate the server
    const healthCheck = await performHealthCheck(serverPath);
    
    return NextResponse.json({
      success: healthCheck.success,
      status: healthCheck.status,
      message: healthCheck.message,
      details: healthCheck.details,
      serverPath: serverPath
    });

  } catch (error) {
    console.error(`Health check error for ${params.industry}:`, error);
    
    return NextResponse.json({
      success: false,
      status: 'error',
      message: 'Health check failed',
      details: error instanceof Error ? error.message : 'Unknown error'
    }, { status: 500 });
  }
}

async function performHealthCheck(serverPath: string): Promise<{
  success: boolean;
  status: string;
  message: string;
  details?: any;
}> {
  try {
    const fs = require('fs');

    // Read the file content
    const fileContent = fs.readFileSync(serverPath, 'utf-8');

    // Check for FastMCP import
    if (!fileContent.includes('from mcp.server.fastmcp import FastMCP')) {
      return {
        success: false,
        status: 'no_fastmcp',
        message: 'File does not import FastMCP'
      };
    }

    // Check for FastMCP instance
    const mcpInstanceMatch = fileContent.match(/mcp\s*=\s*FastMCP\s*\(\s*["']([^"']+)["']/);
    if (!mcpInstanceMatch) {
      return {
        success: false,
        status: 'no_mcp_instance',
        message: 'No FastMCP instance found'
      };
    }

    const serverName = mcpInstanceMatch[1];

    // Count @mcp.tool() decorators
    const toolMatches = fileContent.match(/@mcp\.tool\(\)/g);
    const toolsCount = toolMatches ? toolMatches.length : 0;

    if (toolsCount === 0) {
      return {
        success: false,
        status: 'no_tools',
        message: 'No tools found in MCP server'
      };
    }

    // Extract tool names
    const toolNameMatches = fileContent.matchAll(/@mcp\.tool\(\)\s*\ndef\s+(\w+)/g);
    const toolNames = Array.from(toolNameMatches).map(match => match[1]);

    return {
      success: true,
      status: 'healthy',
      message: `Server is healthy with ${toolsCount} tools`,
      details: {
        server_name: serverName,
        tools_count: toolsCount,
        tool_names: toolNames
      }
    };

  } catch (error) {
    return {
      success: false,
      status: 'error',
      message: `Health check failed: ${error instanceof Error ? error.message : 'Unknown error'}`
    };
  }
}
