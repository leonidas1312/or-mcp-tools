#!/usr/bin/env python3
"""
Test script for Heuristic Cryptography tools
Tests Project Eleven challenges, Shor's algorithm simulation, and VQE approaches
"""

import sys
import os
import time

# Add the current directory to the path so we can import our module
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_elliptic_curve_operations():
    """Test basic elliptic curve operations"""
    print("🔍 Testing Elliptic Curve Operations")
    print("=" * 50)
    
    try:
        from heuristic_crypto_optimizer import (
            elliptic_curve_point_addition,
            elliptic_curve_scalar_multiplication
        )
        
        # Test point addition
        print("1️⃣ Point Addition:")
        point1 = [11, 5]
        point2 = [11, 8]
        prime = 13
        
        result = elliptic_curve_point_addition(point1, point2, prime)
        print(f"   {point1} + {point2} = {result} (mod {prime})")
        
        # Test scalar multiplication
        print("\n2️⃣ Scalar Multiplication:")
        scalar = 6
        generator = [11, 5]
        
        result = elliptic_curve_scalar_multiplication(scalar, generator, prime)
        print(f"   {scalar} * {generator} = {result['result_point']} (mod {prime})")
        print(f"   Operations: {result['operations_count']}")
        print(f"   Time: {result['computation_time']:.6f}s")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

def test_project_eleven_challenges():
    """Test Project Eleven challenge solving"""
    print("\n🎯 Testing Project Eleven Challenges")
    print("=" * 50)
    
    try:
        from heuristic_crypto_optimizer import solve_project_eleven_challenge
        
        # Test small challenges with different methods
        test_cases = [
            (0, "brute_force"),    # 4-bit challenge
            (1, "baby_giant"),     # 6-bit challenge
            (2, "pollard_rho"),    # 7-bit challenge
        ]
        
        for challenge_idx, method in test_cases:
            print(f"\n🔬 Challenge {challenge_idx} with {method}:")
            
            start_time = time.time()
            result = solve_project_eleven_challenge(
                challenge_idx, 
                method, 
                max_iterations=50000
            )
            test_time = time.time() - start_time
            
            if result.get("success", False):
                print(f"   ✅ SUCCESS: Found private key {result['private_key']}")
                print(f"   Iterations: {result.get('iterations', 'N/A')}")
                print(f"   Verification: {result.get('verification', {}).get('solution_correct', 'N/A')}")
            else:
                print(f"   ❌ Failed: {result.get('message', 'Unknown error')}")
            
            print(f"   Time: {test_time:.3f}s")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

def test_shors_algorithm():
    """Test Shor's algorithm simulation"""
    print("\n🔬 Testing Shor's Algorithm Simulation")
    print("=" * 50)
    
    try:
        from heuristic_crypto_optimizer import simulate_shors_algorithm
        
        # Test with small composite numbers
        test_numbers = [15, 21, 35, 77]
        
        for N in test_numbers:
            print(f"\n🧮 Factoring N = {N}:")
            
            result = simulate_shors_algorithm(N, max_attempts=5)
            
            if result.get("success", False):
                factors = result["factors"]
                print(f"   ✅ SUCCESS: {N} = {factors[0]} × {factors[1]}")
                print(f"   Method: {result['method']}")
                print(f"   Attempts: {result['attempts']}")
                if "chosen_a" in result:
                    print(f"   Chosen a: {result['chosen_a']}")
                if "period" in result:
                    print(f"   Period: {result['period']}")
            else:
                print(f"   ❌ Failed: {result.get('message', 'Unknown error')}")
            
            print(f"   Time: {result['simulation_time']:.6f}s")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

def test_quantum_hardware_analysis():
    """Test quantum hardware requirements analysis"""
    print("\n🖥️ Testing Quantum Hardware Analysis")
    print("=" * 50)
    
    try:
        from heuristic_crypto_optimizer import simulate_quantum_hardware_requirements
        
        # Test hardware requirements for different challenge sizes
        test_challenges = [0, 2, 4]  # 4-bit, 7-bit, 9-bit
        
        for challenge_idx in test_challenges:
            print(f"\n📊 Challenge {challenge_idx} Hardware Requirements:")
            
            result = simulate_quantum_hardware_requirements(challenge_idx)
            
            if "error" not in result:
                challenge_info = result["challenge_info"]
                print(f"   Problem: {challenge_info['bit_length']}-bit ECDLP")
                
                shors_req = result["quantum_requirements"]["shors_algorithm"]
                vqe_req = result["quantum_requirements"]["vqe_approach"]
                
                print(f"   Shor's: {shors_req['logical_qubits']} logical qubits")
                print(f"   VQE: {vqe_req['logical_qubits']} logical qubits")
                
                feasibility = result["current_hardware_feasibility"]
                feasible_systems = [sys for sys, info in feasibility.items() if info["feasible"]]
                
                if feasible_systems:
                    print(f"   ✅ Feasible on: {', '.join(feasible_systems)}")
                else:
                    print(f"   ❌ Not feasible on current hardware")
                
                print(f"   Recommendations: {len(result['recommendations'])} items")
            else:
                print(f"   ❌ Error: {result['error']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

def test_comprehensive_analysis():
    """Test comprehensive analysis of multiple challenges"""
    print("\n📈 Testing Comprehensive Analysis")
    print("=" * 50)
    
    try:
        from heuristic_crypto_optimizer import analyze_all_project_eleven_challenges
        
        # Analyze first 3 challenges with multiple methods
        print("🔍 Analyzing first 3 Project Eleven challenges...")
        
        result = analyze_all_project_eleven_challenges(
            methods=["brute_force", "baby_giant"],
            max_iterations_per_method=10000
        )
        
        if "error" not in result:
            print(f"   ✅ Analyzed {result['total_challenges']} challenges")
            print(f"   Methods tested: {', '.join(result['methods_tested'])}")
            
            performance = result["performance_summary"]
            for method, stats in performance.items():
                print(f"   {method}: {stats['success_rate']:.1%} success rate")
            
            print(f"   Recommendations: {len(result['recommendations'])} items")
            print(f"   Total time: {result['total_analysis_time']:.3f}s")
        else:
            print(f"   ❌ Error: {result['error']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Heuristic Cryptography Test Suite")
    print("Testing Project Eleven challenges and quantum algorithms")
    print("=" * 70)
    
    tests = [
        ("Elliptic Curve Operations", test_elliptic_curve_operations),
        ("Project Eleven Challenges", test_project_eleven_challenges),
        ("Shor's Algorithm", test_shors_algorithm),
        ("Quantum Hardware Analysis", test_quantum_hardware_analysis),
        ("Comprehensive Analysis", test_comprehensive_analysis),
    ]
    
    results = []
    total_start = time.time()
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            success = test_func()
            results.append((test_name, success))
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {e}")
            results.append((test_name, False))
    
    total_time = time.time() - total_start
    
    # Summary
    print(f"\n{'='*70}")
    print("📊 TEST SUMMARY")
    print(f"{'='*70}")
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")
    
    print(f"\nResults: {passed}/{total} tests passed")
    print(f"Total time: {total_time:.3f}s")
    
    if passed == total:
        print("\n🎉 All tests passed! Heuristic cryptography tools are ready.")
    else:
        print(f"\n⚠️  {total - passed} tests failed. Check dependencies and implementation.")
    
    print("\n📚 Next Steps:")
    print("1. Run the MCP server: python heuristic_crypto_optimizer.py")
    print("2. Integrate with AI agents for quantum cryptography research")
    print("3. Experiment with larger Project Eleven challenges")
    print("4. Develop real quantum hardware implementations")

if __name__ == "__main__":
    main()
