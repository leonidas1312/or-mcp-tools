export interface Tool {
  name: string;
  description: string;
  parameters: Parameter[];
  returns: string;
  useCases: string[];
  example: {
    input: any;
    output: any;
  };
}

export interface Parameter {
  name: string;
  type: string;
  description: string;
  required: boolean;
  default?: any;
}

export interface Industry {
  id: string;
  name: string;
  description: string;
  icon: string;
  status: 'ready' | 'development';
  tools: Tool[];
  serverPath?: string;
}

// Dynamic industries data - will be populated from API
let industriesCache: Industry[] = [];

// Function to fetch industries from API
export async function fetchIndustries(): Promise<Industry[]> {
  try {
    const response = await fetch('/api/industries');
    const result = await response.json();

    if (result.success) {
      industriesCache = result.data;
      return result.data;
    } else {
      console.error('Failed to fetch industries:', result.error);
      return getFallbackIndustries();
    }
  } catch (error) {
    console.error('Error fetching industries:', error);
    return getFallbackIndustries();
  }
}

// Function to refresh industries cache
export async function refreshIndustries(): Promise<Industry[]> {
  try {
    const response = await fetch('/api/industries', { method: 'POST' });
    const result = await response.json();

    if (result.success) {
      industriesCache = result.data;
      return result.data;
    } else {
      console.error('Failed to refresh industries:', result.error);
      return industriesCache;
    }
  } catch (error) {
    console.error('Error refreshing industries:', error);
    return industriesCache;
  }
}

// Get current industries (for compatibility)
export function getIndustries(): Industry[] {
  return industriesCache;
}

// Fallback industries data (minimal set for when API fails)
function getFallbackIndustries(): Industry[] {
  return [
    {
      id: 'manufacturing',
      name: 'Manufacturing',
      description: 'Production planning, resource allocation, and scheduling optimization',
      icon: 'MFG',
      status: 'ready',
      tools: [
        {
          name: 'optimize_supply_chain',
          description: 'Optimize supply chain distribution using linear programming.',
          parameters: [
            { name: 'suppliers', type: 'list', description: 'List of suppliers', required: true },
            { name: 'customers', type: 'list', description: 'List of customers', required: true },
            { name: 'transport_costs', type: 'dict', description: 'Transport costs', required: true }
          ],
          returns: 'Optimization result',
          useCases: ['Supply chain optimization'],
          example: {
            input: { suppliers: [], customers: [], transport_costs: {} },
            output: { status: "optimal" }
          }
        }
      ]
    }
  ];
}

// Export for compatibility with existing code
export const industries = industriesCache;
