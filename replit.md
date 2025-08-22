# Quantum-Inspired Fleet Optimization System

## Overview

The Quantum-Inspired Fleet Optimization System is a sophisticated logistics optimization platform that combines classical and quantum-inspired algorithms to solve Vehicle Routing Problems (VRP). The system provides an interactive Streamlit-based dashboard for fleet managers to optimize delivery routes considering multiple objectives like distance minimization, fuel efficiency, and environmental impact. It demonstrates the potential of quantum computing approaches in logistics by comparing quantum-inspired algorithms (QAOA, Quantum Annealing, VQE simulation) against classical methods (Nearest Neighbor, Clarke-Wright Savings, Genetic Algorithm).

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit web application with interactive dashboards
- **User Interface**: Two main dashboard components - main optimization dashboard and algorithm comparison dashboard
- **Visualization**: Integrated Plotly for charts/graphs and Folium for interactive route mapping
- **Styling**: Custom CSS for enhanced visual presentation with metric cards and responsive layouts

### Backend Architecture
- **Core Logic**: Object-oriented design with separate modules for different optimization algorithms
- **Classical Solvers**: Implements traditional VRP algorithms including Nearest Neighbor, Clarke-Wright Savings, and Genetic Algorithm
- **Quantum-Inspired Solvers**: Simulates quantum algorithms like QAOA, Quantum Annealing, and VQE for route optimization
- **Constraint Handling**: Dedicated constraint validation system for capacity, time windows, and driving time limits
- **Data Models**: Structured dataclasses for Location, DeliveryPoint, Vehicle, Route, and OptimizationProblem

### Data Management
- **In-Memory Processing**: Uses session state for maintaining optimization results and problem instances
- **Data Generation**: Built-in utilities for generating realistic test scenarios with configurable city locations and delivery points
- **Configuration Management**: Centralized settings for algorithm parameters, vehicle specifications, and environmental factors

### Algorithm Integration
- **Qiskit Integration**: Utilizes IBM's Qiskit framework for quantum circuit simulation and QAOA implementation
- **Classical Optimization**: Leverages SciPy for mathematical optimization and NetworkX for graph-based algorithms
- **Performance Benchmarking**: Comprehensive comparison framework for evaluating algorithm performance across different problem sizes

### Environmental Impact Analysis
- **Carbon Footprint Calculation**: Integrated environmental calculator for CO2 emissions and fuel consumption analysis
- **Multi-Objective Optimization**: Balances distance, fuel efficiency, and environmental impact in route planning
- **Sustainability Metrics**: Provides detailed environmental scoring for route comparison

## External Dependencies

### Quantum Computing Framework
- **Qiskit**: IBM's quantum computing SDK for quantum algorithm simulation and QAOA implementation
- **Qiskit Algorithms**: Provides quantum optimization algorithms and classical optimizers like COBYLA

### Scientific Computing
- **NumPy**: Numerical computations and matrix operations for distance calculations
- **SciPy**: Mathematical optimization functions for classical algorithm implementations
- **NetworkX**: Graph theory operations for route network analysis

### Web Framework
- **Streamlit**: Primary web application framework for interactive dashboards and user interface

### Visualization Libraries
- **Plotly**: Interactive plotting for performance charts, metrics visualization, and algorithm comparison graphs
- **Folium**: Interactive map visualization for route display and geographic data presentation

### Data Processing
- **Pandas**: Data manipulation and analysis for results processing and benchmarking

### Geographic Calculations
- **Haversine Distance**: Implemented for calculating real-world distances between geographic coordinates

### Development Dependencies
- **Random/NumPy Random**: Seed-controlled random data generation for consistent testing scenarios
- **DateTime**: Time-based constraints and scheduling calculations
- **Typing**: Type hints for code clarity and maintainability