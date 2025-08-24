"""
Route Visualization
Creates plots and visualizations for TSP solutions
"""

import matplotlib.pyplot as plt
import numpy as np
import networkx as nx

class RouteVisualizer:
    """Visualize TSP routes and compare quantum vs classical solutions"""
    
    def __init__(self, cities, city_names):
        """
        Initialize visualizer
        
        Args:
            cities: Dictionary of city name -> (x, y) coordinates
            city_names: List of city names in order
        """
        self.cities = cities
        self.city_names = city_names
        self.city_coords = [cities[name] for name in city_names]
        
        # Set up matplotlib style
        plt.style.use('default')
        plt.rcParams['figure.figsize'] = (15, 10)
        plt.rcParams['font.size'] = 10
    
    def plot_comparison(self, quantum_route, classical_route, 
                       quantum_distance, classical_distance,
                       quantum_co2=0, classical_co2=0):
        """
        Plot comparison between quantum and classical solutions
        
        Args:
            quantum_route: List of city indices for quantum solution
            classical_route: List of city indices for classical solution
            quantum_distance: Total distance of quantum route
            classical_distance: Total distance of classical route
            quantum_co2: CO2 emissions of quantum route
            classical_co2: CO2 emissions of classical route
        """
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
        
        # Plot quantum solution
        self._plot_route(ax1, quantum_route, 'Quantum QAOA Solution', 
                        color='red', distance=quantum_distance, co2=quantum_co2)
        
        # Plot classical solution  
        self._plot_route(ax2, classical_route, 'Classical Solution',
                        color='blue', distance=classical_distance, co2=classical_co2)
        
        # Plot comparison metrics
        self._plot_metrics_comparison(ax3, quantum_distance, classical_distance,
                                    quantum_co2, classical_co2)
        
        # Plot network graph
        self._plot_network_graph(ax4, quantum_route, classical_route)
        
        plt.tight_layout()
        plt.savefig('tsp_comparison.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        print("📊 Visualization saved as 'tsp_comparison.png'")
    
    def _plot_route(self, ax, route, title, color, distance, co2=0):
        """Plot a single route"""
        if not route:
            ax.text(0.5, 0.5, 'No valid route found', 
                   transform=ax.transAxes, ha='center', va='center')
            ax.set_title(title)
            return
        
        # Extract coordinates
        x_coords = [self.city_coords[i][0] for i in route]
        y_coords = [self.city_coords[i][1] for i in route]
        
        # Plot cities
        ax.scatter(x_coords[:-1], y_coords[:-1], c='lightblue', s=200, zorder=3)
        ax.scatter(x_coords[0], y_coords[0], c='green', s=300, marker='s', 
                  zorder=4, label='Depot')
        
        # Plot route
        ax.plot(x_coords, y_coords, color=color, linewidth=2, alpha=0.7, zorder=1)
        ax.plot(x_coords, y_coords, 'o', color=color, markersize=8, zorder=2)
        
        # Add city labels
        for i, city_idx in enumerate(route[:-1]):
            city_name = self.city_names[city_idx]
            ax.annotate(f'{i}: {city_name}', 
                       (x_coords[i], y_coords[i]), 
                       xytext=(5, 5), textcoords='offset points',
                       fontsize=8, ha='left')
        
        # Add arrows to show direction
        for i in range(len(x_coords) - 1):
            dx = x_coords[i + 1] - x_coords[i]
            dy = y_coords[i + 1] - y_coords[i]
            ax.arrow(x_coords[i] + 0.1 * dx, y_coords[i] + 0.1 * dy,
                    0.3 * dx, 0.3 * dy, head_width=0.1, head_length=0.1,
                    fc=color, ec=color, alpha=0.6)
        
        # Set title with metrics
        title_text = f'{title}\nDistance: {distance:.2f}'
        if co2 > 0:
            title_text += f', CO₂: {co2:.2f} kg'
        ax.set_title(title_text, fontsize=12, fontweight='bold')
        
        # Format axes
        ax.grid(True, alpha=0.3)
        ax.set_xlabel('X Coordinate')
        ax.set_ylabel('Y Coordinate')
        ax.legend()
        
        # Set equal aspect ratio
        ax.set_aspect('equal', adjustable='box')
    
    def _plot_metrics_comparison(self, ax, quantum_dist, classical_dist, 
                               quantum_co2, classical_co2):
        """Plot metrics comparison bar chart"""
        categories = ['Distance']
        quantum_values = [quantum_dist]
        classical_values = [classical_dist]
        
        if quantum_co2 > 0 or classical_co2 > 0:
            categories.append('CO₂ Emissions')
            quantum_values.append(quantum_co2)
            classical_values.append(classical_co2)
        
        x = np.arange(len(categories))
        width = 0.35
        
        bars1 = ax.bar(x - width/2, quantum_values, width, label='Quantum QAOA', 
                      color='red', alpha=0.7)
        bars2 = ax.bar(x + width/2, classical_values, width, label='Classical', 
                      color='blue', alpha=0.7)
        
        # Add value labels on bars
        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                ax.annotate(f'{height:.2f}',
                           xy=(bar.get_x() + bar.get_width() / 2, height),
                           xytext=(0, 3),
                           textcoords="offset points",
                           ha='center', va='bottom', fontsize=9)
        
        ax.set_xlabel('Metrics')
        ax.set_ylabel('Value')
        ax.set_title('Performance Comparison', fontsize=12, fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels(categories)
        ax.legend()
        ax.grid(True, alpha=0.3, axis='y')
        
        # Calculate and show percentage difference
        dist_diff = ((quantum_dist - classical_dist) / classical_dist) * 100
        ax.text(0.02, 0.98, f'Distance difference: {dist_diff:+.1f}%',
               transform=ax.transAxes, va='top', ha='left',
               bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
    
    def _plot_network_graph(self, ax, quantum_route, classical_route):
        """Plot network graph showing both routes"""
        G = nx.Graph()
        
        # Add nodes
        for i, name in enumerate(self.city_names):
            G.add_node(i, name=name)
        
        # Add edges from both routes
        quantum_edges = [(quantum_route[i], quantum_route[i + 1]) 
                        for i in range(len(quantum_route) - 1)]
        classical_edges = [(classical_route[i], classical_route[i + 1]) 
                          for i in range(len(classical_route) - 1)]
        
        # Create position layout
        pos = {i: coord for i, coord in enumerate(self.city_coords)}
        
        # Draw nodes
        nx.draw_networkx_nodes(G, pos, ax=ax, node_color='lightblue', 
                              node_size=500, alpha=0.8)
        nx.draw_networkx_nodes(G, pos, ax=ax, nodelist=[0], node_color='green', 
                              node_size=700, alpha=0.8)
        
        # Draw edges
        nx.draw_networkx_edges(G, pos, ax=ax, edgelist=quantum_edges, 
                              edge_color='red', width=2, alpha=0.7, 
                              style='solid', label='Quantum')
        nx.draw_networkx_edges(G, pos, ax=ax, edgelist=classical_edges, 
                              edge_color='blue', width=2, alpha=0.7, 
                              style='dashed', label='Classical')
        
        # Add labels
        labels = {i: f'{i}' for i in range(len(self.city_names))}
        nx.draw_networkx_labels(G, pos, ax=ax, labels=labels, font_size=8)
        
        ax.set_title('Route Comparison\n(Red=Quantum, Blue=Classical)', 
                    fontsize=12, fontweight='bold')
        ax.set_aspect('equal')
        ax.grid(True, alpha=0.3)
        
        # Add legend
        red_line = plt.Line2D([0], [0], color='red', linewidth=2, label='Quantum Route')
        blue_line = plt.Line2D([0], [0], color='blue', linewidth=2, 
                              linestyle='--', label='Classical Route')
        ax.legend(handles=[red_line, blue_line], loc='upper right')
    
    def plot_single_route(self, route, title, distance, co2=0, save_name=None):
        """Plot a single route"""
        fig, ax = plt.subplots(1, 1, figsize=(10, 8))
        
        self._plot_route(ax, route, title, 'green', distance, co2)
        
        plt.tight_layout()
        
        if save_name:
            plt.savefig(save_name, dpi=300, bbox_inches='tight')
            print(f"📊 Plot saved as '{save_name}'")
        
        plt.show()
    
    def create_distance_heatmap(self, distance_matrix):
        """Create a heatmap of the distance matrix"""
        fig, ax = plt.subplots(1, 1, figsize=(8, 6))
        
        im = ax.imshow(distance_matrix, cmap='viridis', interpolation='nearest')
        
        # Add colorbar
        cbar = plt.colorbar(im, ax=ax)
        cbar.set_label('Distance', rotation=270, labelpad=20)
        
        # Add city labels
        ax.set_xticks(range(len(self.city_names)))
        ax.set_yticks(range(len(self.city_names)))
        ax.set_xticklabels(self.city_names, rotation=45, ha='right')
        ax.set_yticklabels(self.city_names)
        
        # Add distance values
        for i in range(len(self.city_names)):
            for j in range(len(self.city_names)):
                text = ax.text(j, i, f'{distance_matrix[i, j]:.1f}',
                             ha="center", va="center", color="white", fontsize=8)
        
        ax.set_title('Distance Matrix Heatmap', fontsize=12, fontweight='bold')
        plt.tight_layout()
        plt.savefig('distance_heatmap.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        print("📊 Distance heatmap saved as 'distance_heatmap.png'")