# Heuristic Cryptography Optimization Tools

Advanced quantum and classical algorithms for solving Project Eleven challenges, implementing Shor's algorithm simulation, and Variational Quantum Eigensolver (VQE) approaches for elliptic curve discrete logarithm problems (ECDLP).

## 🎯 Overview

This MCP server provides specialized tools for:
- **Project Eleven Challenges**: Solve ECDLP with known solutions for validation
- **Shor's Algorithm Simulation**: Classical simulation of quantum factorization
- **VQE Integration**: Quantum bit-flip compressed optimization
- **Quantum Hardware Analysis**: Requirements and feasibility assessment
- **Comprehensive Benchmarking**: Multi-method performance comparison

## 🔧 Installation

### Prerequisites
```bash
pip install numpy pennylane mcp>=1.0.0
```

### Quick Setup
```bash
cd agent_tools/heuristic_cryptography
python test_heuristic_crypto.py    # Test the installation
python heuristic_crypto_optimizer.py  # Run the MCP server
```

## 🚀 Key Features

### 1. Project Eleven Challenge Solving
```python
# Solve 4-bit challenge with brute force
result = solve_project_eleven_challenge(0, "brute_force")

# Try baby-step giant-step on 6-bit challenge
result = solve_project_eleven_challenge(1, "baby_giant")

# Use Pollard's rho for larger challenges
result = solve_project_eleven_challenge(2, "pollard_rho")
```

### 2. Shor's Algorithm Simulation
```python
# Simulate Shor's algorithm for factorization
result = simulate_shors_algorithm(15, max_attempts=5)
# Returns: {"factors": [3, 5], "method": "shors_algorithm", "success": True}
```

### 3. VQE Quantum Optimization
```python
# Solve ECDLP using VQE with quantum bit-flip exploration
result = solve_ecdlp_with_vqe(
    challenge_index=1,
    max_qubits=12,
    max_k_flips=4
)
```

### 4. Quantum Hardware Requirements
```python
# Analyze quantum hardware needs
requirements = simulate_quantum_hardware_requirements(challenge_index=2)
# Returns feasibility analysis for current quantum systems
```

### 5. Comprehensive Analysis
```python
# Benchmark all methods on multiple challenges
analysis = analyze_all_project_eleven_challenges(
    methods=["brute_force", "baby_giant", "pollard_rho", "shors", "vqe"]
)
```

## 📊 Project Eleven Challenges

Our test dataset includes challenges from 4 to 21 bits:

| Challenge | Bit Length | Prime | Curve Order | Private Key | Method Recommendation |
|-----------|------------|-------|-------------|-------------|----------------------|
| 0 | 4 | 13 | 7 | 6 | Brute Force |
| 1 | 6 | 43 | 31 | 18 | Baby-Giant |
| 2 | 7 | 67 | 79 | 56 | Pollard's Rho |
| 3 | 8 | 163 | 139 | 103 | Classical Methods |
| 4 | 9 | 349 | 313 | 135 | VQE/Quantum |
| 5 | 10 | 547 | 547 | 165 | Hybrid Approaches |

## 🔬 Algorithm Implementations

### Classical Methods
1. **Brute Force**: O(n) exhaustive search
2. **Baby-Step Giant-Step**: O(√n) time, O(√n) space
3. **Pollard's Rho**: O(√n) expected time, O(1) space

### Quantum Methods
1. **Shor's Algorithm**: Polynomial time on quantum computers
2. **VQE**: Hybrid classical-quantum optimization
3. **Quantum Annealing**: QUBO formulation for D-Wave systems

### Performance Comparison
| Method | Time Complexity | Space | Quantum Qubits | Success Rate |
|--------|----------------|-------|----------------|--------------|
| Brute Force | O(n) | O(1) | 0 | 100% |
| Baby-Giant | O(√n) | O(√n) | 0 | 100% |
| Pollard's Rho | O(√n) | O(1) | 0 | ~63% |
| Shor's | O(log³n) | O(log n) | 2n | ~100% |
| VQE | Variable | O(1) | n | ~70% |

## 🖥️ Quantum Hardware Requirements

### Current Systems Analysis
- **IBM Quantum**: 1000+ qubits, suitable for VQE approaches
- **Google Sycamore**: 70 qubits, research-focused
- **IonQ**: 32 qubits, high fidelity, trapped ions
- **D-Wave**: 5000+ qubits, quantum annealing

### Feasibility Guidelines
- **≤ 8 bits**: Feasible on current NISQ devices
- **8-16 bits**: Requires error mitigation strategies
- **> 16 bits**: Needs fault-tolerant quantum computers

## 🔧 MCP Server Tools

| Tool | Description | Use Case |
|------|-------------|----------|
| `elliptic_curve_point_addition` | EC point arithmetic | Curve operations |
| `elliptic_curve_scalar_multiplication` | k*P computation | Public key generation |
| `solve_project_eleven_challenge` | Single challenge solver | Method testing |
| `simulate_shors_algorithm` | Quantum factorization | Algorithm research |
| `solve_ecdlp_with_vqe` | VQE optimization | Quantum implementation |
| `simulate_quantum_hardware_requirements` | Hardware analysis | Feasibility study |
| `analyze_all_project_eleven_challenges` | Comprehensive benchmark | Performance comparison |

## 📚 Resources

### Built-in Guides
- `heuristic-crypto-guide://project_eleven` - Challenge structure and methods
- `heuristic-crypto-guide://shors` - Shor's algorithm implementation
- `heuristic-crypto-guide://vqe` - VQE approach and quantum circuits
- `heuristic-crypto-guide://quantum_hardware` - Hardware requirements

### External References
- [Project Eleven](https://www.projecteleven.com/btc-at-risk)
- [PennyLane Documentation](https://pennylane.ai/)
- [Quantum Computing for Computer Scientists](https://www.cambridge.org/core/books/quantum-computing/8AEA723BEE5CC9F5C03FDD4BA850C711)

## 🔬 VQE Integration

The server integrates with your `quantum_bitflip_compressed_vqe.py` module:

### Key Features
- **Quantum Bit-Flip Exploration**: Systematic k-bit neighborhood search
- **Sliding Window Approach**: Handle large problems with limited qubits
- **Cost-Aware Rotations**: Bias quantum circuits toward better solutions
- **Progressive Optimization**: 1-bit → 2-bit → k-bit flip exploration

### Circuit Design
1. **Initialization**: Set qubits to current solution state
2. **Superposition**: Create equal superposition over k-bit flips
3. **Cost Weighting**: Apply rotations based on QUBO structure
4. **Measurement**: Sample promising quantum states

## ⚠️ Important Notes

### Educational Purpose
- Research and education in quantum cryptography
- Algorithm development and benchmarking
- Security analysis of elliptic curve systems
- Quantum computing applications

### Limitations
- VQE is probabilistic and may not find global optimum
- Quantum simulation has classical overhead
- Large problems require significant computational resources
- Success depends on problem structure and parameters

### Real Quantum Hardware
For actual quantum hardware implementation:
1. **IBM Quantum**: Use Qiskit for gate-based circuits
2. **D-Wave**: Formulate as QUBO for quantum annealing
3. **IonQ**: Leverage high-fidelity trapped ion systems
4. **Error Mitigation**: Implement noise-aware strategies

## 🚀 Getting Started

1. **Install Dependencies**: Run setup with quantum libraries
2. **Test Installation**: Execute the comprehensive test suite
3. **Solve Small Challenges**: Start with 4-6 bit problems
4. **Compare Methods**: Benchmark classical vs quantum approaches
5. **Scale Up**: Try larger challenges with hybrid methods

## 🤝 Contributing

Areas for enhancement:
- Advanced QUBO formulations for ECDLP
- Real quantum hardware implementations
- Hybrid classical-quantum algorithms
- Error correction and mitigation strategies
- Performance optimizations for larger problems

## 📈 Performance Benchmarks

Expected performance on test challenges:
- **Challenge 0 (4-bit)**: < 1 second (all methods)
- **Challenge 1 (6-bit)**: < 10 seconds (classical methods)
- **Challenge 2 (7-bit)**: < 1 minute (optimized methods)
- **Challenge 3 (8-bit)**: < 10 minutes (baby-giant)
- **Challenge 4 (9-bit)**: Variable (quantum methods recommended)

The tools provide comprehensive benchmarking to help choose the best approach for each problem size and available hardware.
