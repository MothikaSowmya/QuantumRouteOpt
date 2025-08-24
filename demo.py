#!/usr/bin/env python3
"""
Quick demo of the Quantum Path Planning QAOA project
"""

import os
import sys
import numpy as np

# Simple demo without user input
def demo_quantum_path_planning():
    """Run a simple demonstration of the quantum path planning"""
    
    print("🚀 Quantum Path Planning using QAOA - Demo")
    print("="*50)
    
    # Import the modules
    try:
        from qubo_builder import QUBOBuilder
        from qaoa_solver import QAOASolver
        from classical_solver import ClassicalSolver
        from visualize import RouteVisualizer
        print("✅ All modules imported successfully")
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return
    
    # Create a simple 6-city problem
    print("\n🏙️  Creating 6-city TSP problem...")
    cities = {
        'Depot': (0, 0),
        'City_A': (2, 3),
        'City_B': (5, 1),
        'City_C': (6, 4),
        'City_D': (3, 6),
        'City_E': (1, 5),
    }
    
    city_names = list(cities.keys())
    n_cities = len(city_names)
    
    # Calculate distance matrix
    distance_matrix = np.zeros((n_cities, n_cities))
    for i, city1 in enumerate(city_names):
        for j, city2 in enumerate(city_names):
            if i != j:
                x1, y1 = cities[city1]
                x2, y2 = cities[city2]
                distance = np.sqrt((x1 - x2)**2 + (y1 - y2)**2)
                distance_matrix[i][j] = distance
    
    print(f"✅ Problem created: {n_cities} cities")
    print(f"Cities: {', '.join(city_names)}")
    
    # Build QUBO
    print("\n🧮 Building QUBO formulation...")
    qubo_builder = QUBOBuilder(distance_matrix)
    qubo_matrix = qubo_builder.build_qubo()
    
    # Solve with classical method first (faster)
    print("\n💻 Solving with classical method...")
    classical_solver = ClassicalSolver(distance_matrix)
    classical_result = classical_solver.solve()
    
    print(f"Classical solution:")
    print(f"  Route: {' → '.join([city_names[i] for i in classical_result['route']])}")
    print(f"  Distance: {classical_result['distance']:.2f}")
    print(f"  Method: {classical_result['method']}")
    
    # Solve with QAOA (using simulator)
    print("\n🔬 Solving with QAOA (this may take a moment)...")
    qaoa_solver = QAOASolver(qubo_matrix, n_cities, use_real_backend=False)
    
    try:
        quantum_result = qaoa_solver.solve()
        
        # Calculate actual metrics
        quantum_route_indices = quantum_result['route']
        quantum_distance = qubo_builder.calculate_route_distance(quantum_route_indices)
        
        print(f"Quantum QAOA solution:")
        print(f"  Route: {' → '.join([city_names[i] for i in quantum_route_indices])}")
        print(f"  Distance: {quantum_distance:.2f}")
        print(f"  Probability: {quantum_result['probability']:.1%}")
        print(f"  QUBO Cost: {quantum_result['cost']:.2f}")
        
        # Comparison
        print(f"\n📊 Comparison:")
        difference = ((quantum_distance - classical_result['distance']) / classical_result['distance']) * 100
        print(f"  Distance difference: {difference:+.1f}%")
        
        if abs(difference) < 10:
            print("  🎯 Quantum solution is competitive!")
        elif difference < 0:
            print("  🏆 Quantum solution is better!")
        else:
            print("  📈 Classical solution is better for this instance")
            
    except Exception as e:
        print(f"❌ QAOA solving failed: {e}")
        print("This might be due to quantum circuit complexity or backend issues")
    
    print("\n✅ Demo complete!")
    print("\nTo run the full interactive version, use: python main.py")
    print("To enable IBM Quantum hardware, set IBM_QUANTUM_TOKEN in .env file")

if __name__ == "__main__":
    demo_quantum_path_planning()