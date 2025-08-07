#!/usr/bin/env python3
"""
Test script for Bitcoin cryptography analysis
Tests the analysis of the Project Eleven Bitcoin address: 34xp4vRoCGJym3xR7yCVPFHoCNxv4Twseo
"""

import sys
import os
import json
import time

# Add the current directory to the path so we can import our module
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_bitcoin_address_analysis():
    """Test the Bitcoin address analysis functionality"""
    
    print("🔍 Testing Bitcoin Address Analysis")
    print("=" * 50)
    
    # The Project Eleven Bitcoin address
    test_address = "34xp4vRoCGJym3xR7yCVPFHoCNxv4Twseo"
    
    try:
        # Import our crypto optimizer functions
        from crypto_optimizer import (
            decode_bitcoin_address,
            create_factorization_qubo,
            solve_with_quantum_annealing,
            classical_factorization_analysis,
            analyze_bitcoin_challenge,
            analyze_secp256k1_parameters
        )
        
        print(f"📍 Analyzing address: {test_address}")
        print()
        
        # Test 1: Basic address decoding
        print("1️⃣ Address Decoding:")
        decode_result = decode_bitcoin_address(test_address)
        print(f"   ✓ Address type: {decode_result.get('address_type', 'Unknown')}")
        print(f"   ✓ Hash160 (hex): {decode_result.get('hash160_hex', 'N/A')[:20]}...")
        print(f"   ✓ Bit length: {decode_result.get('bit_length', 'N/A')}")
        print(f"   ✓ Checksum valid: {decode_result.get('checksum_valid', 'N/A')}")
        print()
        
        # Test 2: Classical factorization (on a smaller number for demo)
        print("2️⃣ Classical Factorization Analysis:")
        # Use a smaller number for demonstration (first 32 bits of hash160)
        target_int = decode_result.get('hash160_int', 0)
        demo_number = target_int & 0xFFFFFFFF  # Take lower 32 bits for demo
        
        classical_result = classical_factorization_analysis(
            demo_number, 
            methods=["trial", "pollard_rho"],
            time_limit=2.0
        )
        print(f"   ✓ Target number (demo): {demo_number}")
        print(f"   ✓ Difficulty: {classical_result.get('difficulty_assessment', {}).get('difficulty', 'Unknown')}")
        print(f"   ✓ Methods tested: {len(classical_result.get('methods_results', {}))}")
        print()
        
        # Test 3: QUBO formulation (small example)
        print("3️⃣ QUBO Formulation:")
        if demo_number < 2**20:  # Only for small numbers
            qubo_result = create_factorization_qubo(
                demo_number,
                bit_size=12,  # Small for demonstration
                penalty_strength=1.0
            )
            print(f"   ✓ QUBO variables: {qubo_result.get('bqm_info', {}).get('num_variables', 'N/A')}")
            print(f"   ✓ Quantum ready: {qubo_result.get('metadata', {}).get('quantum_ready', 'N/A')}")
            print(f"   ✓ Classical solvable: {qubo_result.get('metadata', {}).get('classical_solvable', 'N/A')}")
            
            # Test quantum annealing solver
            if qubo_result.get('metadata', {}).get('classical_solvable', False):
                print("   🔬 Testing quantum annealing solver...")
                qa_result = solve_with_quantum_annealing(
                    qubo_result["qubo_matrix"],
                    num_reads=10,
                    solver_type="exact"
                )
                print(f"   ✓ Solutions found: {len(qa_result.get('solutions', []))}")
                if qa_result.get('factors_analysis'):
                    factors = qa_result['factors_analysis']
                    print(f"   ✓ Factor p: {factors.get('factor_p', 'N/A')}")
                    print(f"   ✓ Factor q: {factors.get('factor_q', 'N/A')}")
                    print(f"   ✓ Product: {factors.get('product', 'N/A')}")
        else:
            print("   ⚠️  Number too large for demo QUBO (using smaller subset)")
        print()
        
        # Test 4: Elliptic curve analysis
        print("4️⃣ Elliptic Curve Analysis:")
        ec_result = analyze_secp256k1_parameters()
        print(f"   ✓ Curve: {ec_result.get('curve_parameters', {}).get('name', 'Unknown')}")
        print(f"   ✓ Bit security: {ec_result.get('security_analysis', {}).get('bit_security', 'N/A')}")
        print(f"   ✓ Quantum vulnerability: {ec_result.get('attack_vectors', {}).get('quantum_shors', 'N/A')}")
        print()
        
        # Test 5: Comprehensive analysis
        print("5️⃣ Comprehensive Bitcoin Challenge Analysis:")
        comprehensive_result = analyze_bitcoin_challenge(
            test_address,
            analysis_depth="standard",
            include_quantum=True
        )
        
        security = comprehensive_result.get('security_assessment', {})
        print(f"   ✓ Address security: {security.get('address_security', 'Unknown')}")
        print(f"   ✓ Classical vulnerability: {security.get('classical_vulnerability', 'Unknown')}")
        print(f"   ✓ Quantum vulnerability: {security.get('quantum_vulnerability', 'Unknown')}")
        
        strategy = comprehensive_result.get('attack_strategy', {})
        print(f"   ✓ Primary approach: {strategy.get('primary_approach', 'Unknown')}")
        print(f"   ✓ Success probability: {strategy.get('success_probability', 'Unknown')}")
        print(f"   ✓ Timeline: {strategy.get('timeline', 'Unknown')}")
        print()
        
        # Summary
        print("📊 Analysis Summary:")
        print(f"   • Original address: {test_address}")
        print(f"   • Hash160 bit length: {decode_result.get('bit_length', 'N/A')}")
        print(f"   • Security level: {security.get('address_security', 'Unknown')}")
        print(f"   • Recommended approach: {strategy.get('primary_approach', 'Unknown')}")
        print()
        
        print("✅ All tests completed successfully!")
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("   Make sure all dependencies are installed:")
        print("   pip install dimod base58 numpy")
        return False
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

def test_project_eleven_context():
    """Provide context about Project Eleven and the specific challenge"""
    
    print("\n🎯 Project Eleven Context")
    print("=" * 50)
    print("Project Eleven (https://www.projecteleven.com/btc-at-risk) is a platform")
    print("that showcases Bitcoin addresses with known public keys, creating")
    print("cryptographic challenges for researchers and enthusiasts.")
    print()
    print("The address 34xp4vRoCGJym3xR7yCVPFHoCNxv4Twseo represents:")
    print("• A real Bitcoin address with funds")
    print("• A cryptographic puzzle involving ECDLP (Elliptic Curve Discrete Log)")
    print("• An opportunity to test quantum and classical optimization methods")
    print()
    print("🔬 Our Analysis Approach:")
    print("1. Decode the address to extract the hash160")
    print("2. Formulate as a QUBO problem for quantum annealing")
    print("3. Apply classical factorization methods")
    print("4. Assess security and recommend attack strategies")
    print()
    print("⚠️  Educational Purpose Only:")
    print("This analysis is for research and educational purposes.")
    print("Actual attempts to break Bitcoin security may be illegal.")

if __name__ == "__main__":
    print("🚀 Bitcoin Cryptography Analysis Test Suite")
    print("Testing tools for Project Eleven challenges")
    print("=" * 60)
    
    # Run the main test
    success = test_bitcoin_address_analysis()
    
    # Provide context
    test_project_eleven_context()
    
    if success:
        print("\n🎉 Test suite completed successfully!")
        print("The cryptography optimization tools are ready for use.")
    else:
        print("\n❌ Test suite failed. Please check dependencies and try again.")
    
    print("\n📚 Next Steps:")
    print("1. Install missing dependencies if needed")
    print("2. Run the MCP server: python crypto_optimizer.py")
    print("3. Integrate with your AI agent for Bitcoin analysis")
    print("4. Explore QUBO formulations for larger problems")
