# Quantum Path Planning using QAOA

A complete Python implementation of quantum-inspired vehicle routing using the Quantum Approximate Optimization Algorithm (QAOA) for solving Traveling Salesman Problems (TSP).

## 🚀 Features

- **Quantum Algorithm**: QAOA implementation using Qiskit for TSP optimization
- **Classical Baselines**: Brute force, OR-Tools, and nearest neighbor algorithms for comparison
- **Multi-Objective Optimization**: Support for distance + CO₂ emissions minimization
- **Dual Backend Support**: Qiskit Aer simulator and optional IBM Quantum hardware
- **Rich Visualization**: Matplotlib plots showing routes, comparisons, and network graphs
- **Interactive Interface**: User-friendly command-line interface

## 📁 Project Structure

```
├── main.py              # Main entry point with interactive interface
├── demo.py              # Quick demonstration script
├── qubo_builder.py      # QUBO formulation for TSP
├── qaoa_solver.py       # QAOA implementation using Qiskit
├── classical_solver.py  # Classical TSP algorithms for comparison
├── visualize.py         # Route visualization and plotting
├── .env.example         # Environment variables template
└── README.md           # This file
```

## 🛠️ Quick Start

### 1. Run the Demo
```bash
python demo.py
```

### 2. Run the Full Interactive Version
```bash
python main.py
```

### 3. Configure IBM Quantum (Optional)
Create a `.env` file based on `.env.example`:
```bash
cp .env.example .env
# Edit .env and add your IBM Quantum token
```

## 🔬 How It Works

### QAOA Algorithm
1. **Problem Encoding**: TSP is formulated as a QUBO (Quadratic Unconstrained Binary Optimization) problem
2. **Quantum Circuit**: Parameterized quantum circuit with alternating problem and mixer Hamiltonians
3. **Classical Optimization**: COBYLA optimizer finds optimal QAOA parameters
4. **Solution Extraction**: Measurement results are decoded back to TSP routes

### Multi-Objective Optimization
The system can optimize for both:
- **Distance**: Traditional shortest path objective
- **CO₂ Emissions**: Environmental impact with configurable emission factors

## 📊 Example Output

```
🚀 Quantum Path Planning using QAOA
Solving Traveling Salesman Problem with Quantum Computing

🏙️  Problem: 6 cities
Cities: Depot, City_A, City_B, City_C, City_D, City_E

🔬 QUANTUM RESULT (QAOA):
   Route: Depot → City_E → City_D → City_C → City_B → City_A → Depot
   Total Distance: 15.23
   CO2 Emissions: 12.45 kg
   Execution Time: 2.847 seconds

💻 CLASSICAL RESULT:
   Route: Depot → City_A → City_B → City_C → City_D → City_E → Depot
   Total Distance: 15.67
   CO2 Emissions: 12.89 kg
   Execution Time: 0.003 seconds

📊 PERFORMANCE COMPARISON:
   Distance Difference: -2.8%
   CO2 Difference: -3.4%
   Time Comparison: 0.0x faster
```

## 🎯 Key Features

### Quantum Computing
- **QAOA Implementation**: 2-layer QAOA with parameterized quantum circuits
- **Backend Flexibility**: Aer simulator for development, IBM hardware for real quantum computing
- **Constraint Handling**: Penalty methods for TSP constraints in QUBO formulation

### Classical Benchmarks
- **Brute Force**: Optimal solution for small problems (≤8 cities)
- **OR-Tools**: Google's optimization toolkit for medium problems
- **Nearest Neighbor**: Fast heuristic for larger problems

### Visualization
- **Route Plots**: Visual comparison of quantum vs classical solutions
- **Metrics Charts**: Bar charts comparing distance, CO₂, and execution time
- **Network Graphs**: Graph theory visualization of solution paths
- **Distance Heatmap**: Color-coded distance matrix visualization

## ⚙️ Configuration

### Problem Size
- **Small**: 6-8 cities (optimal with brute force)
- **Medium**: 10-20 cities (OR-Tools recommended)
- **Large**: 20+ cities (heuristics only)

### QAOA Parameters
- **p_layers**: Number of QAOA layers (default: 2)
- **shots**: Quantum measurement shots (default: 1024)
- **optimizer**: Classical optimizer (COBYLA)

### Multi-Objective Weights
- **Distance Weight**: 0.0 - 1.0 (default: 0.7)
- **CO₂ Weight**: 1.0 - distance_weight (default: 0.3)

## 🔧 Advanced Usage

### Custom City Problems
Modify the `create_sample_problem()` function in `main.py` to define your own city coordinates and distance matrices.

### IBM Quantum Hardware
1. Get a token from [IBM Quantum](https://quantum-computing.ibm.com/)
2. Add to `.env` file: `IBM_QUANTUM_TOKEN=your_token_here`
3. Run with hardware backend when prompted

### Algorithm Comparison
Use `classical_solver.solve_all_methods()` to compare all available classical algorithms.

## 📈 Performance Notes

- **Quantum Advantage**: Most apparent for medium-sized problems (10-15 cities)
- **Scalability**: QAOA scales exponentially with problem size
- **Noise Impact**: Real quantum hardware may produce suboptimal results due to noise
- **Optimization Time**: Classical optimization of QAOA parameters dominates runtime

## 🤝 Contributing

Feel free to extend this project with:
- Additional quantum algorithms (VQE, Quantum Annealing)
- More sophisticated constraint handling
- Alternative TSP formulations
- Enhanced visualization features

## 📚 References

- [Quantum Approximate Optimization Algorithm](https://arxiv.org/abs/1411.4028)
- [QUBO Formulations for TSP](https://arxiv.org/abs/1302.5843)
- [Qiskit Documentation](https://qiskit.org/documentation/)

---

🌟 **Happy Quantum Computing!** 🌟