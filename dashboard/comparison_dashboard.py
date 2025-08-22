"""
Algorithm comparison dashboard
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

from models.fleet_models import OptimizationProblem
from optimization.classical_solver import ClassicalVRPSolver
from optimization.quantum_solver import QuantumInspiredVRPSolver
from utils.environmental_calculator import EnvironmentalCalculator
from utils.data_generator import DataGenerator

def comparison_dashboard():
    """Dashboard for comparing algorithm performance across different problem sizes"""
    
    st.header("🔬 Algorithm Performance Comparison")
    
    # Initialize session state
    if 'benchmark_results' not in st.session_state:
        st.session_state.benchmark_results = None
    
    # Configuration section
    st.subheader("Benchmark Configuration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Problem Sizes**")
        small_problem = st.checkbox("Small (10 points, 2 vehicles)", value=True)
        medium_problem = st.checkbox("Medium (25 points, 3 vehicles)", value=True)
        large_problem = st.checkbox("Large (50 points, 5 vehicles)", value=False)
    
    with col2:
        st.write("**Algorithms to Compare**")
        compare_classical = st.checkbox("Classical Algorithms", value=True)
        compare_quantum = st.checkbox("Quantum-Inspired Algorithms", value=True)
        
        if compare_classical:
            st.caption("• Nearest Neighbor\n• Clarke-Wright Savings\n• Genetic Algorithm")
        if compare_quantum:
            st.caption("• QAOA-Inspired\n• Quantum Annealing\n• VQE Simulation")
    
    # Performance metrics to analyze
    st.subheader("Analysis Metrics")
    analysis_metrics = st.multiselect(
        "Select metrics to analyze:",
        [
            "Solution Quality (Distance)",
            "Environmental Impact (CO2)",
            "Computation Time",
            "Scalability",
            "Constraint Compliance"
        ],
        default=["Solution Quality (Distance)", "Environmental Impact (CO2)", "Computation Time"]
    )
    
    # Run benchmark button
    if st.button("🚀 Run Benchmark Analysis", type="primary"):
        if not any([small_problem, medium_problem, large_problem]):
            st.error("Please select at least one problem size.")
            return
        
        if not compare_classical and not compare_quantum:
            st.error("Please select at least one algorithm type.")
            return
        
        # Generate benchmark problems
        data_gen = DataGenerator()
        problems = []
        problem_names = []
        
        if small_problem:
            problems.append(data_gen.generate_problem_instance(
                city_name="Small City", n_delivery_points=10, n_vehicles=2, radius_km=20
            ))
            problem_names.append("Small (10/2)")
        
        if medium_problem:
            problems.append(data_gen.generate_problem_instance(
                city_name="Medium City", n_delivery_points=25, n_vehicles=3, radius_km=35
            ))
            problem_names.append("Medium (25/3)")
        
        if large_problem:
            problems.append(data_gen.generate_problem_instance(
                city_name="Large City", n_delivery_points=50, n_vehicles=5, radius_km=50
            ))
            problem_names.append("Large (50/5)")
        
        # Run algorithms on each problem
        all_results = {}
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        total_runs = len(problems) * (3 if compare_classical else 0) + len(problems) * (3 if compare_quantum else 0)
        current_run = 0
        
        for i, (problem, problem_name) in enumerate(zip(problems, problem_names)):
            problem_results = {}
            
            # Classical algorithms
            if compare_classical:
                status_text.text(f"Running classical algorithms on {problem_name}...")
                classical_solver = ClassicalVRPSolver(problem)
                
                # Nearest Neighbor
                current_run += 1
                progress_bar.progress(current_run / total_runs)
                result = classical_solver.solve_nearest_neighbor()
                problem_results[f"Nearest Neighbor"] = result
                
                # Clarke-Wright Savings
                current_run += 1
                progress_bar.progress(current_run / total_runs)
                result = classical_solver.solve_savings_algorithm()
                problem_results[f"Clarke-Wright"] = result
                
                # Genetic Algorithm (reduced generations for speed)
                current_run += 1
                progress_bar.progress(current_run / total_runs)
                result = classical_solver.solve_genetic_algorithm(generations=30)
                problem_results[f"Genetic Algorithm"] = result
            
            # Quantum-inspired algorithms
            if compare_quantum:
                status_text.text(f"Running quantum algorithms on {problem_name}...")
                quantum_solver = QuantumInspiredVRPSolver(problem)
                
                # QAOA-Inspired
                current_run += 1
                progress_bar.progress(current_run / total_runs)
                result = quantum_solver.solve_qaoa_approximation()
                problem_results[f"QAOA-Inspired"] = result
                
                # Quantum Annealing
                current_run += 1
                progress_bar.progress(current_run / total_runs)
                result = quantum_solver.solve_quantum_annealing_simulation()
                problem_results[f"Quantum Annealing"] = result
                
                # VQE Simulation
                current_run += 1
                progress_bar.progress(current_run / total_runs)
                result = quantum_solver.solve_variational_quantum_eigensolver()
                problem_results[f"VQE Simulation"] = result
            
            all_results[problem_name] = problem_results
        
        progress_bar.progress(1.0)
        status_text.text("Benchmark analysis complete!")
        
        st.session_state.benchmark_results = all_results
        st.rerun()
    
    # Display results
    if st.session_state.benchmark_results:
        st.success("Benchmark analysis completed!")
        
        results = st.session_state.benchmark_results
        
        # Create analysis tabs
        tabs = st.tabs([
            "Overview", 
            "Solution Quality", 
            "Performance Analysis", 
            "Environmental Impact",
            "Scalability Study",
            "Detailed Results"
        ])
        
        with tabs[0]:  # Overview
            st.subheader("Benchmark Overview")
            
            # Summary statistics
            total_problems = len(results)
            total_algorithms = len(next(iter(results.values()))) if results else 0
            total_runs = total_problems * total_algorithms
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Problem Instances", total_problems)
            with col2:
                st.metric("Algorithms Tested", total_algorithms)
            with col3:
                st.metric("Total Runs", total_runs)
            
            # Best performers summary
            if results:
                st.subheader("Best Performers by Metric")
                
                # Find best performers
                best_distance = {}
                best_emissions = {}
                best_time = {}
                
                for problem_name, problem_results in results.items():
                    best_dist_alg = min(problem_results.keys(), 
                                      key=lambda x: problem_results[x].total_distance)
                    best_distance[problem_name] = best_dist_alg
                    
                    best_em_alg = min(problem_results.keys(), 
                                    key=lambda x: problem_results[x].total_co2_emissions)
                    best_emissions[problem_name] = best_em_alg
                    
                    best_time_alg = min(problem_results.keys(), 
                                      key=lambda x: problem_results[x].computation_time)
                    best_time[problem_name] = best_time_alg
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.write("**Best Distance:**")
                    for problem, algorithm in best_distance.items():
                        st.write(f"• {problem}: {algorithm}")
                
                with col2:
                    st.write("**Best Emissions:**")
                    for problem, algorithm in best_emissions.items():
                        st.write(f"• {problem}: {algorithm}")
                
                with col3:
                    st.write("**Fastest:**")
                    for problem, algorithm in best_time.items():
                        st.write(f"• {problem}: {algorithm}")
        
        with tabs[1]:  # Solution Quality
            st.subheader("Solution Quality Comparison")
            
            # Create distance comparison chart
            distance_data = []
            emissions_data = []
            
            for problem_name, problem_results in results.items():
                for algorithm, result in problem_results.items():
                    distance_data.append({
                        'Problem': problem_name,
                        'Algorithm': algorithm,
                        'Distance': result.total_distance,
                        'Type': 'Classical' if algorithm in ['Nearest Neighbor', 'Clarke-Wright', 'Genetic Algorithm'] else 'Quantum'
                    })
                    emissions_data.append({
                        'Problem': problem_name,
                        'Algorithm': algorithm,
                        'Emissions': result.total_co2_emissions,
                        'Type': 'Classical' if algorithm in ['Nearest Neighbor', 'Clarke-Wright', 'Genetic Algorithm'] else 'Quantum'
                    })
            
            # Distance comparison
            df_distance = pd.DataFrame(distance_data)
            fig_distance = px.bar(
                df_distance, 
                x='Problem', 
                y='Distance', 
                color='Algorithm',
                barmode='group',
                title='Total Distance by Problem Size and Algorithm'
            )
            st.plotly_chart(fig_distance, use_container_width=True)
            
            # Emissions comparison
            df_emissions = pd.DataFrame(emissions_data)
            fig_emissions = px.bar(
                df_emissions, 
                x='Problem', 
                y='Emissions', 
                color='Algorithm',
                barmode='group',
                title='CO2 Emissions by Problem Size and Algorithm'
            )
            st.plotly_chart(fig_emissions, use_container_width=True)
        
        with tabs[2]:  # Performance Analysis
            st.subheader("Computation Time Analysis")
            
            # Computation time comparison
            time_data = []
            for problem_name, problem_results in results.items():
                for algorithm, result in problem_results.items():
                    time_data.append({
                        'Problem': problem_name,
                        'Algorithm': algorithm,
                        'Time': result.computation_time,
                        'Type': 'Classical' if algorithm in ['Nearest Neighbor', 'Clarke-Wright', 'Genetic Algorithm'] else 'Quantum'
                    })
            
            df_time = pd.DataFrame(time_data)
            
            # Time comparison chart
            fig_time = px.bar(
                df_time, 
                x='Problem', 
                y='Time', 
                color='Algorithm',
                barmode='group',
                title='Computation Time by Problem Size and Algorithm',
                labels={'Time': 'Computation Time (seconds)'}
            )
            st.plotly_chart(fig_time, use_container_width=True)
            
            # Performance efficiency (solution quality vs time)
            efficiency_data = []
            for problem_name, problem_results in results.items():
                for algorithm, result in problem_results.items():
                    efficiency = result.total_distance / max(result.computation_time, 0.001)  # Avoid division by zero
                    efficiency_data.append({
                        'Problem': problem_name,
                        'Algorithm': algorithm,
                        'Efficiency': efficiency,
                        'Distance': result.total_distance,
                        'Time': result.computation_time
                    })
            
            df_efficiency = pd.DataFrame(efficiency_data)
            fig_efficiency = px.scatter(
                df_efficiency,
                x='Time',
                y='Distance',
                color='Algorithm',
                size='Efficiency',
                title='Solution Quality vs Computation Time (Bubble size = Efficiency)',
                labels={'Time': 'Computation Time (seconds)', 'Distance': 'Total Distance (km)'}
            )
            st.plotly_chart(fig_efficiency, use_container_width=True)
        
        with tabs[3]:  # Environmental Impact
            st.subheader("Environmental Impact Analysis")
            
            env_calculator = EnvironmentalCalculator()
            
            # Environmental comparison across problems
            env_summary = []
            for problem_name, problem_results in results.items():
                for algorithm, result in problem_results.items():
                    env_summary.append({
                        'Problem': problem_name,
                        'Algorithm': algorithm,
                        'CO2 Emissions (kg)': result.total_co2_emissions,
                        'Fuel Consumption (L)': result.total_fuel_consumption,
                        'Distance (km)': result.total_distance,
                        'Emissions per km': result.total_co2_emissions / max(result.total_distance, 0.1)
                    })
            
            df_env = pd.DataFrame(env_summary)
            
            # Emissions intensity comparison
            fig_intensity = px.bar(
                df_env,
                x='Problem',
                y='Emissions per km',
                color='Algorithm',
                barmode='group',
                title='CO2 Emissions Intensity (kg/km) by Algorithm'
            )
            st.plotly_chart(fig_intensity, use_container_width=True)
            
            # Environmental ranking
            st.subheader("Environmental Performance Ranking")
            
            for problem_name in df_env['Problem'].unique():
                problem_data = df_env[df_env['Problem'] == problem_name].copy()
                problem_data = problem_data.sort_values('CO2 Emissions (kg)')
                
                st.write(f"**{problem_name}:**")
                for i, (_, row) in enumerate(problem_data.iterrows()):
                    emoji = "🥇" if i == 0 else "🥈" if i == 1 else "🥉" if i == 2 else "📊"
                    st.write(f"{emoji} {row['Algorithm']}: {row['CO2 Emissions (kg)']:.2f} kg CO2")
        
        with tabs[4]:  # Scalability Study
            st.subheader("Algorithm Scalability Analysis")
            
            # Scalability metrics
            scalability_data = []
            problem_sizes = []
            
            for problem_name, problem_results in results.items():
                # Extract problem size info
                if "10/2" in problem_name:
                    size = 10
                elif "25/3" in problem_name:
                    size = 25
                elif "50/5" in problem_name:
                    size = 50
                else:
                    size = 20  # default
                
                problem_sizes.append(size)
                
                for algorithm, result in problem_results.items():
                    scalability_data.append({
                        'Problem Size': size,
                        'Algorithm': algorithm,
                        'Computation Time': result.computation_time,
                        'Distance': result.total_distance,
                        'Time per Point': result.computation_time / size
                    })
            
            df_scalability = pd.DataFrame(scalability_data)
            
            # Time complexity visualization
            fig_scalability = px.scatter(
                df_scalability,
                x='Problem Size',
                y='Computation Time',
                color='Algorithm',
                trendline='ols',
                title='Algorithm Scalability: Computation Time vs Problem Size'
            )
            st.plotly_chart(fig_scalability, use_container_width=True)
            
            # Time per point analysis
            fig_efficiency_scale = px.bar(
                df_scalability,
                x='Problem Size',
                y='Time per Point',
                color='Algorithm',
                barmode='group',
                title='Computation Efficiency: Time per Delivery Point'
            )
            st.plotly_chart(fig_efficiency_scale, use_container_width=True)
        
        with tabs[5]:  # Detailed Results
            st.subheader("Detailed Results")
            
            # Detailed results table
            detailed_results = []
            for problem_name, problem_results in results.items():
                for algorithm, result in problem_results.items():
                    detailed_results.append({
                        'Problem': problem_name,
                        'Algorithm': algorithm,
                        'Distance (km)': f"{result.total_distance:.2f}",
                        'CO2 Emissions (kg)': f"{result.total_co2_emissions:.2f}",
                        'Fuel (L)': f"{result.total_fuel_consumption:.2f}",
                        'Time (s)': f"{result.computation_time:.3f}",
                        'Routes': len(result.routes),
                        'Avg Distance/Route': f"{result.total_distance/max(len(result.routes), 1):.2f}"
                    })
            
            df_detailed = pd.DataFrame(detailed_results)
            
            # Filter options
            col1, col2 = st.columns(2)
            with col1:
                selected_problems = st.multiselect(
                    "Filter by Problem:",
                    options=df_detailed['Problem'].unique(),
                    default=df_detailed['Problem'].unique()
                )
            with col2:
                selected_algorithms = st.multiselect(
                    "Filter by Algorithm:",
                    options=df_detailed['Algorithm'].unique(),
                    default=df_detailed['Algorithm'].unique()
                )
            
            # Apply filters
            filtered_df = df_detailed[
                (df_detailed['Problem'].isin(selected_problems)) & 
                (df_detailed['Algorithm'].isin(selected_algorithms))
            ]
            
            st.dataframe(filtered_df, use_container_width=True)
            
            # Export results
            if st.button("📥 Export Results to CSV"):
                csv = filtered_df.to_csv(index=False)
                st.download_button(
                    label="Download CSV",
                    data=csv,
                    file_name="benchmark_results.csv",
                    mime="text/csv"
                )
