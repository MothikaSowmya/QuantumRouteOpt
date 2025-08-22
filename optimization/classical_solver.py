"""
Classical optimization algorithms for vehicle routing problems
"""

import networkx as nx
import numpy as np
from scipy.optimize import minimize
from typing import List, Tuple, Dict
import time
from datetime import datetime, timedelta
import itertools

from models.fleet_models import OptimizationProblem, OptimizationResult, Route, DeliveryPoint, Vehicle

class ClassicalVRPSolver:
    """Classical algorithms for Vehicle Routing Problem (VRP)"""
    
    def __init__(self, problem: OptimizationProblem):
        self.problem = problem
        self.distance_matrix = problem.get_distance_matrix()
        
    def solve_nearest_neighbor(self) -> OptimizationResult:
        """Solve using Nearest Neighbor heuristic"""
        start_time = time.time()
        
        routes = []
        unvisited_points = self.problem.delivery_points.copy()
        
        for vehicle in self.problem.vehicles:
            if not unvisited_points:
                break
                
            route_points = []
            current_load = 0.0
            current_location_idx = 0  # Depot index
            
            while unvisited_points:
                # Find nearest feasible point
                best_point = None
                best_distance = float('inf')
                best_idx = -1
                
                for i, point in enumerate(unvisited_points):
                    # Check capacity constraint
                    if current_load + point.demand > vehicle.capacity:
                        continue
                    
                    point_idx = self.problem.delivery_points.index(point) + 1  # +1 for depot
                    distance = self.distance_matrix[current_location_idx][point_idx]
                    
                    if distance < best_distance:
                        best_distance = distance
                        best_point = point
                        best_idx = i
                
                if best_point is None:
                    break  # No feasible points for this vehicle
                
                route_points.append(best_point)
                current_load += best_point.demand
                current_location_idx = self.problem.delivery_points.index(best_point) + 1
                unvisited_points.pop(best_idx)
            
            if route_points:
                route = Route(vehicle=vehicle, delivery_points=route_points)
                route.calculate_metrics()
                routes.append(route)
        
        computation_time = time.time() - start_time
        
        return OptimizationResult(
            routes=routes,
            algorithm_name="Nearest Neighbor",
            computation_time=computation_time
        )
    
    def solve_savings_algorithm(self) -> OptimizationResult:
        """Solve using Clarke-Wright Savings Algorithm"""
        start_time = time.time()
        
        # Calculate savings matrix
        n_points = len(self.problem.delivery_points)
        savings = np.zeros((n_points, n_points))
        
        for i in range(n_points):
            for j in range(i + 1, n_points):
                # Savings = distance(depot,i) + distance(depot,j) - distance(i,j)
                savings[i][j] = (
                    self.distance_matrix[0][i + 1] + 
                    self.distance_matrix[0][j + 1] - 
                    self.distance_matrix[i + 1][j + 1]
                )
                savings[j][i] = savings[i][j]
        
        # Sort savings in descending order
        savings_list = []
        for i in range(n_points):
            for j in range(i + 1, n_points):
                savings_list.append((savings[i][j], i, j))
        
        savings_list.sort(reverse=True)
        
        # Initialize routes (each customer is its own route)
        routes = []
        point_to_route = {}
        
        for i, point in enumerate(self.problem.delivery_points):
            route = Route(vehicle=self.problem.vehicles[0], delivery_points=[point])
            routes.append(route)
            point_to_route[i] = len(routes) - 1
        
        # Merge routes based on savings
        for saving_value, i, j in savings_list:
            route_i = point_to_route[i]
            route_j = point_to_route[j]
            
            if route_i == route_j:
                continue  # Same route
            
            # Check if merging is feasible
            merged_points = routes[route_i].delivery_points + routes[route_j].delivery_points
            total_demand = sum(p.demand for p in merged_points)
            
            # Find available vehicle with sufficient capacity
            suitable_vehicle = None
            for vehicle in self.problem.vehicles:
                if total_demand <= vehicle.capacity:
                    suitable_vehicle = vehicle
                    break
            
            if suitable_vehicle is None:
                continue
            
            # Merge routes
            new_route = Route(vehicle=suitable_vehicle, delivery_points=merged_points)
            
            # Update point_to_route mapping
            new_route_idx = len(routes)
            routes.append(new_route)
            
            for point_idx in range(len(self.problem.delivery_points)):
                if point_to_route[point_idx] in [route_i, route_j]:
                    point_to_route[point_idx] = new_route_idx
            
            # Mark old routes as invalid
            routes[route_i] = None
            routes[route_j] = None
        
        # Filter out None routes and calculate metrics
        valid_routes = []
        for route in routes:
            if route is not None:
                route.calculate_metrics()
                valid_routes.append(route)
        
        # Assign vehicles properly
        for i, route in enumerate(valid_routes):
            if i < len(self.problem.vehicles):
                route.vehicle = self.problem.vehicles[i]
        
        computation_time = time.time() - start_time
        
        return OptimizationResult(
            routes=valid_routes,
            algorithm_name="Clarke-Wright Savings",
            computation_time=computation_time
        )
    
    def solve_genetic_algorithm(self, generations: int = 100, population_size: int = 50) -> OptimizationResult:
        """Solve using Genetic Algorithm"""
        start_time = time.time()
        
        # Simple genetic algorithm implementation for VRP
        def create_individual():
            """Create a random individual (route assignment)"""
            points = list(range(len(self.problem.delivery_points)))
            np.random.shuffle(points)
            return points
        
        def fitness(individual):
            """Calculate fitness (lower is better)"""
            routes = self._decode_individual(individual)
            total_distance = sum(route.total_distance for route in routes if route.feasible)
            total_violations = sum(len(route.violation_reasons) for route in routes)
            return total_distance + total_violations * 1000  # Penalty for violations
        
        def crossover(parent1, parent2):
            """Order crossover (OX)"""
            size = len(parent1)
            start, end = sorted(np.random.choice(size, 2, replace=False))
            
            child = [-1] * size
            child[start:end] = parent1[start:end]
            
            pointer = end
            for item in parent2[end:] + parent2[:end]:
                if item not in child:
                    child[pointer % size] = item
                    pointer += 1
            
            return child
        
        def mutate(individual, mutation_rate=0.1):
            """Swap mutation"""
            if np.random.random() < mutation_rate:
                i, j = np.random.choice(len(individual), 2, replace=False)
                individual[i], individual[j] = individual[j], individual[i]
            return individual
        
        # Initialize population
        population = [create_individual() for _ in range(population_size)]
        
        for generation in range(generations):
            # Evaluate fitness
            fitness_scores = [fitness(individual) for individual in population]
            
            # Selection (tournament selection)
            new_population = []
            for _ in range(population_size):
                tournament_indices = np.random.choice(population_size, 3, replace=False)
                winner_idx = tournament_indices[np.argmin([fitness_scores[i] for i in tournament_indices])]
                new_population.append(population[winner_idx].copy())
            
            # Crossover and mutation
            for i in range(0, population_size - 1, 2):
                if np.random.random() < 0.8:  # Crossover probability
                    new_population[i] = crossover(new_population[i], new_population[i + 1])
                    new_population[i + 1] = crossover(new_population[i + 1], new_population[i])
                
                new_population[i] = mutate(new_population[i])
                new_population[i + 1] = mutate(new_population[i + 1])
            
            population = new_population
        
        # Get best solution
        fitness_scores = [fitness(individual) for individual in population]
        best_individual = population[np.argmin(fitness_scores)]
        best_routes = self._decode_individual(best_individual)
        
        computation_time = time.time() - start_time
        
        return OptimizationResult(
            routes=best_routes,
            algorithm_name="Genetic Algorithm",
            computation_time=computation_time
        )
    
    def _decode_individual(self, individual: List[int]) -> List[Route]:
        """Decode individual into routes"""
        routes = []
        current_vehicle_idx = 0
        current_points = []
        current_load = 0.0
        
        for point_idx in individual:
            if current_vehicle_idx >= len(self.problem.vehicles):
                break
                
            point = self.problem.delivery_points[point_idx]
            vehicle = self.problem.vehicles[current_vehicle_idx]
            
            # Check if point fits in current vehicle
            if current_load + point.demand <= vehicle.capacity:
                current_points.append(point)
                current_load += point.demand
            else:
                # Create route for current vehicle and move to next
                if current_points:
                    route = Route(vehicle=vehicle, delivery_points=current_points)
                    route.calculate_metrics()
                    routes.append(route)
                
                current_vehicle_idx += 1
                current_points = [point]
                current_load = point.demand
        
        # Add final route
        if current_points and current_vehicle_idx < len(self.problem.vehicles):
            route = Route(
                vehicle=self.problem.vehicles[current_vehicle_idx], 
                delivery_points=current_points
            )
            route.calculate_metrics()
            routes.append(route)
        
        return routes
    
    def solve_all_algorithms(self) -> Dict[str, OptimizationResult]:
        """Run all classical algorithms and return results"""
        results = {}
        
        print("Running Nearest Neighbor...")
        results['Nearest Neighbor'] = self.solve_nearest_neighbor()
        
        print("Running Clarke-Wright Savings...")
        results['Clarke-Wright Savings'] = self.solve_savings_algorithm()
        
        print("Running Genetic Algorithm...")
        results['Genetic Algorithm'] = self.solve_genetic_algorithm(generations=50)
        
        return results
