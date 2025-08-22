"""
Main dashboard for fleet optimization
"""

import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import time

from models.fleet_models import OptimizationProblem, Location
from optimization.classical_solver import ClassicalVRPSolver
from optimization.quantum_solver import QuantumInspiredVRPSolver
from optimization.constraint_handler import ConstraintHandler
from utils.environmental_calculator import EnvironmentalCalculator
from utils.data_generator import DataGenerator
from visualization.route_visualizer import RouteVisualizer

def main_dashboard():
    """Main fleet optimization dashboard"""
    
    st.header("🚛 Fleet Route Optimization")
    
    # Initialize session state
    if 'optimization_results' not in st.session_state:
        st.session_state.optimization_results = None
    if 'problem_instance' not in st.session_state:
        st.session_state.problem_instance = None
    
    # Sidebar configuration
    st.sidebar.header("Configuration")
    
    # Problem setup section
    with st.sidebar.expander("Problem Setup", expanded=True):
        problem_type = st.selectbox(
            "Problem Type",
            ["Generate Random", "Real City", "Custom Input"],
            help="Choose how to define the optimization problem"
        )
        
        if problem_type == "Generate Random":
            n_delivery_points = st.slider("Number of Delivery Points", 5, 50, 20)
            n_vehicles = st.slider("Number of Vehicles", 1, 8, 3)
            city_radius = st.slider("City Radius (km)", 10, 100, 30)
            
        elif problem_type == "Real City":
            city = st.selectbox(
                "Select City",
                ["new_york", "los_angeles", "chicago", "houston", "phoenix"],
                format_func=lambda x: x.replace("_", " ").title()
            )
            n_delivery_points = st.slider("Number of Delivery Points", 5, 50, 25)
            n_vehicles = st.slider("Number of Vehicles", 1, 8, 4)
    
    # Algorithm selection
    with st.sidebar.expander("Algorithm Selection", expanded=True):
        classical_algorithms = st.multiselect(
            "Classical Algorithms",
            ["Nearest Neighbor", "Clarke-Wright Savings", "Genetic Algorithm"],
            default=["Nearest Neighbor", "Clarke-Wright Savings"]
        )
        
        quantum_algorithms = st.multiselect(
            "Quantum-Inspired Algorithms", 
            ["QAOA-Inspired", "Quantum Annealing", "VQE Simulation"],
            default=["QAOA-Inspired"]
        )
    
    # Optimization objectives
    with st.sidebar.expander("Optimization Objectives"):
        distance_weight = st.slider("Distance Weight", 0.0, 1.0, 0.4)
        fuel_weight = st.slider("Fuel Weight", 0.0, 1.0, 0.3)
        emission_weight = st.slider("Emission Weight", 0.0, 1.0, 0.3)
        
        # Normalize weights
        total_weight = distance_weight + fuel_weight + emission_weight
        if total_weight > 0:
            objectives = {
                'distance': distance_weight / total_weight,
                'fuel': fuel_weight / total_weight,
                'emissions': emission_weight / total_weight
            }
        else:
            objectives = {'distance': 0.4, 'fuel': 0.3, 'emissions': 0.3}
    
    # Generate problem button
    if st.sidebar.button("Generate Problem", type="primary"):
        with st.spinner("Generating optimization problem..."):
            data_gen = DataGenerator()
            
            if problem_type == "Generate Random":
                problem = data_gen.generate_problem_instance(
                    n_delivery_points=n_delivery_points,
                    n_vehicles=n_vehicles,
                    radius_km=city_radius
                )
            elif problem_type == "Real City":
                problem = data_gen.generate_real_city_problem(city)
                # Adjust for user parameters
                problem.delivery_points = problem.delivery_points[:n_delivery_points]
                problem.vehicles = problem.vehicles[:n_vehicles]
            
            problem.objectives = objectives
            st.session_state.problem_instance = problem
            st.session_state.optimization_results = None
            st.success("Problem generated successfully!")
    
    # Main content area
    if st.session_state.problem_instance is None:
        st.info("👈 Please configure and generate a problem instance using the sidebar.")
        
        # Show sample problem statistics
        st.subheader("Sample Problem Statistics")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Delivery Points", "20")
        with col2:
            st.metric("Vehicles", "3")
        with col3:
            st.metric("City Radius", "30 km")
        with col4:
            st.metric("Algorithms", "5")
        
        return
    
    # Display problem information
    problem = st.session_state.problem_instance
    
    st.subheader("Problem Overview")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Delivery Points", len(problem.delivery_points))
    with col2:
        st.metric("Vehicles", len(problem.vehicles))
    with col3:
        total_demand = sum(point.demand for point in problem.delivery_points)
        st.metric("Total Demand", f"{total_demand:.1f} kg")
    with col4:
        total_capacity = sum(vehicle.capacity for vehicle in problem.vehicles)
        st.metric("Fleet Capacity", f"{total_capacity:.1f} kg")
    
    # Problem details in expandable sections
    with st.expander("Vehicle Fleet Details"):
        vehicle_data = []
        for vehicle in problem.vehicles:
            vehicle_data.append({
                'Vehicle': vehicle.name,
                'Capacity (kg)': f"{vehicle.capacity:.1f}",
                'Fuel Efficiency (km/L)': f"{vehicle.fuel_efficiency:.1f}",
                'CO2 Factor (kg/L)': f"{vehicle.co2_emission_factor:.2f}",
                'Max Driving Time': str(vehicle.max_driving_time)
            })
        
        df_vehicles = pd.DataFrame(vehicle_data)
        st.dataframe(df_vehicles, use_container_width=True)
    
    with st.expander("Delivery Points Details"):
        delivery_data = []
        for point in problem.delivery_points:
            delivery_data.append({
                'Location': point.location.name,
                'Demand (kg)': f"{point.demand:.1f}",
                'Priority': point.priority,
                'Time Window': f"{point.time_window_start.strftime('%H:%M')} - {point.time_window_end.strftime('%H:%M')}",
                'Service Time (min)': int(point.service_time.total_seconds() / 60)
            })
        
        df_deliveries = pd.DataFrame(delivery_data)
        st.dataframe(df_deliveries, use_container_width=True)
    
    # Optimization button
    st.subheader("Run Optimization")
    
    if st.button("🚀 Optimize Routes", type="primary"):
        if not classical_algorithms and not quantum_algorithms:
            st.error("Please select at least one algorithm to run.")
            return
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        results = {}
        total_algorithms = len(classical_algorithms) + len(quantum_algorithms)
        current_algorithm = 0
        
        # Run classical algorithms
        if classical_algorithms:
            status_text.text("Initializing classical solver...")
            classical_solver = ClassicalVRPSolver(problem)
            
            for algorithm in classical_algorithms:
                current_algorithm += 1
                progress = current_algorithm / total_algorithms
                status_text.text(f"Running {algorithm}...")
                progress_bar.progress(progress)
                
                if algorithm == "Nearest Neighbor":
                    result = classical_solver.solve_nearest_neighbor()
                elif algorithm == "Clarke-Wright Savings":
                    result = classical_solver.solve_savings_algorithm()
                elif algorithm == "Genetic Algorithm":
                    result = classical_solver.solve_genetic_algorithm(generations=50)
                
                results[algorithm] = result
        
        # Run quantum-inspired algorithms
        if quantum_algorithms:
            status_text.text("Initializing quantum-inspired solver...")
            quantum_solver = QuantumInspiredVRPSolver(problem)
            
            for algorithm in quantum_algorithms:
                current_algorithm += 1
                progress = current_algorithm / total_algorithms
                status_text.text(f"Running {algorithm}...")
                progress_bar.progress(progress)
                
                if algorithm == "QAOA-Inspired":
                    result = quantum_solver.solve_qaoa_approximation()
                elif algorithm == "Quantum Annealing":
                    result = quantum_solver.solve_quantum_annealing_simulation()
                elif algorithm == "VQE Simulation":
                    result = quantum_solver.solve_variational_quantum_eigensolver()
                
                results[algorithm] = result
        
        # Apply constraint handling
        status_text.text("Applying constraints...")
        progress_bar.progress(0.9)
        
        constraint_handler = ConstraintHandler(problem)
        for result in results.values():
            result.routes = constraint_handler.optimize_with_constraints(result.routes)
            # Recalculate metrics after constraint handling
            result.total_distance = sum(route.total_distance for route in result.routes)
            result.total_fuel_consumption = sum(route.total_fuel_consumption for route in result.routes)
            result.total_co2_emissions = sum(route.total_co2_emissions for route in result.routes)
        
        progress_bar.progress(1.0)
        status_text.text("Optimization complete!")
        
        st.session_state.optimization_results = results
        time.sleep(1)
        st.rerun()
    
    # Display results
    if st.session_state.optimization_results:
        st.subheader("Optimization Results")
        
        results = st.session_state.optimization_results
        visualizer = RouteVisualizer()
        env_calculator = EnvironmentalCalculator()
        
        # Results summary
        st.subheader("Performance Summary")
        
        # Create summary table
        summary_data = []
        for name, result in results.items():
            summary_data.append({
                'Algorithm': name,
                'Total Distance (km)': f"{result.total_distance:.2f}",
                'CO2 Emissions (kg)': f"{result.total_co2_emissions:.2f}",
                'Fuel Consumption (L)': f"{result.total_fuel_consumption:.2f}",
                'Computation Time (s)': f"{result.computation_time:.3f}",
                'Routes': len(result.routes)
            })
        
        df_summary = pd.DataFrame(summary_data)
        st.dataframe(df_summary, use_container_width=True)
        
        # Best algorithm identification
        best_distance = min(results.values(), key=lambda x: x.total_distance)
        best_emissions = min(results.values(), key=lambda x: x.total_co2_emissions)
        best_time = min(results.values(), key=lambda x: x.computation_time)
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.success(f"🏆 Best Distance: {best_distance.algorithm_name}")
        with col2:
            st.success(f"🌱 Best Emissions: {best_emissions.algorithm_name}")
        with col3:
            st.success(f"⚡ Fastest: {best_time.algorithm_name}")
        
        # Visualization tabs
        tab1, tab2, tab3, tab4 = st.tabs(["Route Map", "Performance Metrics", "Environmental Impact", "Route Analysis"])
        
        with tab1:
            st.subheader("Interactive Route Map")
            
            # Algorithm selector for map
            map_algorithm = st.selectbox(
                "Select algorithm to visualize:",
                list(results.keys())
            )
            
            selected_result = results[map_algorithm]
            route_map = visualizer.create_route_map(
                selected_result.routes, 
                problem.depot
            )
            
            # Display map
            st.components.v1.html(route_map._repr_html_(), height=500)
            
            # Route details
            st.subheader(f"Route Details - {map_algorithm}")
            for i, route in enumerate(selected_result.routes):
                with st.expander(f"Route {i+1}: {route.vehicle.name}"):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("Distance", f"{route.total_distance:.2f} km")
                        st.metric("Deliveries", len(route.delivery_points))
                        st.metric("Vehicle Load", f"{sum(p.demand for p in route.delivery_points):.1f} kg")
                    with col2:
                        st.metric("CO2 Emissions", f"{route.total_co2_emissions:.2f} kg")
                        st.metric("Fuel Consumption", f"{route.total_fuel_consumption:.2f} L")
                        st.metric("Feasible", "✅" if route.feasible else "❌")
                    
                    if route.violation_reasons:
                        st.warning("Constraint Violations:")
                        for violation in route.violation_reasons:
                            st.write(f"• {violation}")
        
        with tab2:
            st.subheader("Performance Metrics Comparison")
            
            # Metrics charts
            metrics_fig = visualizer.create_metrics_dashboard(list(results.values()))
            st.plotly_chart(metrics_fig, use_container_width=True)
            
            # Efficiency analysis
            efficiency_fig = visualizer.create_route_efficiency_chart(
                list(results.values())[0].routes  # Use first result's routes
            )
            st.plotly_chart(efficiency_fig, use_container_width=True)
        
        with tab3:
            st.subheader("Environmental Impact Analysis")
            
            # Environmental comparison
            env_comparison = env_calculator.compare_environmental_impact(list(results.values()))
            
            # Environmental impact chart
            env_fig = visualizer.create_environmental_impact_chart(list(results.values()))
            st.plotly_chart(env_fig, use_container_width=True)
            
            # Environmental insights
            best_env_result = min(results.values(), key=lambda x: x.total_co2_emissions)
            suggestions = env_calculator.suggest_green_improvements(best_env_result)
            
            st.subheader("Green Logistics Recommendations")
            for suggestion in suggestions:
                st.write(f"💡 {suggestion}")
        
        with tab4:
            st.subheader("Detailed Route Analysis")
            
            # Vehicle utilization
            utilization_fig = visualizer.create_vehicle_utilization_chart(
                list(results.values())[0].routes
            )
            st.plotly_chart(utilization_fig, use_container_width=True)
            
            # Time window analysis
            time_window_fig = visualizer.create_time_window_analysis(
                list(results.values())[0].routes
            )
            st.plotly_chart(time_window_fig, use_container_width=True)
            
            # Constraint summary
            constraint_handler = ConstraintHandler(problem)
            constraint_summary = constraint_handler.get_constraint_summary(
                list(results.values())[0].routes
            )
            
            st.subheader("Constraint Compliance Summary")
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Feasible Routes", 
                         f"{constraint_summary['feasible_routes']}/{constraint_summary['total_routes']}")
            with col2:
                st.metric("Capacity Violations", constraint_summary['capacity_violations'])
            with col3:
                st.metric("Time Violations", constraint_summary['time_violations'])
            with col4:
                st.metric("Feasibility Rate", f"{constraint_summary['feasibility_rate']:.1%}")
