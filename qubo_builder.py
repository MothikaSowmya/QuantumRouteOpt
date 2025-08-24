"""
QUBO Builder for Traveling Salesman Problem
Constructs Quadratic Unconstrained Binary Optimization formulation
"""

import numpy as np

class QUBOBuilder:
    """Build QUBO matrix for TSP with optional multi-objective optimization"""
    
    def __init__(self, distance_matrix, co2_matrix=None, distance_weight=1.0, co2_weight=0.0):
        """
        Initialize QUBO builder
        
        Args:
            distance_matrix: NxN matrix of distances between cities
            co2_matrix: NxN matrix of CO2 emissions (optional)
            distance_weight: Weight for distance objective (0-1)
            co2_weight: Weight for CO2 objective (0-1)
        """
        self.distance_matrix = distance_matrix
        self.co2_matrix = co2_matrix
        self.distance_weight = distance_weight
        self.co2_weight = co2_weight
        self.n_cities = len(distance_matrix)
        self.n_vars = self.n_cities * self.n_cities  # x_ij variables
        
        print(f"📐 Building QUBO for {self.n_cities} cities")
        print(f"🎯 Objective weights: Distance={distance_weight:.1f}, CO2={co2_weight:.1f}")
    
    def build_qubo(self):
        """
        Build QUBO matrix for TSP
        
        Variables: x_ij = 1 if we go from city i to city j, 0 otherwise
        
        Objective: Minimize sum of distances (and optionally CO2)
        Constraints:
        1. Each city has exactly one outgoing edge: sum_j x_ij = 1 for all i
        2. Each city has exactly one incoming edge: sum_i x_ij = 1 for all j
        3. No self-loops: x_ii = 0
        """
        qubo_matrix = np.zeros((self.n_vars, self.n_vars))
        
        # Add objective terms (distance and/or CO2)
        self._add_objective_terms(qubo_matrix)
        
        # Add constraint terms
        self._add_constraint_terms(qubo_matrix)
        
        print(f"✅ QUBO matrix built: {self.n_vars}x{self.n_vars}")
        return qubo_matrix
    
    def _add_objective_terms(self, qubo_matrix):
        """Add objective function terms to QUBO matrix"""
        for i in range(self.n_cities):
            for j in range(self.n_cities):
                if i != j:  # No self-loops
                    var_idx = self._get_variable_index(i, j)
                    
                    # Distance component
                    distance_cost = self.distance_weight * self.distance_matrix[i][j]
                    
                    # CO2 component (if provided)
                    co2_cost = 0
                    if self.co2_matrix is not None:
                        co2_cost = self.co2_weight * self.co2_matrix[i][j]
                    
                    total_cost = distance_cost + co2_cost
                    qubo_matrix[var_idx][var_idx] += total_cost
    
    def _add_constraint_terms(self, qubo_matrix):
        """Add constraint penalty terms to QUBO matrix"""
        penalty = 10.0  # Large penalty for constraint violations
        
        # Constraint 1: Each city has exactly one outgoing edge
        for i in range(self.n_cities):
            # Penalty for (sum_j x_ij - 1)^2
            for j1 in range(self.n_cities):
                if i != j1:
                    var1 = self._get_variable_index(i, j1)
                    # Linear term: -2 * x_ij (from expanding (sum - 1)^2)
                    qubo_matrix[var1][var1] += penalty * (-2)
                    
                    # Quadratic terms: 2 * x_ij * x_ik for j != k
                    for j2 in range(j1 + 1, self.n_cities):
                        if i != j2:
                            var2 = self._get_variable_index(i, j2)
                            qubo_matrix[var1][var2] += penalty * 2
                            qubo_matrix[var2][var1] += penalty * 2
        
        # Constraint 2: Each city has exactly one incoming edge
        for j in range(self.n_cities):
            # Penalty for (sum_i x_ij - 1)^2
            for i1 in range(self.n_cities):
                if i1 != j:
                    var1 = self._get_variable_index(i1, j)
                    # Linear term: -2 * x_ij
                    qubo_matrix[var1][var1] += penalty * (-2)
                    
                    # Quadratic terms: 2 * x_ij * x_kj for i != k
                    for i2 in range(i1 + 1, self.n_cities):
                        if i2 != j:
                            var2 = self._get_variable_index(i2, j)
                            qubo_matrix[var1][var2] += penalty * 2
                            qubo_matrix[var2][var1] += penalty * 2
        
        # Add constant term for constraints (since we expand (sum - 1)^2)
        # This doesn't affect optimization but affects absolute energy
        constant_penalty = penalty * 2 * self.n_cities  # Two constraints per city
        qubo_matrix[0][0] += constant_penalty
    
    def _get_variable_index(self, i, j):
        """Convert (i,j) city pair to variable index"""
        return i * self.n_cities + j
    
    def decode_solution(self, solution_bitstring):
        """
        Decode QAOA solution bitstring to TSP route
        
        Args:
            solution_bitstring: Binary string of length n_vars
            
        Returns:
            dict: Route information including path and validity
        """
        # Convert bitstring to variable assignments
        x_vars = np.array([int(bit) for bit in solution_bitstring])
        x_matrix = x_vars.reshape((self.n_cities, self.n_cities))
        
        # Extract route from variable assignments
        route = self._extract_route_from_matrix(x_matrix)
        
        # Check if solution is valid
        is_valid = self._is_valid_solution(x_matrix)
        
        # Calculate route metrics
        distance = self.calculate_route_distance(route) if route else float('inf')
        co2 = self.calculate_route_co2(route) if route and self.co2_matrix is not None else 0
        
        return {
            'route': route,
            'distance': distance,
            'co2_emissions': co2,
            'is_valid': is_valid,
            'x_matrix': x_matrix
        }
    
    def _extract_route_from_matrix(self, x_matrix):
        """Extract TSP route from solution matrix"""
        try:
            route = []
            current_city = 0  # Start from depot (city 0)
            visited = set()
            
            for _ in range(self.n_cities):
                if current_city in visited:
                    break
                
                route.append(current_city)
                visited.add(current_city)
                
                # Find next city
                next_city = None
                for j in range(self.n_cities):
                    if x_matrix[current_city][j] == 1 and j not in visited:
                        next_city = j
                        break
                
                if next_city is None:
                    break
                
                current_city = next_city
            
            # Add return to start if we have a complete tour
            if len(route) == self.n_cities:
                route.append(0)  # Return to depot
            
            return route
        except:
            return []
    
    def _is_valid_solution(self, x_matrix):
        """Check if solution satisfies TSP constraints"""
        # Check constraint 1: Each city has exactly one outgoing edge
        for i in range(self.n_cities):
            if np.sum(x_matrix[i]) != 1:
                return False
        
        # Check constraint 2: Each city has exactly one incoming edge
        for j in range(self.n_cities):
            if np.sum(x_matrix[:, j]) != 1:
                return False
        
        # Check no self-loops
        for i in range(self.n_cities):
            if x_matrix[i][i] != 0:
                return False
        
        return True
    
    def calculate_route_distance(self, route):
        """Calculate total distance of a route"""
        if len(route) < 2:
            return float('inf')
        
        total_distance = 0
        for i in range(len(route) - 1):
            total_distance += self.distance_matrix[route[i]][route[i + 1]]
        
        return total_distance
    
    def calculate_route_co2(self, route):
        """Calculate total CO2 emissions of a route"""
        if self.co2_matrix is None or len(route) < 2:
            return 0
        
        total_co2 = 0
        for i in range(len(route) - 1):
            total_co2 += self.co2_matrix[route[i]][route[i + 1]]
        
        return total_co2