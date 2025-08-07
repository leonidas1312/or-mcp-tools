import { NextRequest, NextResponse } from 'next/server';
import { MCPScanner } from '../../../lib/mcp-scanner';
import path from 'path';

// Cache for industries data
let cachedIndustries: any = null;
let lastScanTime = 0;
const CACHE_DURATION = 5 * 60 * 1000; // 5 minutes

export async function GET(request: NextRequest) {
  try {
    const now = Date.now();
    
    // Check if we need to refresh the cache
    if (!cachedIndustries || (now - lastScanTime) > CACHE_DURATION) {
      console.log('Scanning for MCP servers...');
      
      // Get the absolute path to agent_tools directory
      const agentToolsPath = path.join(process.cwd(), 'agent_tools');
      
      const scanner = new MCPScanner(agentToolsPath);
      const industries = await scanner.scanForServers();
      
      cachedIndustries = industries;
      lastScanTime = now;
      
      console.log(`Found ${industries.length} industries with MCP servers`);
    }

    return NextResponse.json({
      success: true,
      data: cachedIndustries,
      lastUpdated: new Date(lastScanTime).toISOString()
    });

  } catch (error) {
    console.error('Error in industries API:', error);
    
    return NextResponse.json({
      success: false,
      error: 'Failed to scan for MCP servers',
      details: error instanceof Error ? error.message : 'Unknown error'
    }, { status: 500 });
  }
}

export async function POST(request: NextRequest) {
  try {
    // Force refresh the cache
    console.log('Force refreshing MCP servers cache...');
    
    const agentToolsPath = path.join(process.cwd(), 'agent_tools');
    const scanner = new MCPScanner(agentToolsPath);
    const industries = await scanner.scanForServers();
    
    cachedIndustries = industries;
    lastScanTime = Date.now();
    
    return NextResponse.json({
      success: true,
      data: cachedIndustries,
      message: 'Cache refreshed successfully',
      lastUpdated: new Date(lastScanTime).toISOString()
    });

  } catch (error) {
    console.error('Error refreshing industries cache:', error);
    
    return NextResponse.json({
      success: false,
      error: 'Failed to refresh MCP servers cache',
      details: error instanceof Error ? error.message : 'Unknown error'
    }, { status: 500 });
  }
}
