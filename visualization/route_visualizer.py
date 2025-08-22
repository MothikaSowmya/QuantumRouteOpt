"""
Route visualization utilities using Folium and Plotly
"""

import folium
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from typing import List, Dict, Optional
import random

from models.fleet_models import Route, OptimizationResult, Location

class RouteVisualizer:
    """Visualize routes and optimization results"""
    
    def __init__(self):
        self.colors = [
            '#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FECA57',
            '#FF9FF3', '#54A0FF', '#5F27CD', '#00D2D3', '#FF9F43'
        ]
    
    def create_route_map(self, routes: List[Route], center_location: Optional[Location] = None) -> folium.Map:
        """Create interactive map with routes"""
        if not routes:
            return folium.Map(location=[40.7128, -74.0060], zoom_start=10)
        
        # Determine map center
        if center_location:
            map_center = [center_location.latitude, center_location.longitude]
        else:
            all_lats = []
            all_lons = []
            for route in routes:
                all_lats.append(route.vehicle.start_location.latitude)
                all_lons.append(route.vehicle.start_location.longitude)
                for point in route.delivery_points:
                    all_lats.append(point.location.latitude)
                    all_lons.append(point.location.longitude)
            
            map_center = [np.mean(all_lats), np.mean(all_lons)]
        
        # Create map
        route_map = folium.Map(location=map_center, zoom_start=11)
        
        # Add depot marker
        if routes:
            depot = routes[0].vehicle.start_location
            folium.Marker(
                [depot.latitude, depot.longitude],
                popup=f"<b>Depot</b><br>{depot.name}",
                tooltip="Depot",
                icon=folium.Icon(color='red', icon='home', prefix='fa')
            ).add_to(route_map)
        
        # Add routes
        for i, route in enumerate(routes):
            color = self.colors[i % len(self.colors)]
            
            # Route line
            route_coords = [[route.vehicle.start_location.latitude, route.vehicle.start_location.longitude]]
            for point in route.delivery_points:
                route_coords.append([point.location.latitude, point.location.longitude])
            route_coords.append([route.vehicle.end_location.latitude, route.vehicle.end_location.longitude])
            
            folium.PolyLine(
                route_coords,
                color=color,
                weight=3,
                opacity=0.8,
                popup=f"<b>{route.vehicle.name}</b><br>"
                      f"Distance: {route.total_distance:.1f} km<br>"
                      f"Deliveries: {len(route.delivery_points)}<br>"
                      f"CO2: {route.total_co2_emissions:.1f} kg"
            ).add_to(route_map)
            
            # Delivery point markers
            for j, point in enumerate(route.delivery_points):
                folium.CircleMarker(
                    [point.location.latitude, point.location.longitude],
                    radius=8,
                    popup=f"<b>{point.location.name}</b><br>"
                          f"Vehicle: {route.vehicle.name}<br>"
                          f"Demand: {point.demand:.1f}<br>"
                          f"Priority: {point.priority}<br>"
                          f"Time Window: {point.time_window_start.strftime('%H:%M')} - "
                          f"{point.time_window_end.strftime('%H:%M')}",
                    tooltip=f"Stop {j+1}: {point.location.name}",
                    color=color,
                    fillColor=color,
                    fillOpacity=0.7
                ).add_to(route_map)
        
        return route_map
    
    def create_metrics_dashboard(self, results: List[OptimizationResult]) -> go.Figure:
        """Create comprehensive metrics dashboard"""
        if not results:
            return go.Figure()
        
        # Prepare data
        algorithms = [result.algorithm_name for result in results]
        distances = [result.total_distance for result in results]
        emissions = [result.total_co2_emissions for result in results]
        computation_times = [result.computation_time for result in results]
        fuel_consumption = [result.total_fuel_consumption for result in results]
        
        # Create subplots
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=[
                'Total Distance (km)', 'CO2 Emissions (kg)', 
                'Computation Time (s)', 'Fuel Consumption (L)'
            ],
            specs=[[{"type": "bar"}, {"type": "bar"}],
                   [{"type": "bar"}, {"type": "bar"}]]
        )
        
        # Distance comparison
        fig.add_trace(
            go.Bar(x=algorithms, y=distances, name='Distance', marker_color='#FF6B6B'),
            row=1, col=1
        )
        
        # Emissions comparison
        fig.add_trace(
            go.Bar(x=algorithms, y=emissions, name='Emissions', marker_color='#4ECDC4'),
            row=1, col=2
        )
        
        # Computation time comparison
        fig.add_trace(
            go.Bar(x=algorithms, y=computation_times, name='Time', marker_color='#45B7D1'),
            row=2, col=1
        )
        
        # Fuel consumption comparison
        fig.add_trace(
            go.Bar(x=algorithms, y=fuel_consumption, name='Fuel', marker_color='#96CEB4'),
            row=2, col=2
        )
        
        fig.update_layout(
            height=600,
            showlegend=False,
            title_text="Algorithm Performance Comparison",
            title_x=0.5
        )
        
        return fig
    
    def create_route_efficiency_chart(self, routes: List[Route]) -> go.Figure:
        """Create route efficiency comparison chart"""
        if not routes:
            return go.Figure()
        
        # Prepare data
        vehicle_names = [route.vehicle.name for route in routes]
        distances = [route.total_distance for route in routes]
        deliveries = [len(route.delivery_points) for route in routes]
        emissions = [route.total_co2_emissions for route in routes]
        
        # Calculate efficiency metrics
        distance_per_delivery = [d/max(del_count, 1) for d, del_count in zip(distances, deliveries)]
        emissions_per_delivery = [e/max(del_count, 1) for e, del_count in zip(emissions, deliveries)]
        
        # Create subplot
        fig = make_subplots(
            rows=1, cols=2,
            subplot_titles=['Distance per Delivery', 'Emissions per Delivery']
        )
        
        # Distance efficiency
        fig.add_trace(
            go.Bar(
                x=vehicle_names, 
                y=distance_per_delivery, 
                name='Distance/Delivery',
                marker_color='#FF9F43'
            ),
            row=1, col=1
        )
        
        # Emissions efficiency
        fig.add_trace(
            go.Bar(
                x=vehicle_names, 
                y=emissions_per_delivery, 
                name='Emissions/Delivery',
                marker_color='#9C88FF'
            ),
            row=1, col=2
        )
        
        fig.update_layout(
            height=400,
            showlegend=False,
            title_text="Route Efficiency Analysis"
        )
        
        return fig
    
    def create_environmental_impact_chart(self, results: List[OptimizationResult]) -> go.Figure:
        """Create environmental impact visualization"""
        if not results:
            return go.Figure()
        
        algorithms = [result.algorithm_name for result in results]
        co2_emissions = [result.total_co2_emissions for result in results]
        fuel_consumption = [result.total_fuel_consumption for result in results]
        
        # Calculate improvement percentages (relative to first algorithm)
        if len(results) > 1:
            baseline_co2 = co2_emissions[0]
            baseline_fuel = fuel_consumption[0]
            
            co2_improvement = [(baseline_co2 - co2) / baseline_co2 * 100 for co2 in co2_emissions]
            fuel_improvement = [(baseline_fuel - fuel) / baseline_fuel * 100 for fuel in fuel_consumption]
        else:
            co2_improvement = [0]
            fuel_improvement = [0]
        
        fig = go.Figure()
        
        # CO2 emissions
        fig.add_trace(go.Bar(
            name='CO2 Emissions (kg)',
            x=algorithms,
            y=co2_emissions,
            yaxis='y',
            marker_color='#FF6B6B',
            opacity=0.7
        ))
        
        # Improvement percentages
        fig.add_trace(go.Scatter(
            name='CO2 Improvement (%)',
            x=algorithms,
            y=co2_improvement,
            yaxis='y2',
            mode='lines+markers',
            marker_color='#00D2D3',
            line=dict(width=3)
        ))
        
        fig.update_layout(
            title='Environmental Impact Comparison',
            xaxis_title='Algorithm',
            yaxis=dict(title='CO2 Emissions (kg)', side='left'),
            yaxis2=dict(title='Improvement (%)', side='right', overlaying='y'),
            height=500
        )
        
        return fig
    
    def create_vehicle_utilization_chart(self, routes: List[Route]) -> go.Figure:
        """Create vehicle utilization visualization"""
        if not routes:
            return go.Figure()
        
        vehicle_data = []
        for route in routes:
            total_demand = sum(point.demand for point in route.delivery_points)
            utilization = (total_demand / route.vehicle.capacity) * 100
            
            vehicle_data.append({
                'Vehicle': route.vehicle.name,
                'Utilization (%)': utilization,
                'Capacity': route.vehicle.capacity,
                'Load': total_demand,
                'Deliveries': len(route.delivery_points)
            })
        
        df = pd.DataFrame(vehicle_data)
        
        fig = px.bar(
            df, 
            x='Vehicle', 
            y='Utilization (%)',
            color='Utilization (%)',
            color_continuous_scale='RdYlGn_r',
            title='Vehicle Capacity Utilization',
            hover_data=['Capacity', 'Load', 'Deliveries']
        )
        
        # Add utilization target line
        fig.add_hline(y=80, line_dash="dash", line_color="red", 
                     annotation_text="Target Utilization (80%)")
        
        fig.update_layout(height=400)
        
        return fig
    
    def create_time_window_analysis(self, routes: List[Route]) -> go.Figure:
        """Create time window constraint analysis"""
        if not routes:
            return go.Figure()
        
        # Collect time window data
        delivery_data = []
        for route in routes:
            for i, point in enumerate(route.delivery_points):
                delivery_data.append({
                    'Vehicle': route.vehicle.name,
                    'Stop': i + 1,
                    'Location': point.location.name,
                    'Window Start': point.time_window_start.hour + point.time_window_start.minute/60,
                    'Window End': point.time_window_end.hour + point.time_window_end.minute/60,
                    'Window Duration': (point.time_window_end - point.time_window_start).total_seconds() / 3600
                })
        
        if not delivery_data:
            return go.Figure()
        
        df = pd.DataFrame(delivery_data)
        
        fig = px.scatter(
            df,
            x='Window Start',
            y='Window Duration',
            color='Vehicle',
            size='Stop',
            hover_data=['Location'],
            title='Delivery Time Windows Analysis'
        )
        
        fig.update_layout(
            xaxis_title='Window Start Time (Hour of Day)',
            yaxis_title='Window Duration (Hours)',
            height=400
        )
        
        return fig
