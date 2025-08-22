"""
Environmental impact calculation utilities
"""

import numpy as np
from typing import List, Dict, Tuple
from models.fleet_models import Route, Vehicle, OptimizationResult

class EnvironmentalCalculator:
    """Calculate environmental impact metrics for fleet operations"""
    
    # Default emission factors (kg CO2 per liter of fuel)
    FUEL_EMISSION_FACTORS = {
        'diesel': 2.68,
        'gasoline': 2.31,
        'electric': 0.0,  # Assuming clean energy
        'hybrid': 1.5
    }
    
    # Default fuel efficiency by vehicle type (km per liter)
    DEFAULT_EFFICIENCY = {
        'truck': 8.0,
        'van': 12.0,
        'car': 15.0,
        'electric': 100.0  # km per kWh equivalent
    }
    
    def __init__(self):
        self.baseline_metrics = None
    
    def calculate_route_emissions(self, route: Route) -> Dict[str, float]:
        """Calculate environmental metrics for a single route"""
        if not route.delivery_points:
            return {
                'co2_emissions': 0.0,
                'fuel_consumption': 0.0,
                'energy_cost': 0.0,
                'environmental_score': 0.0
            }
        
        # Calculate fuel consumption
        fuel_consumption = route.total_distance / route.vehicle.fuel_efficiency
        
        # Calculate CO2 emissions
        co2_emissions = fuel_consumption * route.vehicle.co2_emission_factor
        
        # Calculate energy cost (approximate)
        energy_cost = self._calculate_energy_cost(fuel_consumption, route.vehicle)
        
        # Environmental score (lower is better)
        environmental_score = co2_emissions + (fuel_consumption * 0.5)
        
        return {
            'co2_emissions': co2_emissions,
            'fuel_consumption': fuel_consumption,
            'energy_cost': energy_cost,
            'environmental_score': environmental_score
        }
    
    def calculate_fleet_emissions(self, routes: List[Route]) -> Dict[str, float]:
        """Calculate environmental metrics for entire fleet"""
        total_metrics = {
            'co2_emissions': 0.0,
            'fuel_consumption': 0.0,
            'energy_cost': 0.0,
            'environmental_score': 0.0,
            'total_distance': 0.0
        }
        
        for route in routes:
            route_metrics = self.calculate_route_emissions(route)
            for key in total_metrics:
                if key in route_metrics:
                    total_metrics[key] += route_metrics[key]
                elif key == 'total_distance':
                    total_metrics[key] += route.total_distance
        
        # Calculate efficiency metrics
        total_metrics['emissions_per_km'] = (
            total_metrics['co2_emissions'] / total_metrics['total_distance'] 
            if total_metrics['total_distance'] > 0 else 0
        )
        
        total_metrics['fuel_efficiency'] = (
            total_metrics['total_distance'] / total_metrics['fuel_consumption']
            if total_metrics['fuel_consumption'] > 0 else 0
        )
        
        return total_metrics
    
    def compare_environmental_impact(self, 
                                   results: List[OptimizationResult]) -> Dict[str, Dict[str, float]]:
        """Compare environmental impact across different optimization results"""
        comparison = {}
        
        for result in results:
            fleet_metrics = self.calculate_fleet_emissions(result.routes)
            comparison[result.algorithm_name] = fleet_metrics
        
        # Calculate improvements relative to first algorithm (baseline)
        if results:
            baseline_name = results[0].algorithm_name
            baseline_metrics = comparison[baseline_name]
            
            for name, metrics in comparison.items():
                if name != baseline_name:
                    metrics['co2_reduction_percent'] = (
                        (baseline_metrics['co2_emissions'] - metrics['co2_emissions']) /
                        baseline_metrics['co2_emissions'] * 100
                        if baseline_metrics['co2_emissions'] > 0 else 0
                    )
                    
                    metrics['fuel_reduction_percent'] = (
                        (baseline_metrics['fuel_consumption'] - metrics['fuel_consumption']) /
                        baseline_metrics['fuel_consumption'] * 100
                        if baseline_metrics['fuel_consumption'] > 0 else 0
                    )
        
        return comparison
    
    def _calculate_energy_cost(self, fuel_consumption: float, vehicle: Vehicle) -> float:
        """Calculate energy cost based on fuel type and consumption"""
        # Default fuel prices per liter (in USD)
        fuel_prices = {
            'diesel': 1.2,
            'gasoline': 1.1,
            'electric': 0.3,  # per kWh equivalent
            'hybrid': 1.15
        }
        
        # Assume diesel for default calculation
        price_per_liter = fuel_prices.get('diesel', 1.2)
        return fuel_consumption * price_per_liter
    
    def generate_environmental_report(self, result: OptimizationResult) -> Dict[str, any]:
        """Generate comprehensive environmental impact report"""
        fleet_metrics = self.calculate_fleet_emissions(result.routes)
        
        # Calculate per-vehicle metrics
        vehicle_metrics = []
        for route in result.routes:
            route_metrics = self.calculate_route_emissions(route)
            vehicle_metrics.append({
                'vehicle_id': route.vehicle.id,
                'vehicle_name': route.vehicle.name,
                'distance': route.total_distance,
                'deliveries': len(route.delivery_points),
                **route_metrics
            })
        
        # Environmental insights
        insights = []
        
        if fleet_metrics['emissions_per_km'] > 0.5:
            insights.append("High CO2 emissions per km - consider more fuel-efficient vehicles")
        
        if fleet_metrics['fuel_efficiency'] < 10:
            insights.append("Low fuel efficiency - route optimization could reduce consumption")
        
        # Find most/least efficient routes
        if vehicle_metrics:
            most_efficient = min(vehicle_metrics, key=lambda x: x['environmental_score'])
            least_efficient = max(vehicle_metrics, key=lambda x: x['environmental_score'])
            
            insights.append(f"Most efficient route: {most_efficient['vehicle_name']}")
            insights.append(f"Least efficient route: {least_efficient['vehicle_name']}")
        
        return {
            'algorithm': result.algorithm_name,
            'fleet_metrics': fleet_metrics,
            'vehicle_metrics': vehicle_metrics,
            'insights': insights,
            'computation_time': result.computation_time
        }
    
    def calculate_carbon_offset_cost(self, co2_emissions: float) -> Dict[str, float]:
        """Calculate cost of carbon offsetting"""
        # Carbon offset prices (USD per ton CO2)
        offset_prices = {
            'forest_protection': 15.0,
            'renewable_energy': 25.0,
            'direct_air_capture': 150.0
        }
        
        co2_tons = co2_emissions / 1000  # Convert kg to tons
        
        return {
            method: co2_tons * price
            for method, price in offset_prices.items()
        }
    
    def suggest_green_improvements(self, result: OptimizationResult) -> List[str]:
        """Suggest improvements for reducing environmental impact"""
        suggestions = []
        fleet_metrics = self.calculate_fleet_emissions(result.routes)
        
        # Analyze metrics and provide suggestions
        if fleet_metrics['emissions_per_km'] > 0.4:
            suggestions.append("Consider switching to hybrid or electric vehicles")
        
        if fleet_metrics['fuel_efficiency'] < 12:
            suggestions.append("Optimize routes further to reduce total distance")
        
        # Check for underutilized vehicles
        avg_deliveries = np.mean([len(route.delivery_points) for route in result.routes])
        if avg_deliveries < 5:
            suggestions.append("Consider consolidating routes to better utilize vehicles")
        
        # Check for capacity utilization
        utilization_rates = []
        for route in result.routes:
            total_demand = sum(point.demand for point in route.delivery_points)
            utilization = total_demand / route.vehicle.capacity
            utilization_rates.append(utilization)
        
        avg_utilization = np.mean(utilization_rates) if utilization_rates else 0
        if avg_utilization < 0.7:
            suggestions.append("Improve vehicle capacity utilization through better load planning")
        
        if not suggestions:
            suggestions.append("Current routes are well-optimized for environmental impact")
        
        return suggestions
