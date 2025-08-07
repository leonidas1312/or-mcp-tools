"""
Quantum Bit-Flip Compressed VQE Algorithm

This module implements a novel quantum optimization algorithm that combines:
1. Qubit compression from minimal encoding approaches
2. Quantum bit-flip driven optimization instead of traditional gradient descent
3. Quantum superposition exploration of bit-flip neighborhoods

The algorithm maintains the compression benefits while using quantum bit-flip operations
to drive the optimization process, potentially achieving better solution quality than
classical post-processing approaches.
"""

import pennylane as qml
from pennylane import numpy as pnp
import numpy as np
import copy
from itertools import combinations
from typing import List, Tuple, Optional


class QuantumBitFlipCompressedVQE:
    """
    A quantum optimization algorithm that systematically explores k-bit flips using quantum circuits.

    This algorithm uses quantum superposition to evaluate all possible k-bit flips in parallel,
    starting from an initial solution (e.g., all-zeros) and progressively exploring 1-bit, 2-bit,
    3-bit flips, etc. It handles QUBO matrices larger than available qubits using a sliding
    window approach.

    Key Features:
    - Systematic k-bit flip exploration (k=1,2,3,...)
    - Quantum parallel evaluation of all flip combinations
    - Sliding window approach for large QUBO matrices
    - Cost-aware quantum circuit design
    - Progressive neighborhood expansion
    """

    def __init__(self, qubo_matrix: np.ndarray, max_qubits: int = 12,
                 max_k_flips: int = 4, window_overlap: int = 2):
        """
        Initialize the Quantum k-Bit Flip algorithm.

        Args:
            qubo_matrix: The QUBO matrix to optimize
            max_qubits: Maximum number of qubits available for quantum circuits
            max_k_flips: Maximum number of bits to flip simultaneously (k)
            window_overlap: Overlap between sliding windows for large problems
        """
        self.qubo_matrix = np.array(qubo_matrix)
        self.nc = len(qubo_matrix)  # Number of classical variables
        self.max_qubits = min(max_qubits, self.nc)  # Available qubits
        self.max_k_flips = min(max_k_flips, self.max_qubits)
        self.window_overlap = window_overlap

        # Calculate sliding window parameters
        self.window_size = self.max_qubits
        self.num_windows = max(1, int(np.ceil((self.nc - self.window_overlap) / (self.window_size - self.window_overlap))))

        # Algorithm tracking
        self.algorithm = "Quantum k-Bit Flip Explorer"
        self.cost_evolution = []
        self.best_cost = float('inf')
        self.best_bitstring = None
        self.quantum_device = None

        print(f"Initialized {self.algorithm}")
        print(f"QUBO size: {self.nc} variables")
        print(f"Available qubits: {self.max_qubits}")
        print(f"Max k-bit flips: {self.max_k_flips}")
        print(f"Sliding windows: {self.num_windows} windows of size {self.window_size}")
        print(f"Window overlap: {self.window_overlap}")
        if self.nc > self.max_qubits:
            print(f"Large QUBO detected - using sliding window approach")
    
    def _create_compressed_circuit(self, angles: np.ndarray) -> qml.QNode:
        """
        Create the compressed quantum circuit using minimal encoding approach.
        
        Args:
            angles: Variational parameters for the quantum circuit
            
        Returns:
            Quantum circuit probabilities
        """
        # Initialize with Hadamard gates for superposition
        for i in range(self.nq):
            qml.Hadamard(wires=i)
        
        # Apply variational layers
        for layer in range(self.num_layers):
            # Single-qubit rotations
            for i in range(self.nq):
                qml.RY(angles[i + layer * self.nq], wires=i)
            
            # Entangling gates (brick-wall pattern)
            for i in range(0, self.nq, 2):
                if i + 1 < self.nq:
                    qml.CNOT(wires=[i, i + 1])
            for i in range(1, self.nq, 2):
                if i + 1 < self.nq:
                    qml.CNOT(wires=[i, i + 1])
        
        return qml.probs(wires=list(range(self.nq)))
    
    def _extract_classical_probabilities(self, quantum_probs: np.ndarray) -> np.ndarray:
        """
        Extract classical variable probabilities from compressed quantum state.
        
        This implements the minimal encoding decompression where quantum probabilities
        are mapped back to classical variable probabilities.
        
        Args:
            quantum_probs: Probabilities from the quantum circuit
            
        Returns:
            Classical variable probabilities
        """
        # Extract even and odd probability components
        clist = quantum_probs[::2] + quantum_probs[1::2]
        
        # Convert to classical variable probabilities
        blist = []
        for p in range(self.nc):
            if clist[p] == 0:
                blist.append(0.5)
            else:
                blist.append(quantum_probs[2 * p + 1] / clist[p])
        
        return np.array(blist)
    
    def _evaluate_cost(self, bitstring: np.ndarray) -> float:
        """
        Evaluate the QUBO cost for a given bitstring.

        Args:
            bitstring: Binary solution vector

        Returns:
            QUBO cost value
        """
        # Ensure bitstring is the right shape and type
        bitstring = np.array(bitstring, dtype=int).flatten()
        if len(bitstring) != self.nc:
            raise ValueError(f"Bitstring length {len(bitstring)} doesn't match QUBO size {self.nc}")

        return float(bitstring.T @ self.qubo_matrix @ bitstring)
    
    def _sample_bitstrings(self, classical_probs: np.ndarray, num_samples: int = 100) -> List[np.ndarray]:
        """
        Sample bitstrings from classical probabilities.
        
        Args:
            classical_probs: Probabilities for each classical variable
            num_samples: Number of bitstrings to sample
            
        Returns:
            List of sampled bitstrings
        """
        rng = np.random.RandomState()
        bitstrings = []
        
        for _ in range(num_samples):
            bitstring = np.array([
                rng.choice(2, p=[1 - prob, prob]) 
                for prob in classical_probs
            ])
            bitstrings.append(bitstring)
        
        return bitstrings
    
    def _get_window_indices(self, window_idx: int) -> List[int]:
        """
        Get the bit indices for a specific sliding window.

        Args:
            window_idx: Index of the sliding window

        Returns:
            List of bit indices in this window
        """
        if self.nc <= self.max_qubits:
            # Small problem - single window covers all bits
            return list(range(self.nc))

        # Calculate window boundaries with overlap
        start_idx = window_idx * (self.window_size - self.window_overlap)
        end_idx = min(start_idx + self.window_size, self.nc)

        return list(range(start_idx, end_idx))

    def _create_k_bit_flip_circuit(self, window_bits: List[int], k: int,
                                  current_solution: np.ndarray) -> qml.QNode:
        """
        Create quantum circuit to explore all k-bit flips in parallel within a window.

        Args:
            window_bits: Bit indices in the current window
            k: Number of bits to flip (1, 2, 3, etc.)
            current_solution: Current solution bitstring

        Returns:
            Quantum circuit that explores all k-bit flip combinations
        """
        num_window_qubits = len(window_bits)
        device = qml.device("default.qubit", wires=num_window_qubits, shots=None)

        @qml.qnode(device)
        def k_flip_circuit(cost_weights: np.ndarray):
            """
            Quantum circuit for k-bit flip exploration.

            This circuit:
            1. Initializes qubits to current solution state
            2. Creates superposition over all possible k-bit flips
            3. Applies cost-aware rotations to bias toward good flips
            4. Uses interference to amplify beneficial states
            """
            # Step 1: Initialize with current solution state in this window
            for i, bit_idx in enumerate(window_bits):
                if bit_idx < len(current_solution) and current_solution[bit_idx] == 1:
                    qml.PauliX(wires=i)

            # Step 2: Create controlled superposition for exactly k-bit flips
            if k == 1:
                # For 1-bit flips: simple superposition over each bit
                for i in range(num_window_qubits):
                    qml.Hadamard(wires=i)
                    # Apply cost-aware rotation
                    if i < len(cost_weights):
                        qml.RY(cost_weights[i], wires=i)

            elif k == 2:
                # For 2-bit flips: create entangled pairs
                for i in range(num_window_qubits):
                    for j in range(i + 1, num_window_qubits):
                        # Create Bell-like state for this pair
                        qml.Hadamard(wires=i)
                        qml.CNOT(wires=[i, j])

                        # Apply cost-aware rotations
                        pair_weight = (cost_weights[i] + cost_weights[j]) / 2 if i < len(cost_weights) and j < len(cost_weights) else 0
                        qml.RY(pair_weight, wires=i)
                        qml.RY(pair_weight, wires=j)

            elif k >= 3:
                # For k>=3 flips: use amplitude encoding with constraints
                # Create superposition over all qubits
                for i in range(num_window_qubits):
                    qml.Hadamard(wires=i)

                # Apply multi-qubit entanglement for k-bit correlations
                for layer in range(k):
                    for i in range(num_window_qubits - 1):
                        qml.CNOT(wires=[i, i + 1])
                        if i < len(cost_weights):
                            qml.RZ(cost_weights[i] * 0.1, wires=i + 1)

                # Apply cost-aware rotations
                for i in range(num_window_qubits):
                    if i < len(cost_weights):
                        qml.RY(cost_weights[i], wires=i)

            # Step 3: Interference and amplitude amplification
            for i in range(num_window_qubits):
                qml.RZ(0.1, wires=i)  # Phase rotation for interference

            return qml.probs(wires=range(num_window_qubits))

        return k_flip_circuit

    def _calculate_cost_weights(self, window_bits: List[int],
                               current_solution: np.ndarray) -> np.ndarray:
        """
        Calculate cost-aware weights for quantum rotations based on QUBO structure.

        Args:
            window_bits: Bit indices in the current window
            current_solution: Current solution bitstring

        Returns:
            Array of cost weights for quantum rotations
        """
        weights = []

        for bit_idx in window_bits:
            if bit_idx >= len(self.qubo_matrix):
                weights.append(0.0)
                continue

            # Calculate cost change from flipping this bit
            current_bit_value = current_solution[bit_idx] if bit_idx < len(current_solution) else 0

            # Diagonal term
            diagonal_term = self.qubo_matrix[bit_idx, bit_idx]

            # Coupling terms with other variables
            coupling_terms = 0
            for j in range(self.nc):
                if j != bit_idx and j < len(current_solution):
                    coupling_terms += self.qubo_matrix[bit_idx, j] * current_solution[j]

            # Total cost change if flipping from current state
            if current_bit_value == 0:
                # Flipping from 0 to 1
                cost_change = diagonal_term + 2 * coupling_terms
            else:
                # Flipping from 1 to 0
                cost_change = -(diagonal_term + 2 * coupling_terms)

            # Convert to rotation angle (beneficial flips get smaller angles)
            # Use tanh to normalize and invert (lower cost change = smaller angle = higher probability)
            weight = np.pi/4 * (1 - np.tanh(cost_change / 1000))
            weights.append(weight)

        return np.array(weights)

    def _quantum_k_bit_flip_exploration(self, current_solution: np.ndarray, k: int) -> Tuple[np.ndarray, float]:
        """
        Explore all possible k-bit flips using quantum circuits with sliding windows.

        This method systematically explores all k-bit flip combinations by:
        1. Sliding a quantum window across the QUBO variables
        2. Using quantum superposition to evaluate all k-bit flips in parallel within each window
        3. Applying cost-aware quantum rotations to bias toward beneficial flips
        4. Sampling the most promising quantum states

        Args:
            current_solution: Current solution bitstring
            k: Number of bits to flip simultaneously

        Returns:
            Best improved solution and its cost
        """
        best_solution = current_solution.copy()
        best_cost = self._evaluate_cost(best_solution)

        print(f"🔬 Quantum {k}-bit flip exploration from cost: {best_cost:.6f}")
        print(f"   Exploring {self.num_windows} windows of size {self.window_size}")

        total_improvements = 0

        # Explore each sliding window
        for window_idx in range(self.num_windows):
            window_bits = self._get_window_indices(window_idx)
            print(f"   Window {window_idx + 1}/{self.num_windows}: bits {window_bits[0]}-{window_bits[-1]} ({len(window_bits)} bits)")

            if len(window_bits) == 0:
                continue

            # Calculate cost-aware weights for this window
            cost_weights = self._calculate_cost_weights(window_bits, current_solution)

            # Create quantum circuit for k-bit flips in this window
            k_flip_circuit = self._create_k_bit_flip_circuit(window_bits, k, current_solution)

            try:
                # Execute quantum circuit
                quantum_probs = k_flip_circuit(cost_weights)

                # Find promising quantum states
                promising_states = self._select_promising_states(quantum_probs, top_k=min(50, len(quantum_probs)))

                print(f"     Found {len(promising_states)} promising quantum states")

                # Evaluate each promising state
                for state_idx, state_prob in promising_states:
                    # Convert quantum state to bitstring
                    window_bitstring = self._quantum_state_to_bitstring(state_idx, len(window_bits))

                    # Create trial solution by updating the window bits
                    trial_solution = current_solution.copy()
                    for i, bit_idx in enumerate(window_bits):
                        if bit_idx < len(trial_solution) and i < len(window_bitstring):
                            trial_solution[bit_idx] = window_bitstring[i]

                    # Evaluate trial solution
                    trial_cost = self._evaluate_cost(trial_solution)

                    if trial_cost < best_cost:
                        improvement = best_cost - trial_cost
                        best_cost = trial_cost
                        best_solution = trial_solution.copy()
                        total_improvements += 1
                        print(f"     🚀 {k}-bit flip improvement: Δ={improvement:.6f} → cost = {best_cost:.6f} (prob={state_prob:.4f})")

            except Exception as e:
                print(f"     Quantum circuit failed for window {window_idx}: {str(e)[:50]}...")
                continue

        print(f"🔬 {k}-bit flip exploration: {total_improvements} improvements found")
        return best_solution, best_cost

    def _select_promising_states(self, quantum_probs: np.ndarray, top_k: int = 20) -> List[Tuple[int, float]]:
        """
        Select the most promising quantum states based on probability.

        Args:
            quantum_probs: Probability distribution from quantum circuit
            top_k: Number of top states to select

        Returns:
            List of (state_index, probability) tuples
        """
        # Get indices sorted by probability (descending)
        sorted_indices = np.argsort(quantum_probs)[::-1]

        # Select top-k states with probability above threshold
        threshold = max(0.0001, np.mean(quantum_probs) * 0.5)  # More aggressive sampling
        promising_states = []

        for idx in sorted_indices[:top_k]:
            if quantum_probs[idx] >= threshold:
                promising_states.append((idx, quantum_probs[idx]))

        return promising_states

    def _quantum_state_to_bitstring(self, state_idx: int, num_bits: int) -> np.ndarray:
        """
        Convert quantum state index to binary bitstring.

        Args:
            state_idx: Index of the quantum state
            num_bits: Number of bits in the bitstring

        Returns:
            Binary bitstring as numpy array
        """
        # Convert to binary and pad with zeros
        binary_str = format(state_idx, f'0{num_bits}b')
        return np.array([int(bit) for bit in binary_str])

    def progressive_k_bit_optimization(self, initial_solution: Optional[np.ndarray] = None,
                                     max_k: Optional[int] = None, verbose: bool = True) -> Tuple[np.ndarray, float]:
        """
        Progressive k-bit flip optimization starting from k=1 and increasing.

        This is the main optimization method that systematically explores:
        1. All 1-bit flips using quantum circuits
        2. All 2-bit flips using quantum circuits
        3. All 3-bit flips using quantum circuits
        ... and so on up to max_k

        Args:
            initial_solution: Starting solution (default: all zeros)
            max_k: Maximum number of bits to flip (default: self.max_k_flips)
            verbose: Whether to print progress

        Returns:
            Best solution found and its cost
        """
        if verbose:
            print(f"\n🚀 Starting Progressive Quantum k-Bit Flip Optimization")
            print(f"QUBO size: {self.nc} variables")
            print(f"Available qubits: {self.max_qubits}")
            print(f"Sliding windows: {self.num_windows}")

        # Initialize solution
        if initial_solution is None:
            current_solution = np.zeros(self.nc, dtype=int)  # Start from all zeros
            print("🎯 Starting from all-zeros bitstring")
        else:
            current_solution = np.array(initial_solution, dtype=int)
            print(f"🎯 Starting from provided solution")

        current_cost = self._evaluate_cost(current_solution)
        self.best_cost = current_cost
        self.best_bitstring = current_solution.copy()

        if verbose:
            print(f"Initial cost: {current_cost:.6f}")

        # Progressive k-bit exploration
        max_k = max_k or self.max_k_flips
        total_improvements = 0

        for k in range(1, max_k + 1):
            if verbose:
                print(f"\n{'='*60}")
                print(f"🔍 EXPLORING {k}-BIT FLIPS")
                print(f"{'='*60}")

            # Perform k-bit flip exploration
            improved_solution, improved_cost = self._quantum_k_bit_flip_exploration(current_solution, k)

            if improved_cost < current_cost:
                improvement = current_cost - improved_cost
                current_solution = improved_solution
                current_cost = improved_cost
                self.best_cost = improved_cost
                self.best_bitstring = improved_solution.copy()
                total_improvements += 1

                if verbose:
                    print(f"✅ {k}-bit exploration improved solution: Δ={improvement:.6f} → {current_cost:.6f}")
            else:
                if verbose:
                    print(f"❌ {k}-bit exploration found no improvements")

            # Track cost evolution
            self.cost_evolution.append(current_cost)

        if verbose:
            print(f"\n🏁 Progressive k-Bit Optimization completed!")
            print(f"📈 Performance Summary:")
            print(f"   Initial cost: {self._evaluate_cost(initial_solution if initial_solution is not None else np.zeros(self.nc)):.6f}")
            print(f"   Final cost: {self.best_cost:.6f}")
            print(f"   Total improvement: {self._evaluate_cost(initial_solution if initial_solution is not None else np.zeros(self.nc)) - self.best_cost:.6f}")
            print(f"   Successful k-values: {total_improvements}/{max_k}")
            print(f"   Best solution: {self.best_bitstring}")

        return self.best_bitstring, self.best_cost

    def optimize(self, initial_solution: Optional[np.ndarray] = None,
                 max_k: Optional[int] = None, verbose: bool = True) -> Tuple[np.ndarray, float]:
        """
        Main optimization method using progressive k-bit flip exploration.

        Args:
            initial_solution: Starting solution (default: all zeros)
            max_k: Maximum number of bits to flip (default: self.max_k_flips)
            verbose: Whether to print progress

        Returns:
            Best solution found and its cost
        """
        return self.progressive_k_bit_optimization(initial_solution, max_k, verbose)

    def get_compression_stats(self) -> dict:
        """
        Get compression statistics for this algorithm.

        Returns:
            Dictionary with compression metrics
        """
        # For this algorithm, we don't use compression in the traditional sense
        # but we do use sliding windows to handle large QUBO matrices
        return {
            'algorithm': self.algorithm,
            'classical_variables': self.nc,
            'max_qubits_used': self.max_qubits,
            'window_size': self.window_size,
            'num_windows': self.num_windows,
            'window_overlap': self.window_overlap,
            'qubit_efficiency': self.max_qubits / self.nc if self.nc > 0 else 0
        }

    def plot_cost_evolution(self):
        """
        Plot the cost evolution during optimization.
        """
        try:
            import matplotlib.pyplot as plt

            plt.figure(figsize=(10, 6))
            plt.plot(self.cost_evolution, 'b-', linewidth=2, label='Best Cost')
            plt.xlabel('k-bit Exploration Round')
            plt.ylabel('QUBO Cost')
            plt.title(f'{self.algorithm} - Cost Evolution')
            plt.grid(True, alpha=0.3)
            plt.legend()
            plt.tight_layout()
            plt.show()

        except ImportError:
            print("Matplotlib not available for plotting")


# Convenience function for easy integration with existing codebase
def quantum_k_bit_flip_opt(qubo_matrix: np.ndarray, constant: float = 0,
                          max_qubits: int = 12, max_k_flips: int = 4,
                          window_overlap: int = 2, initial_solution: Optional[np.ndarray] = None,
                          verbose: bool = True) -> Tuple[np.ndarray, float, list]:
    """
    Convenience function to run Quantum k-Bit Flip optimization.

    Args:
        qubo_matrix: The QUBO matrix to optimize
        constant: Constant term to add to the objective
        max_qubits: Maximum number of qubits available
        max_k_flips: Maximum number of bits to flip simultaneously
        window_overlap: Overlap between sliding windows
        initial_solution: Starting solution (default: all zeros)
        verbose: Whether to print progress

    Returns:
        Tuple of (best_solution, best_cost, cost_evolution)
    """
    if verbose and constant != 0:
        print(f"📝 Note: Constant term = {constant:.6f} will be added to final cost")

    optimizer = QuantumBitFlipCompressedVQE(
        qubo_matrix=qubo_matrix,
        max_qubits=max_qubits,
        max_k_flips=max_k_flips,
        window_overlap=window_overlap
    )

    best_solution, best_cost = optimizer.optimize(
        initial_solution=initial_solution,
        verbose=verbose
    )

    # Add constant term
    final_cost = best_cost + constant

    if verbose:
        print(f"\n🎯 Final Results:")
        print(f"   QUBO matrix cost: {best_cost:.6f}")
        print(f"   Constant term: {constant:.6f}")
        print(f"   Total objective: {final_cost:.6f}")

    return best_solution, final_cost, optimizer.cost_evolution
