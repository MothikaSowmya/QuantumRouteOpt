"""
QAOA Solver for Quantum TSP
Implements Quantum Approximate Optimization Algorithm using Qiskit
"""

import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from qiskit.circuit import Parameter
from scipy.optimize import minimize
import warnings
warnings.filterwarnings('ignore')

class QAOASolver:
    """QAOA solver for TSP using Qiskit"""
    
    def __init__(self, qubo_matrix, n_cities, use_real_backend=False, ibm_token=None):
        """
        Initialize QAOA solver
        
        Args:
            qubo_matrix: QUBO matrix for the TSP problem
            n_cities: Number of cities
            use_real_backend: Whether to use IBM Quantum hardware
            ibm_token: IBM Quantum token for real hardware
        """
        self.qubo_matrix = qubo_matrix
        self.n_cities = n_cities
        self.n_qubits = len(qubo_matrix)
        self.use_real_backend = use_real_backend
        self.ibm_token = ibm_token
        
        # QAOA parameters
        self.p_layers = 2  # Number of QAOA layers
        self.shots = 1024  # Number of measurement shots
        
        # Initialize backend
        self.backend = self._initialize_backend()
        
        print(f"🔬 QAOA Solver initialized:")
        print(f"   Qubits: {self.n_qubits}")
        print(f"   QAOA layers: {self.p_layers}")
        print(f"   Backend: {self.backend.name if hasattr(self.backend, 'name') else 'Aer Simulator'}")
    
    def _initialize_backend(self):
        """Initialize quantum backend (Aer or IBM Quantum)"""
        if self.use_real_backend and self.ibm_token:
            try:
                from qiskit_ibm_runtime import QiskitRuntimeService
                
                # Initialize IBM Quantum service
                service = QiskitRuntimeService(token=self.ibm_token)
                backend = service.least_busy(operational=True, simulator=False)
                print(f"🔗 Connected to IBM Quantum backend: {backend.name}")
                return backend
            except Exception as e:
                print(f"⚠️  Failed to connect to IBM Quantum: {e}")
                print("🖥️  Falling back to Aer simulator")
        
        # Use Aer simulator
        return AerSimulator()
    
    def solve(self):
        """
        Solve TSP using QAOA
        
        Returns:
            dict: Solution containing route, cost, and metadata
        """
        print("🚀 Starting QAOA optimization...")
        
        # Create QAOA circuit
        qaoa_circuit = self._create_qaoa_circuit()
        
        # Classical optimization of QAOA parameters
        initial_params = np.random.uniform(0, 2*np.pi, 2 * self.p_layers)
        
        print("🔧 Optimizing QAOA parameters...")
        result = minimize(
            self._cost_function,
            initial_params,
            args=(qaoa_circuit,),
            method='COBYLA',
            options={'maxiter': 100, 'disp': False}
        )
        
        optimal_params = result.x
        print(f"✅ Parameter optimization complete (iterations: {result.nit})")
        
        # Get final measurement results
        final_counts = self._execute_qaoa(qaoa_circuit, optimal_params)
        
        # Extract best solution
        best_solution = self._extract_best_solution(final_counts)
        
        print(f"🎯 Best solution found with {best_solution['probability']:.1%} probability")
        
        return best_solution
    
    def _create_qaoa_circuit(self):
        """Create parameterized QAOA circuit"""
        qc = QuantumCircuit(self.n_qubits)
        
        # Initialize in superposition
        qc.h(range(self.n_qubits))
        
        # Create parameter list
        beta_params = [Parameter(f'β_{i}') for i in range(self.p_layers)]
        gamma_params = [Parameter(f'γ_{i}') for i in range(self.p_layers)]
        
        # QAOA layers
        for layer in range(self.p_layers):
            # Problem Hamiltonian (phase separation)
            self._add_problem_hamiltonian(qc, gamma_params[layer])
            
            # Mixer Hamiltonian (mixing)
            self._add_mixer_hamiltonian(qc, beta_params[layer])
        
        # Add measurements
        qc.measure_all()
        
        return qc
    
    def _add_problem_hamiltonian(self, qc, gamma):
        """Add problem Hamiltonian to circuit"""
        # Add single-qubit terms
        for i in range(self.n_qubits):
            if self.qubo_matrix[i][i] != 0:
                qc.rz(2 * gamma * self.qubo_matrix[i][i], i)
        
        # Add two-qubit terms
        for i in range(self.n_qubits):
            for j in range(i + 1, self.n_qubits):
                if self.qubo_matrix[i][j] != 0:
                    qc.rzz(2 * gamma * self.qubo_matrix[i][j], i, j)
    
    def _add_mixer_hamiltonian(self, qc, beta):
        """Add mixer Hamiltonian to circuit"""
        for i in range(self.n_qubits):
            qc.rx(2 * beta, i)
    
    def _cost_function(self, params, qaoa_circuit):
        """Cost function for classical optimization"""
        # Execute QAOA with current parameters
        counts = self._execute_qaoa(qaoa_circuit, params, shots=256)  # Fewer shots for optimization
        
        # Calculate expected cost
        expected_cost = 0
        total_shots = sum(counts.values())
        
        for bitstring, count in counts.items():
            probability = count / total_shots
            cost = self._evaluate_cost(bitstring)
            expected_cost += probability * cost
        
        return expected_cost
    
    def _execute_qaoa(self, qaoa_circuit, params, shots=None):
        """Execute QAOA circuit with given parameters"""
        if shots is None:
            shots = self.shots
        
        # Bind parameters
        param_names = [p.name for p in qaoa_circuit.parameters]
        param_dict = dict(zip(param_names, params))
        bound_circuit = qaoa_circuit.assign_parameters(param_dict)
        
        # Transpile for backend
        transpiled_circuit = transpile(bound_circuit, self.backend)
        
        # Execute
        job = self.backend.run(transpiled_circuit, shots=shots)
        result = job.result()
        counts = result.get_counts()
        
        return counts
    
    def _evaluate_cost(self, bitstring):
        """Evaluate QUBO cost for a given bitstring"""
        x = np.array([int(bit) for bit in bitstring])
        cost = x.T @ self.qubo_matrix @ x
        return cost
    
    def _extract_best_solution(self, counts):
        """Extract the best solution from measurement counts"""
        # Find solution with minimum cost
        best_bitstring = None
        best_cost = float('inf')
        best_count = 0
        total_shots = sum(counts.values())
        
        for bitstring, count in counts.items():
            cost = self._evaluate_cost(bitstring)
            if cost < best_cost:
                best_cost = cost
                best_bitstring = bitstring
                best_count = count
        
        # Decode bitstring to route
        route = self._decode_bitstring_to_route(best_bitstring)
        
        # Determine if this is likely optimal (heuristic check)
        probability = best_count / total_shots
        is_optimal = probability > 0.1 and len(route) == self.n_cities + 1  # Complete tour
        
        return {
            'route': route,
            'cost': best_cost,
            'bitstring': best_bitstring,
            'probability': probability,
            'is_optimal': is_optimal,
            'measurement_counts': counts
        }
    
    def _decode_bitstring_to_route(self, bitstring):
        """Decode bitstring to TSP route"""
        # Convert bitstring to matrix
        x_vars = np.array([int(bit) for bit in bitstring])
        x_matrix = x_vars.reshape((self.n_cities, self.n_cities))
        
        # Extract route using a greedy approach
        route = [0]  # Start at depot (city 0)
        current_city = 0
        visited = {0}
        
        for _ in range(self.n_cities - 1):
            next_city = None
            max_prob = -1
            
            # Find the most likely next city
            for j in range(self.n_cities):
                if j not in visited and x_matrix[current_city][j] > max_prob:
                    max_prob = x_matrix[current_city][j]
                    next_city = j
            
            if next_city is not None:
                route.append(next_city)
                visited.add(next_city)
                current_city = next_city
            else:
                # If no valid next city, find any unvisited city
                unvisited = set(range(self.n_cities)) - visited
                if unvisited:
                    next_city = min(unvisited)
                    route.append(next_city)
                    visited.add(next_city)
                    current_city = next_city
        
        # Return to depot
        route.append(0)
        
        return route