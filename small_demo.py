#!/usr/bin/env python3
"""
Small demo with 4 cities that works within quantum simulator limits
"""

import numpy as np

def small_demo():
    """Run demo with 4 cities (16 qubits) that fits in simulator"""
    
    print("🚀 Small Quantum Path Planning Demo (4 Cities)")
    print("="*50)
    
    from qubo_builder import QUBOBuilder
    from qaoa_solver import QAOASolver
    from classical_solver import ClassicalSolver
    
    # Create 4-city problem
    cities = {
        'Depot': (0, 0),
        'City_A': (3, 4),
        'City_B': (6, 2),
        'City_C': (2, 5),
    }
    
    city_names = list(cities.keys())
    n_cities = len(city_names)
    
    # Distance matrix
    distance_matrix = np.zeros((n_cities, n_cities))
    for i, city1 in enumerate(city_names):
        for j, city2 in enumerate(city_names):
            if i != j:
                x1, y1 = cities[city1]
                x2, y2 = cities[city2]
                distance_matrix[i][j] = np.sqrt((x1 - x2)**2 + (y1 - y2)**2)
    
    print(f"🏙️  Problem: {n_cities} cities, {n_cities**2} qubits")
    
    # Classical solution
    classical_solver = ClassicalSolver(distance_matrix)
    classical_result = classical_solver.solve()
    print(f"💻 Classical: {classical_result['distance']:.2f}")
    
    # QAOA solution
    qubo_builder = QUBOBuilder(distance_matrix)
    qubo_matrix = qubo_builder.build_qubo()
    
    qaoa_solver = QAOASolver(qubo_matrix, n_cities, use_real_backend=False)
    
    try:
        quantum_result = qaoa_solver.solve()
        quantum_distance = qubo_builder.calculate_route_distance(quantum_result['route'])
        print(f"🔬 Quantum: {quantum_distance:.2f}")
        
        diff = ((quantum_distance - classical_result['distance']) / classical_result['distance']) * 100
        print(f"📊 Difference: {diff:+.1f}%")
        
        if abs(diff) < 5:
            print("🎯 Quantum solution is very competitive!")
            
    except Exception as e:
        print(f"⚠️  QAOA issue: {str(e)[:50]}...")
    
    print("✅ Small demo complete!")

if __name__ == "__main__":
    small_demo()