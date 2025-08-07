# Cryptography Optimization Tools

Advanced cryptographic analysis and optimization tools using quantum annealing, classical algorithms, and QUBO formulations. Specifically designed for Bitcoin address analysis and Project Eleven challenges.

## 🎯 Overview

This MCP server provides specialized tools for:
- **Bitcoin Address Analysis**: Decode and analyze Bitcoin addresses from Project Eleven
- **QUBO Formulation**: Transform factorization problems into quantum-ready formats
- **Quantum Annealing**: Solve cryptographic challenges using D-Wave's dimod library
- **Classical Methods**: Traditional factorization algorithms with performance optimization
- **Security Assessment**: Comprehensive vulnerability analysis and attack strategy recommendations

## 🔧 Installation

### Prerequisites
```bash
pip install dimod>=0.12.0 base58>=2.1.0 numpy>=1.21.0 mcp>=1.0.0
```

### Quick Setup
```bash
cd agent_tools/cryptography
python test_bitcoin_analysis.py  # Test the installation
python crypto_optimizer.py       # Run the MCP server
```

## 🚀 Key Features

### 1. Bitcoin Address Decoding
```python
# Decode Project Eleven address
result = decode_bitcoin_address("34xp4vRoCGJym3xR7yCVPFHoCNxv4Twseo")
# Returns: hash160, checksum validation, bit length, security metrics
```

### 2. QUBO Factorization
```python
# Create quantum-ready factorization problem
qubo = create_factorization_qubo(
    target_number=12345,
    bit_size=16,
    penalty_strength=1.0
)
# Returns: Binary Quadratic Model for quantum annealing
```

### 3. Quantum Annealing Solver
```python
# Solve using quantum annealing simulation
solution = solve_with_quantum_annealing(
    qubo_matrix=qubo["qubo_matrix"],
    num_reads=1000,
    solver_type="exact"  # or "simulated", "tabu"
)
# Returns: Optimal solutions with factor analysis
```

### 4. Classical Factorization
```python
# Apply classical methods
classical_result = classical_factorization_analysis(
    target_number=12345,
    methods=["trial", "pollard_rho", "fermat"],
    time_limit=10.0
)
# Returns: Factors found, performance metrics, recommendations
```

### 5. Comprehensive Analysis
```python
# Complete Bitcoin challenge analysis
analysis = analyze_bitcoin_challenge(
    address="34xp4vRoCGJym3xR7yCVPFHoCNxv4Twseo",
    analysis_depth="comprehensive",
    include_quantum=True
)
# Returns: Full security assessment and attack strategy
```

## 📊 Project Eleven Context

[Project Eleven](https://www.projecteleven.com/btc-at-risk) showcases Bitcoin addresses with known public keys, creating cryptographic puzzles for researchers. The address `34xp4vRoCGJym3xR7yCVPFHoCNxv4Twseo` represents:

- **Real Bitcoin funds** at risk
- **ECDLP challenge** (Elliptic Curve Discrete Logarithm Problem)
- **Research opportunity** for quantum and classical optimization
- **Educational platform** for cryptographic security

## 🔬 Technical Approach

### QUBO Formulation
For factorizing N = p × q, we minimize:
```
Objective: |p × q - N|²
Variables: Binary representations of p and q  
Constraints: p > 1, q > 1 (via penalty terms)
```

### Quantum Annealing
- Compatible with D-Wave quantum annealers
- Supports hybrid classical-quantum solvers
- Automatic problem size optimization
- Energy landscape analysis

### Classical Methods
1. **Trial Division**: Efficient for small factors
2. **Pollard's Rho**: General-purpose factorization
3. **Fermat's Method**: Effective when factors are close
4. **Performance Analysis**: Time complexity and success probability

## 📈 Performance Guidelines

| Number Size | Recommended Method | Expected Time | Success Rate |
|-------------|-------------------|---------------|--------------|
| < 2³² bits | Trial Division | Seconds | Very High |
| 2³²-2⁶⁴ bits | Pollard's Rho | Minutes-Hours | High |
| 2⁶⁴-2¹²⁸ bits | QUBO + Quantum | Hours-Days | Moderate |
| > 2¹²⁸ bits | Hybrid Approaches | Years | Low |

## 🛡️ Security Analysis

### Vulnerability Assessment
- **Classical Security**: Based on factorization difficulty
- **Quantum Vulnerability**: Shor's algorithm implications
- **Timeline Estimates**: When addresses become vulnerable
- **Defense Recommendations**: Migration strategies

### Attack Vectors
1. **Brute Force**: Direct key enumeration
2. **Mathematical**: Advanced factorization algorithms
3. **Quantum**: Shor's algorithm on quantum computers
4. **Side-Channel**: Implementation vulnerabilities

## 🔧 MCP Server Tools

| Tool | Description | Use Case |
|------|-------------|----------|
| `decode_bitcoin_address` | Extract hash160 and metadata | Address analysis |
| `create_factorization_qubo` | Generate quantum-ready QUBO | Quantum annealing |
| `solve_with_quantum_annealing` | Quantum/classical solver | Factor finding |
| `classical_factorization_analysis` | Traditional methods | Classical approach |
| `analyze_secp256k1_parameters` | Elliptic curve analysis | Security research |
| `analyze_bitcoin_challenge` | Comprehensive assessment | Complete analysis |

## 📚 Resources

### Built-in Guides
- `crypto-guide://bitcoin` - Bitcoin analysis guide
- `crypto-guide://qubo` - QUBO formulation details  
- `crypto-guide://classical` - Classical methods overview

### External References
- [D-Wave Dimod Documentation](https://docs.ocean.dwavesys.com/projects/dimod/)
- [Project Eleven](https://www.projecteleven.com/btc-at-risk)
- [Bitcoin Developer Reference](https://developer.bitcoin.org/)

## ⚠️ Important Notes

### Educational Purpose
This tool is designed for:
- **Research and education** in cryptography
- **Security analysis** and vulnerability assessment
- **Algorithm development** and testing
- **Academic study** of quantum computing applications

### Legal and Ethical Considerations
- Use only for legitimate research purposes
- Respect intellectual property and privacy
- Follow applicable laws and regulations
- Do not attempt unauthorized access to funds

### Limitations
- Quantum annealing is probabilistic
- Classical methods have exponential complexity
- Large problems require significant computational resources
- Success depends on problem structure and parameters

## 🚀 Getting Started

1. **Install Dependencies**: Run the setup script
2. **Test Installation**: Execute the test suite
3. **Analyze Address**: Start with the Project Eleven example
4. **Experiment**: Try different QUBO formulations
5. **Optimize**: Tune parameters for your specific use case

## 🤝 Contributing

Contributions welcome! Areas of interest:
- Advanced QUBO formulations
- Hybrid quantum-classical algorithms
- Performance optimizations
- New cryptographic challenges
- Security analysis improvements
