#!/usr/bin/env python3
"""
Quantum Path Planning using QAOA
Main entry point for the quantum TSP solver
"""

import os
import time
import numpy as np
from dotenv import load_dotenv

from qubo_builder import QUBOBuilder
from qaoa_solver import QAOASolver
from classical_solver import ClassicalSolver
from visualize import RouteVisualizer

# Load environment variables
load_dotenv()

def create_sample_problem():
    """Create a sample TSP problem with 6 cities"""
    # City coordinates (x, y) - can be thought of as delivery locations
    cities = {
        'Depot': (0, 0),
        'City_A': (2, 3),
        'City_B': (5, 1),
        'City_C': (6, 4),
        'City_D': (3, 6),
        'City_E': (1, 5),
    }
    
    # Calculate distance matrix
    city_names = list(cities.keys())
    n_cities = len(city_names)
    distance_matrix = np.zeros((n_cities, n_cities))
    
    for i, city1 in enumerate(city_names):
        for j, city2 in enumerate(city_names):
            if i != j:
                x1, y1 = cities[city1]
                x2, y2 = cities[city2]
                distance = np.sqrt((x1 - x2)**2 + (y1 - y2)**2)
                distance_matrix[i][j] = distance
    
    return cities, city_names, distance_matrix

def create_multi_objective_problem():
    """Create a problem with both distance and CO2 emissions"""
    cities, city_names, distance_matrix = create_sample_problem()
    
    # CO2 emission factors (kg per unit distance)
    # Different routes might have different emission factors due to traffic, road types, etc.
    emission_factors = np.array([
        [0.0, 0.8, 1.2, 0.9, 1.1, 0.7],  # From Depot
        [0.8, 0.0, 1.0, 1.3, 0.9, 1.1],  # From City_A
        [1.2, 1.0, 0.0, 0.8, 1.4, 1.2],  # From City_B
        [0.9, 1.3, 0.8, 0.0, 1.0, 1.5],  # From City_C
        [1.1, 0.9, 1.4, 1.0, 0.0, 0.6],  # From City_D
        [0.7, 1.1, 1.2, 1.5, 0.6, 0.0],  # From City_E
    ])
    
    # CO2 emissions matrix
    co2_matrix = distance_matrix * emission_factors
    
    return cities, city_names, distance_matrix, co2_matrix

def print_summary(quantum_result, classical_result, quantum_time, classical_time):
    """Print comparison summary"""
    print("\n" + "="*60)
    print("QUANTUM vs CLASSICAL COMPARISON SUMMARY")
    print("="*60)
    
    print(f"\n🔬 QUANTUM RESULT (QAOA):")
    print(f"   Route: {' → '.join(quantum_result['route'])}")
    print(f"   Total Distance: {quantum_result['distance']:.2f}")
    if 'co2_emissions' in quantum_result:
        print(f"   CO2 Emissions: {quantum_result['co2_emissions']:.2f} kg")
    print(f"   Execution Time: {quantum_time:.3f} seconds")
    print(f"   Optimal Solution: {quantum_result['is_optimal']}")
    
    print(f"\n💻 CLASSICAL RESULT:")
    print(f"   Route: {' → '.join(classical_result['route'])}")
    print(f"   Total Distance: {classical_result['distance']:.2f}")
    if 'co2_emissions' in classical_result:
        print(f"   CO2 Emissions: {classical_result['co2_emissions']:.2f} kg")
    print(f"   Execution Time: {classical_time:.3f} seconds")
    
    print(f"\n📊 PERFORMANCE COMPARISON:")
    distance_diff = ((quantum_result['distance'] - classical_result['distance']) / 
                    classical_result['distance'] * 100)
    print(f"   Distance Difference: {distance_diff:+.1f}%")
    
    if 'co2_emissions' in quantum_result:
        co2_diff = ((quantum_result['co2_emissions'] - classical_result['co2_emissions']) / 
                   classical_result['co2_emissions'] * 100)
        print(f"   CO2 Difference: {co2_diff:+.1f}%")
    
    speedup = classical_time / quantum_time
    print(f"   Time Comparison: {speedup:.1f}x {'faster' if speedup > 1 else 'slower'}")
    
    print("="*60)

def main():
    """Main execution function"""
    print("🚀 Quantum Path Planning using QAOA")
    print("Solving Traveling Salesman Problem with Quantum Computing\n")
    
    # User configuration
    use_multi_objective = input("Use multi-objective optimization (distance + CO2)? (y/n): ").lower() == 'y'
    
    if use_multi_objective:
        print("\n🌱 Multi-objective optimization enabled!")
        distance_weight = float(input("Distance weight (0-1): ") or "0.7")
        co2_weight = 1.0 - distance_weight
        print(f"Weights: Distance={distance_weight:.1f}, CO2={co2_weight:.1f}")
        
        cities, city_names, distance_matrix, co2_matrix = create_multi_objective_problem()
    else:
        print("\n📍 Single-objective optimization (distance only)")
        cities, city_names, distance_matrix = create_sample_problem()
        co2_matrix = None
        distance_weight, co2_weight = 1.0, 0.0
    
    print(f"\n🏙️  Problem: {len(city_names)} cities")
    print(f"Cities: {', '.join(city_names)}")
    
    # Check for IBM Quantum token
    ibm_token = os.getenv('IBM_QUANTUM_TOKEN')
    use_real_backend = False
    
    if ibm_token:
        use_real = input("\nIBM Quantum token found. Use real quantum hardware? (y/n): ").lower() == 'y'
        if use_real:
            use_real_backend = True
            print("🔗 Will attempt to use IBM Quantum hardware")
    
    if not use_real_backend:
        print("🖥️  Using Qiskit Aer simulator")
    
    # Build QUBO
    print("\n🧮 Building QUBO formulation...")
    qubo_builder = QUBOBuilder(distance_matrix, co2_matrix, distance_weight, co2_weight)
    qubo_matrix = qubo_builder.build_qubo()
    
    # Solve with QAOA
    print("🔬 Solving with QAOA...")
    qaoa_solver = QAOASolver(qubo_matrix, len(city_names), use_real_backend, ibm_token)
    
    start_time = time.time()
    quantum_result = qaoa_solver.solve()
    quantum_time = time.time() - start_time
    
    # Add route names and calculate metrics
    quantum_route_indices = quantum_result['route']
    quantum_route_names = [city_names[i] for i in quantum_route_indices]
    quantum_distance = qubo_builder.calculate_route_distance(quantum_route_indices)
    quantum_co2 = qubo_builder.calculate_route_co2(quantum_route_indices) if co2_matrix is not None else 0
    
    quantum_result.update({
        'route': quantum_route_names,
        'distance': quantum_distance,
        'co2_emissions': quantum_co2
    })
    
    # Solve with classical method
    print("💻 Solving with classical method...")
    classical_solver = ClassicalSolver(distance_matrix, co2_matrix, distance_weight, co2_weight)
    
    start_time = time.time()
    classical_result = classical_solver.solve()
    classical_time = time.time() - start_time
    
    # Add route names
    classical_route_indices = classical_result['route']
    classical_route_names = [city_names[i] for i in classical_route_indices]
    classical_result['route'] = classical_route_names
    
    # Print results
    print_summary(quantum_result, classical_result, quantum_time, classical_time)
    
    # Visualize results
    print("\n📊 Generating visualization...")
    visualizer = RouteVisualizer(cities, city_names)
    
    # Convert route names back to indices for visualization
    quantum_route_for_viz = [city_names.index(city) for city in quantum_result['route']]
    classical_route_for_viz = [city_names.index(city) for city in classical_result['route']]
    
    visualizer.plot_comparison(
        quantum_route_for_viz, 
        classical_route_for_viz,
        quantum_result['distance'],
        classical_result['distance'],
        quantum_result.get('co2_emissions', 0),
        classical_result.get('co2_emissions', 0)
    )
    
    print("✅ Analysis complete! Check the generated plot.")

if __name__ == "__main__":
    main()