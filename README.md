# OR-Tools MCP Servers

A collection of Model Context Protocol (MCP) servers providing AI assistants with access to powerful operations research optimization tools for easy selection and use. This repository is part of the [Model Context Protocol](https://modelcontextprotocol.io/) (MCP) project.

## **Repository Structure**

```
or-mcp-tools/
├── agent_tools/               # MCP Server implementations
│   ├── manufacturing/         # Manufacturing & production optimization
│   ├── logistics/            # Supply chain & transportation optimization
│   ├── aerospace/            # Flight planning & satellite scheduling
│   ├── finance/              # Portfolio & capital allocation optimization
│   ├── healthcare/           # Hospital operations & resource allocation
│   └── heuristic_cryptography/ # Quantum optimization for ECDLP
├── app/                      # Next.js web application
│   ├── api/                  # API routes for health checks and tool discovery
│   ├── chat/                 # Chat interface page
│   └── page.tsx              # Main tool browser page
├── components/               # React components
├── data/                     # Tool definitions and data structures
└── lib/                      # Utility libraries (MCP scanner, etc.)
```

## **Quick Start Guide**

### **Web Interface**

1. **Clone and Install**
   ```bash
   git clone https://github.com/leonidas1312/or-mcp-tools.git
   cd or-mcp-tools
   npm install
   ```

2. **Start the Application**
   ```bash
   npm run dev
   # Visit: http://localhost:3000
   ```

3. **Browse Tools**
   - Main page shows all available MCP servers and tools
   - Click on industries to explore available optimization tools
   - Copy JSON configurations for easy integration with AI agents

### **Chat Interface**

1. **Get Hugging Face Token**
   ```bash
   # Visit: https://huggingface.co/settings/tokens/new?ownUserPermissions=inference.serverless.write&tokenType=fineGrained
   # Create token with inference.serverless.write permissions
   ```

2. **Using the Chat**
   - Enter your Hugging Face token when prompted
   - Add MCP tools dynamically using the tools panel
   - Chat with GPT-OSS models with access to optimization tools

### **Using MCP Servers with AI Agents**

The web interface provides easy copy-paste JSON configurations for popular AI agents. Here's how to integrate:

#### **Prerequisites**

```bash
# Create Python virtual environment for MCP servers
python -m venv venv

# Activate environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install mcp ortools fastmcp
```

#### **Test MCP Servers**

```bash
# Test individual servers
cd agent_tools/logistics
python logistics_optimizer.py

# Or test directly with Python
python -c "
import sys
sys.path.append('agent_tools/logistics')
from logistics_optimizer import optimize_distribution_network
result = optimize_distribution_network(
    suppliers=[{'id': 'S1', 'capacity': 100, 'cost_per_unit': 2.0}],
    customers=[{'id': 'C1', 'demand': 80}],
    transport_costs={'0_0': 5.0}
)
print(result)
"
```

## **AI Agent Integration**

### **Method 1: Using the Web Interface (Recommended)**

1. **Browse Tools**: Visit `http://localhost:3000` to see all available MCP servers
2. **Copy Configuration**: Click "Copy JSON" button next to any industry
3. **Paste into AI Agent**: Use the copied JSON in your AI agent configuration

### **Method 2: Manual Configuration**

#### **For Augment Agent / Cursor IDE:**

Create `.cursor/mcp.json` in your project root:

```json
{
  "mcpServers": {
    "logistics-optimizer": {
      "command": "C:\\path\\to\\python.exe",
      "args": ["C:\\path\\to\\or-mcp-tools\\agent_tools\\logistics\\logistics_optimizer.py"]
    },
    "finance-optimizer": {
      "command": "C:\\path\\to\\python.exe",
      "args": ["C:\\path\\to\\or-mcp-tools\\agent_tools\\finance\\finance_optimizer.py"]
    },
    "manufacturing-optimizer": {
      "command": "C:\\path\\to\\python.exe",
      "args": ["C:\\path\\to\\or-mcp-tools\\agent_tools\\manufacturing\\manufacturing_optimizer.py"]
    }
  }
}
```

#### **For Claude Desktop:**

Add to your Claude configuration file:

**Windows**: `%APPDATA%\Claude\claude_desktop_config.json`
**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "logistics-optimizer": {
      "command": "python",
      "args": ["/path/to/or-mcp-tools/agent_tools/logistics/logistics_optimizer.py"]
    },
    "aerospace-optimizer": {
      "command": "python",
      "args": ["/path/to/or-mcp-tools/agent_tools/aerospace/aerospace_optimizer.py"]
    }
  }
}
```

#### **For GitHub Copilot / VS Code:**

Install the MCP extension and configure in VS Code settings:

```json
{
  "mcp.servers": {
    "healthcare-optimizer": {
      "command": "python",
      "args": ["./agent_tools/healthcare/healthcare_optimizer.py"],
      "cwd": "/path/to/or-mcp-tools"
    }
  }
}
```

## **Industry-Specific Servers**

### **Manufacturing Optimizer**
**File**: `manufacturing/manufacturing_optimizer.py`

**Tools Available**:
- `optimize_supply_chain` - Distribution network optimization
- `solve_vehicle_routing` - Multi-vehicle routing with constraints
- `solve_tsp` - Traveling salesman problem
- `optimize_job_scheduling` - Job shop scheduling

**Use Cases**: Production planning, resource allocation, scheduling

### **Logistics Optimizer**
**File**: `logistics/logistics_optimizer.py`

**Tools Available**:
- `optimize_distribution_network` - Supply chain with fixed costs
- `optimize_delivery_routes` - Vehicle routing with time windows
- `optimize_warehouse_locations` - Facility location optimization

**Use Cases**: Supply chain management, last-mile delivery, warehouse planning

### **Aerospace Optimizer** *(In Development)*
**File**: `aerospace/aerospace_optimizer.py`

**Tools Available**:
- `optimize_flight_path` - 3D flight path with weather/fuel constraints
- `optimize_satellite_scheduling` - Communication window optimization
- `optimize_maintenance_scheduling` - Aircraft maintenance planning

**Status**: Under development - some functions may need refinement

### **Finance Optimizer** *(In Development)*
**File**: `finance/finance_optimizer.py`

**Tools Available**:
- `optimize_portfolio` - Mean-variance portfolio optimization
- `optimize_capital_allocation` - Project selection and timing
- `optimize_cash_flow` - Liquidity and investment management

**Status**: Under development - some functions may need refinement

### **Healthcare Optimizer** *(In Development)*
**File**: `healthcare/healthcare_optimizer.py`

**Tools Available**:
- `optimize_nurse_scheduling` - Multi-shift nurse scheduling
- `optimize_or_scheduling` - Operating room scheduling
- `optimize_resource_allocation` - Hospital resource distribution

**Status**: Under development - some functions may need refinement

## **Real-World Usage Examples**

### **Logistics: Optimize Delivery Routes**

**Natural Language Request:**
```
"I need to optimize delivery routes for 5 vehicles with capacity 50 each,
visiting customers at coordinates [[10,10], [20,5], [15,15]]
with demands [15, 20, 10] from depot at [0,0]"
```

**AI Agent Response:**
```json
{
  "tool_call": "optimize_delivery_routes",
  "parameters": {
    "locations": [[0,0], [10,10], [20,5], [15,15]],
    "vehicle_capacities": [50, 50, 50, 50, 50],
    "demands": [0, 15, 20, 10],
    "depot_index": 0
  },
  "result": {
    "status": "optimal",
    "total_distance": 45.2,
    "routes": [
      {"vehicle": 0, "route": [0, 1, 3, 0], "distance": 25.1},
      {"vehicle": 1, "route": [0, 2, 0], "distance": 20.1}
    ],
    "solve_time": 0.15
  }
}
```

### **Manufacturing: Supply Chain Optimization**

**Natural Language Request:**
```
"Optimize supply chain with 2 suppliers (capacity 100, 150)
and 2 customers (demand 80, 120) with transport costs"
```

**AI Agent Response:**
```json
{
  "tool_call": "optimize_supply_chain",
  "parameters": {
    "suppliers": [
      {"id": "S1", "capacity": 100, "cost_per_unit": 2.0},
      {"id": "S2", "capacity": 150, "cost_per_unit": 1.5}
    ],
    "customers": [
      {"id": "C1", "demand": 80},
      {"id": "C2", "demand": 120}
    ],
    "transport_costs": {"0_0": 5.0, "0_1": 8.0, "1_0": 6.0, "1_1": 4.0}
  },
  "result": {
    "status": "optimal",
    "total_cost": 1140.0,
    "distribution": {
      "S1_to_C1": 80,
      "S2_to_C2": 120
    },
    "solve_time": 0.08
  }
}
```

### **Finance: Portfolio Optimization**

**Natural Language Request:**
```
"Create an optimal portfolio with $100,000 budget, expected returns [0.12, 0.10, 0.08]
for assets [TECH, BONDS, REAL_ESTATE] with risk tolerance 0.15"
```

**AI Agent Response:**
```json
{
  "tool_call": "optimize_portfolio",
  "parameters": {
    "assets": ["TECH", "BONDS", "REAL_ESTATE"],
    "expected_returns": [0.12, 0.10, 0.08],
    "risk_matrix": [[0.04, 0.01, 0.02], [0.01, 0.02, 0.005], [0.02, 0.005, 0.03]],
    "budget": 100000,
    "risk_tolerance": 0.15
  },
  "result": {
    "status": "optimal",
    "allocation": {
      "TECH": 45000,
      "BONDS": 35000,
      "REAL_ESTATE": 20000
    },
    "expected_return": 0.105,
    "portfolio_risk": 0.142,
    "solve_time": 0.12
  }
}
```

## **Advanced Configuration**

### **Multiple Servers Setup**

You can run multiple industry servers simultaneously:

```json
{
  "mcpServers": {
    "manufacturing": {
      "command": "python",
      "args": ["./manufacturing/manufacturing_optimizer.py"]
    },
    "logistics": {
      "command": "python",
      "args": ["./logistics/logistics_optimizer.py"]
    }
  }
}
```

### **Custom Industry Server**

Create your own industry-specific server:

```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Custom Industry Server")

@mcp.tool()
def optimize_custom_problem(param1: list, param2: dict) -> dict:
    """Your custom optimization problem"""
    # Your OR-Tools optimization logic
    return {"solution": {...}, "status": "optimal"}

if __name__ == "__main__":
    mcp.run(transport="stdio")
```

## **Documentation & Resources**

Each server includes built-in documentation accessible via MCP resources:

- `optimization-report://supply_chain` - Supply chain optimization guide
- `logistics-guide://distribution` - Distribution network guide

## **Testing Your Setup**

### **Web Interface Health Checks**

The web interface automatically performs health checks on all MCP servers:

```bash
# Start the web interface
npm run dev

# Visit http://localhost:3000
# Green "Ready" status = Server is working
# Red "Error" status = Server has issues
```

### **Manual Testing**

```bash
# Test individual servers directly
cd agent_tools/logistics
python logistics_optimizer.py

# Test with sample data
python -c "
import sys
sys.path.append('.')
from logistics_optimizer import optimize_distribution_network
print('Testing logistics optimizer...')
result = optimize_distribution_network(
    suppliers=[{'id': 'S1', 'capacity': 100, 'cost_per_unit': 2.0}],
    customers=[{'id': 'C1', 'demand': 80}],
    transport_costs={'0_0': 5.0}
)
print('Result:', result)
"
```

## **Setup Requirements**

### **System Requirements**

- **Python 3.8+** (for MCP servers)
- **Node.js 18+** (for web interface)
- **Git** (for cloning and contributing)

### **Python Dependencies**

```bash
# Core MCP and optimization libraries
pip install mcp fastmcp ortools

# Additional dependencies for specific industries
pip install numpy scipy pandas  # General scientific computing
pip install dimod dwave-system  # Quantum optimization (cryptography)
pip install pennylane          # Quantum computing (heuristic cryptography)
```

### **Node.js Dependencies**

```bash
# Install all web interface dependencies
npm install

# Key dependencies included:
# - next: React framework
# - openai: For GPT-OSS chat integration
# - lucide-react: Icons
# - tailwindcss: Styling
```

### **Environment Setup**

```bash
# 1. Clone repository
git clone https://github.com/your-username/or-mcp-tools.git
cd or-mcp-tools

# 2. Setup Python environment
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 3. Install Python dependencies
pip install mcp fastmcp ortools numpy scipy pandas

# 4. Install Node.js dependencies
npm install

# 5. Create environment file for chat (optional)
echo "HF_TOKEN=your_hugging_face_token" > .env.local

# 6. Start the application
npm run dev
```

### **Troubleshooting**

**Common Issues:**

1. **"ModuleNotFoundError: No module named 'mcp'"**
   ```bash
   pip install mcp fastmcp
   ```

2. **"Command 'python' not found"**
   - Use `python3` instead of `python` on Linux/Mac
   - Update your PATH to include Python installation

3. **"Port 3000 already in use"**
   ```bash
   # Use different port
   npm run dev -- -p 3001
   ```

4. **MCP Server shows "Error" status**
   - Check Python virtual environment is activated
   - Verify all dependencies are installed
   - Check server file permissions and paths

## **Contributing**

We welcome contributions! Here's how to add new MCP servers or improve existing ones:

### **Adding a New MCP Server**

1. **Fork and Clone**
   ```bash
   git fork https://github.com/your-username/or-mcp-tools.git
   git clone https://github.com/your-username/or-mcp-tools.git
   cd or-mcp-tools
   ```

2. **Create Industry Folder**
   ```bash
   # Create new industry folder in agent_tools/
   mkdir agent_tools/your_industry
   cd agent_tools/your_industry
   ```

3. **Create MCP Server**
   ```python
   # your_industry_optimizer.py
   #!/usr/bin/env python3
   """
   Your Industry Optimization MCP Server using FastMCP
   """

   from mcp.server.fastmcp import FastMCP
   import json
   import time
   from ortools.linear_solver import pywraplp

   # Initialize FastMCP server
   mcp = FastMCP("Your Industry Optimization Server")

   @mcp.tool()
   def your_optimization_function(
       param1: list,
       param2: dict,
       param3: float = 1.0
   ) -> dict:
       """
       Description of your optimization function.

       Args:
           param1: Description of parameter 1
           param2: Description of parameter 2
           param3: Description of parameter 3 with default value

       Returns:
           Optimization result with solution and metrics
       """
       start_time = time.time()

       try:
           # Your OR-Tools optimization logic here
           solver = pywraplp.Solver.CreateSolver('SCIP')
           # ... optimization implementation ...

           return {
               "status": "optimal",
               "solution": {"your": "solution"},
               "objective_value": 123.45,
               "solve_time": time.time() - start_time
           }
       except Exception as e:
           return {
               "status": "error",
               "error": str(e),
               "solve_time": time.time() - start_time
           }

   if __name__ == "__main__":
       mcp.run(transport="stdio")
   ```

4. **Test Your Server**
   ```bash
   # Test the server
   python your_industry_optimizer.py

   # Test with the web interface
   cd ../..
   npm run dev
   # Visit http://localhost:3000 to see your new server
   ```

5. **Create Pull Request**
   ```bash
   git add agent_tools/your_industry/
   git commit -m "Add your_industry MCP server with optimization tools"
   git push origin main
   # Create PR on GitHub
   ```

### **Improving Existing Servers**

1. **Choose a server** from `agent_tools/` directory
2. **Add new tools** using the `@mcp.tool()` decorator
3. **Follow the existing patterns** for error handling and return formats
4. **Test thoroughly** with various input scenarios
5. **Update documentation** in tool docstrings
6. **Submit PR** with clear description of improvements

### **Code Standards**

- **Use FastMCP**: All servers should use the FastMCP framework
- **Error Handling**: Always include try/catch blocks and return error status
- **Documentation**: Comprehensive docstrings for all tools
- **Type Hints**: Use Python type hints for all parameters
- **Testing**: Include test cases for your optimization functions
- **Performance**: Include solve_time in all responses

## **Useful Links**

- **[Model Context Protocol (MCP)](https://modelcontextprotocol.io/)** - Learn about the MCP standard
- **[FastMCP Documentation](https://github.com/jlowin/fastmcp)** - Framework used for MCP servers
- **[OR-Tools Documentation](https://developers.google.com/optimization)** - Google's optimization library
- **[Hugging Face Inference](https://huggingface.co/docs/api-inference/index)** - For GPT-OSS chat integration

## **Support & Community**

- **Issues**: Report bugs or request features on [GitHub Issues](https://github.com/your-username/or-mcp-tools/issues)
- **Discussions**: Join conversations on [GitHub Discussions](https://github.com/your-username/or-mcp-tools/discussions)
- **Contributing**: See the Contributing section above for guidelines

## **License**

MIT License - see LICENSE file for details.

---

**Ready to optimize?**

1. **Browse tools** at `http://localhost:3000`
2. **Copy JSON configs** for your AI agent
3. **Start optimizing** complex problems with AI assistance!

*Transform your AI workflows with powerful operations research capabilities.*
