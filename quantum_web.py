#!/usr/bin/env python3
"""
Web interface for Quantum Path Planning using Streamlit
"""

import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import time

# Import quantum modules
from qubo_builder import QUBOBuilder
from qaoa_solver import QAOASolver
from classical_solver import ClassicalSolver
from visualize import RouteVisualizer

def main():
    st.set_page_config(
        page_title="Quantum Path Planning with QAOA",
        page_icon="🔬",
        layout="wide"
    )

    st.title("🔬 Quantum Path Planning using QAOA")
    st.markdown("**Solving Traveling Salesman Problems with Quantum Computing**")

    # Sidebar configuration
    st.sidebar.header("Problem Configuration")
    
    # Problem size selection
    problem_size = st.sidebar.selectbox(
        "Problem Size",
        [3, 4, 5],
        index=1,
        help="Number of cities (3-5 cities to fit quantum simulator limits)"
    )
    
    # Algorithm selection
    st.sidebar.subheader("Algorithms to Run")
    run_classical = st.sidebar.checkbox("Classical Solver", value=True)
    run_quantum = st.sidebar.checkbox("Quantum QAOA", value=True)
    
    if run_quantum:
        qaoa_layers = st.sidebar.slider("QAOA Layers", 1, 3, 2)
        qaoa_shots = st.sidebar.slider("Quantum Shots", 256, 2048, 1024)

    # Generate problem button
    if st.sidebar.button("Generate & Solve Problem", type="primary"):
        
        # Create problem
        with st.spinner("Creating TSP problem..."):
            cities, city_names, distance_matrix = create_problem(problem_size)
        
        st.success(f"✅ Generated {problem_size}-city TSP problem")
        
        # Display problem info
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Problem Details")
            st.write(f"**Cities:** {', '.join(city_names)}")
            st.write(f"**Variables:** {problem_size**2} qubits needed")
            
            # Show distance matrix
            st.write("**Distance Matrix:**")
            st.dataframe(distance_matrix, use_container_width=True)
        
        with col2:
            st.subheader("City Locations")
            fig, ax = plt.subplots(figsize=(6, 6))
            
            coords = [(0, 0), (3, 4), (6, 2), (2, 5), (5, 6)][:problem_size]
            x_coords = [c[0] for c in coords]
            y_coords = [c[1] for c in coords]
            
            ax.scatter(x_coords, y_coords, c='blue', s=200, alpha=0.7)
            ax.scatter(x_coords[0], y_coords[0], c='red', s=300, marker='s', label='Depot')
            
            for i, name in enumerate(city_names):
                ax.annotate(name, (x_coords[i], y_coords[i]), 
                           xytext=(5, 5), textcoords='offset points')
            
            ax.set_title("City Positions")
            ax.legend()
            ax.grid(True, alpha=0.3)
            st.pyplot(fig)
        
        # Results section
        st.subheader("Optimization Results")
        
        results = {}
        
        # Classical solution
        if run_classical:
            with st.spinner("Solving with classical algorithm..."):
                classical_solver = ClassicalSolver(distance_matrix)
                start_time = time.time()
                classical_result = classical_solver.solve()
                classical_time = time.time() - start_time
                results['Classical'] = (classical_result, classical_time)
        
        # Quantum solution
        if run_quantum:
            with st.spinner("Solving with QAOA (this may take a moment)..."):
                try:
                    qubo_builder = QUBOBuilder(distance_matrix)
                    qubo_matrix = qubo_builder.build_qubo()
                    
                    qaoa_solver = QAOASolver(qubo_matrix, problem_size, use_real_backend=False)
                    qaoa_solver.p_layers = qaoa_layers
                    qaoa_solver.shots = qaoa_shots
                    
                    start_time = time.time()
                    quantum_result = qaoa_solver.solve()
                    quantum_time = time.time() - start_time
                    
                    # Calculate actual distance
                    quantum_distance = qubo_builder.calculate_route_distance(quantum_result['route'])
                    quantum_result['distance'] = quantum_distance
                    
                    results['Quantum QAOA'] = (quantum_result, quantum_time)
                    
                except Exception as e:
                    st.error(f"❌ QAOA failed: {str(e)}")
                    st.info("💡 Try reducing problem size or QAOA parameters")
        
        # Display results
        if results:
            display_results(results, city_names, distance_matrix)

def create_problem(n_cities):
    """Create a TSP problem with n cities"""
    city_names = ['Depot', 'City_A', 'City_B', 'City_C', 'City_D'][:n_cities]
    
    # Predefined coordinates for consistent problems
    coordinates = [(0, 0), (3, 4), (6, 2), (2, 5), (5, 6)][:n_cities]
    cities = dict(zip(city_names, coordinates))
    
    # Calculate distance matrix
    distance_matrix = np.zeros((n_cities, n_cities))
    for i in range(n_cities):
        for j in range(n_cities):
            if i != j:
                x1, y1 = coordinates[i]
                x2, y2 = coordinates[j]
                distance_matrix[i][j] = np.sqrt((x1 - x2)**2 + (y1 - y2)**2)
    
    return cities, city_names, distance_matrix

def display_results(results, city_names, distance_matrix):
    """Display optimization results"""
    
    # Results comparison table
    st.subheader("📊 Results Comparison")
    
    comparison_data = []
    for method, (result, exec_time) in results.items():
        if method == 'Classical':
            route_names = [city_names[i] for i in result['route']]
            distance = result['distance']
        else:  # Quantum
            route_names = [city_names[i] for i in result['route']]
            distance = result['distance']
            
        comparison_data.append({
            'Method': method,
            'Route': ' → '.join(route_names),
            'Distance': f"{distance:.2f}",
            'Time (s)': f"{exec_time:.3f}"
        })
    
    st.table(comparison_data)
    
    # Performance metrics
    if len(results) == 2:
        classical_dist = list(results.values())[0][0]['distance']
        quantum_dist = list(results.values())[1][0]['distance']
        
        difference = ((quantum_dist - classical_dist) / classical_dist) * 100
        
        st.subheader("🎯 Performance Analysis")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Classical Distance", f"{classical_dist:.2f}")
        with col2:
            st.metric("Quantum Distance", f"{quantum_dist:.2f}")
        with col3:
            st.metric("Difference", f"{difference:+.1f}%")
        
        if abs(difference) < 5:
            st.success("🎉 Quantum solution is very competitive!")
        elif difference < 0:
            st.success("🏆 Quantum solution found a better route!")
        else:
            st.info("📈 Classical solution is better for this instance")
    
    # Route visualization
    st.subheader("🗺️ Route Visualization")
    
    fig, axes = plt.subplots(1, len(results), figsize=(6*len(results), 6))
    if len(results) == 1:
        axes = [axes]
    
    coords = [(0, 0), (3, 4), (6, 2), (2, 5), (5, 6)][:len(city_names)]
    
    for idx, (method, (result, _)) in enumerate(results.items()):
        ax = axes[idx]
        
        if method == 'Classical':
            route = result['route']
            color = 'blue'
        else:
            route = result['route']
            color = 'red'
        
        # Plot cities
        x_coords = [coords[i][0] for i in route]
        y_coords = [coords[i][1] for i in route]
        
        ax.scatter([c[0] for c in coords], [c[1] for c in coords], 
                  c='lightblue', s=200, alpha=0.7)
        ax.scatter(coords[0][0], coords[0][1], c='green', s=300, marker='s')
        
        # Plot route
        ax.plot(x_coords, y_coords, color=color, linewidth=3, alpha=0.8)
        ax.plot(x_coords, y_coords, 'o', color=color, markersize=8)
        
        # Add city labels
        for i, name in enumerate(city_names):
            ax.annotate(name, coords[i], xytext=(5, 5), 
                       textcoords='offset points', fontsize=10)
        
        ax.set_title(f"{method} Solution\nDistance: {result['distance']:.2f}")
        ax.grid(True, alpha=0.3)
        ax.set_aspect('equal')
    
    plt.tight_layout()
    st.pyplot(fig)

if __name__ == "__main__":
    main()