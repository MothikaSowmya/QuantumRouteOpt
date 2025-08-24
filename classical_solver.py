"""
Classical TSP Solver
Provides classical baselines for comparison with quantum results
"""

import numpy as np
import itertools
from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp

class ClassicalSolver:
    """Classical solver for TSP using multiple algorithms"""
    
    def __init__(self, distance_matrix, co2_matrix=None, distance_weight=1.0, co2_weight=0.0):
        """
        Initialize classical solver
        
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
        
        # Create combined cost matrix for multi-objective optimization
        self.cost_matrix = self._create_cost_matrix()
        
        print(f"💻 Classical solver for {self.n_cities} cities")
        print(f"🎯 Objective weights: Distance={distance_weight:.1f}, CO2={co2_weight:.1f}")
    
    def _create_cost_matrix(self):
        """Create combined cost matrix for multi-objective optimization"""
        cost_matrix = self.distance_weight * self.distance_matrix
        
        if self.co2_matrix is not None:
            cost_matrix += self.co2_weight * self.co2_matrix
        
        return cost_matrix
    
    def solve(self):
        """
        Solve TSP using the most appropriate classical method
        
        Returns:
            dict: Solution containing route, distance, CO2, and metadata
        """
        if self.n_cities <= 8:
            # Use brute force for small problems
            print("🔍 Using brute force (optimal)")
            return self._solve_brute_force()
        elif self.n_cities <= 20:
            # Use OR-Tools for medium problems
            print("🛠️  Using OR-Tools")
            return self._solve_ortools()
        else:
            # Use nearest neighbor for large problems
            print("🚶 Using nearest neighbor heuristic")
            return self._solve_nearest_neighbor()
    
    def _solve_brute_force(self):
        """Solve using brute force (guaranteed optimal for small instances)"""
        cities = list(range(1, self.n_cities))  # Exclude depot (city 0)
        best_route = None
        best_cost = float('inf')
        
        # Try all permutations
        for perm in itertools.permutations(cities):
            route = [0] + list(perm) + [0]  # Start and end at depot
            cost = self._calculate_route_cost(route)
            
            if cost < best_cost:
                best_cost = cost
                best_route = route
        
        distance = self._calculate_route_distance(best_route)
        co2 = self._calculate_route_co2(best_route)
        
        return {
            'route': best_route,
            'cost': best_cost,
            'distance': distance,
            'co2_emissions': co2,
            'method': 'Brute Force (Optimal)'
        }
    
    def _solve_ortools(self):
        """Solve using Google OR-Tools"""
        # Create routing model
        manager = pywrapcp.RoutingIndexManager(self.n_cities, 1, 0)  # 1 vehicle, start at depot (0)
        routing = pywrapcp.RoutingModel(manager)
        
        # Create distance callback
        def distance_callback(from_index, to_index):
            from_node = manager.IndexToNode(from_index)
            to_node = manager.IndexToNode(to_index)
            return int(self.cost_matrix[from_node][to_node] * 1000)  # Scale for integer arithmetic
        
        transit_callback_index = routing.RegisterTransitCallback(distance_callback)
        routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
        
        # Set search parameters
        search_parameters = pywrapcp.DefaultRoutingSearchParameters()
        search_parameters.first_solution_strategy = (
            routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
        )
        search_parameters.local_search_metaheuristic = (
            routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
        )
        search_parameters.time_limit.seconds = 10
        
        # Solve
        solution = routing.SolveWithParameters(search_parameters)
        
        if solution:
            route = self._extract_ortools_route(manager, routing, solution)
            distance = self._calculate_route_distance(route)
            co2 = self._calculate_route_co2(route)
            cost = self._calculate_route_cost(route)
            
            return {
                'route': route,
                'cost': cost,
                'distance': distance,
                'co2_emissions': co2,
                'method': 'OR-Tools'
            }
        else:
            # Fallback to nearest neighbor
            return self._solve_nearest_neighbor()
    
    def _solve_nearest_neighbor(self):
        """Solve using nearest neighbor heuristic"""
        route = [0]  # Start at depot
        unvisited = set(range(1, self.n_cities))
        current_city = 0
        
        while unvisited:
            # Find nearest unvisited city
            nearest_city = min(unvisited, key=lambda city: self.cost_matrix[current_city][city])
            route.append(nearest_city)
            unvisited.remove(nearest_city)
            current_city = nearest_city
        
        route.append(0)  # Return to depot
        
        distance = self._calculate_route_distance(route)
        co2 = self._calculate_route_co2(route)
        cost = self._calculate_route_cost(route)
        
        return {
            'route': route,
            'cost': cost,
            'distance': distance,
            'co2_emissions': co2,
            'method': 'Nearest Neighbor'
        }
    
    def _extract_ortools_route(self, manager, routing, solution):
        """Extract route from OR-Tools solution"""
        route = []
        index = routing.Start(0)
        
        while not routing.IsEnd(index):
            route.append(manager.IndexToNode(index))
            index = solution.Value(routing.NextVar(index))
        
        route.append(0)  # Return to depot
        return route
    
    def _calculate_route_cost(self, route):
        """Calculate total cost of route using combined cost matrix"""
        total_cost = 0
        for i in range(len(route) - 1):
            total_cost += self.cost_matrix[route[i]][route[i + 1]]
        return total_cost
    
    def _calculate_route_distance(self, route):
        """Calculate total distance of route"""
        total_distance = 0
        for i in range(len(route) - 1):
            total_distance += self.distance_matrix[route[i]][route[i + 1]]
        return total_distance
    
    def _calculate_route_co2(self, route):
        """Calculate total CO2 emissions of route"""
        if self.co2_matrix is None:
            return 0
        
        total_co2 = 0
        for i in range(len(route) - 1):
            total_co2 += self.co2_matrix[route[i]][route[i + 1]]
        return total_co2
    
    def solve_all_methods(self):
        """Solve using all available methods for comparison"""
        results = {}
        
        # Brute force (only for small problems)
        if self.n_cities <= 8:
            print("🔍 Solving with brute force...")
            results['Brute Force'] = self._solve_brute_force()
        
        # OR-Tools
        if self.n_cities <= 20:
            print("🛠️  Solving with OR-Tools...")
            results['OR-Tools'] = self._solve_ortools()
        
        # Nearest neighbor
        print("🚶 Solving with nearest neighbor...")
        results['Nearest Neighbor'] = self._solve_nearest_neighbor()
        
        return results