"""
Data generation utilities for testing and demonstration
"""

import numpy as np
import random
from datetime import datetime, timedelta
from typing import List, Tuple
import math

from models.fleet_models import Location, DeliveryPoint, Vehicle, OptimizationProblem

class DataGenerator:
    """Generate realistic test data for fleet optimization"""
    
    def __init__(self, seed: int = 42):
        random.seed(seed)
        np.random.seed(seed)
    
    def generate_city_locations(self, center_lat: float, center_lon: float, 
                               n_locations: int, radius_km: float = 50) -> List[Location]:
        """Generate random locations around a city center"""
        locations = []
        
        for i in range(n_locations):
            # Generate random distance and angle
            distance = np.random.uniform(0, radius_km)
            angle = np.random.uniform(0, 2 * math.pi)
            
            # Convert to lat/lon offset (approximate)
            lat_offset = distance * math.cos(angle) / 111.32  # 1 degree lat ≈ 111.32 km
            lon_offset = distance * math.sin(angle) / (111.32 * math.cos(math.radians(center_lat)))
            
            location = Location(
                id=f"loc_{i:03d}",
                name=f"Location {i+1}",
                latitude=center_lat + lat_offset,
                longitude=center_lon + lon_offset
            )
            locations.append(location)
        
        return locations
    
    def generate_delivery_points(self, locations: List[Location], 
                               n_points: int = None) -> List[DeliveryPoint]:
        """Generate delivery points with realistic constraints"""
        if n_points is None:
            n_points = len(locations)
        
        selected_locations = random.sample(locations, min(n_points, len(locations)))
        delivery_points = []
        
        base_time = datetime.now().replace(hour=9, minute=0, second=0, microsecond=0)
        
        for i, location in enumerate(selected_locations):
            # Generate realistic demand (packages/weight)
            demand = np.random.uniform(5, 50)  # 5-50 kg per delivery
            
            # Generate time windows
            window_start_hour = np.random.uniform(8, 16)  # 8 AM to 4 PM
            window_duration = np.random.uniform(2, 6)  # 2-6 hour windows
            
            time_window_start = base_time.replace(hour=int(window_start_hour))
            time_window_end = time_window_start + timedelta(hours=window_duration)
            
            # Service time (time to complete delivery)
            service_minutes = np.random.uniform(15, 45)  # 15-45 minutes
            service_time = timedelta(minutes=service_minutes)
            
            # Priority (1-5, higher is more important)
            priority = random.randint(1, 5)
            
            delivery_point = DeliveryPoint(
                location=location,
                demand=demand,
                time_window_start=time_window_start,
                time_window_end=time_window_end,
                service_time=service_time,
                priority=priority
            )
            delivery_points.append(delivery_point)
        
        return delivery_points
    
    def generate_vehicles(self, depot: Location, n_vehicles: int = 3) -> List[Vehicle]:
        """Generate fleet of vehicles with different characteristics"""
        vehicles = []
        
        vehicle_types = [
            {'type': 'truck', 'capacity': 1000, 'efficiency': 8, 'emission': 2.68},
            {'type': 'van', 'capacity': 500, 'efficiency': 12, 'emission': 2.31},
            {'type': 'car', 'capacity': 200, 'efficiency': 15, 'emission': 2.31},
        ]
        
        for i in range(n_vehicles):
            vehicle_type = vehicle_types[i % len(vehicle_types)]
            
            # Add some variation
            capacity_variation = np.random.uniform(0.8, 1.2)
            efficiency_variation = np.random.uniform(0.9, 1.1)
            
            vehicle = Vehicle(
                id=f"vehicle_{i:03d}",
                name=f"{vehicle_type['type'].title()} {i+1}",
                capacity=vehicle_type['capacity'] * capacity_variation,
                fuel_efficiency=vehicle_type['efficiency'] * efficiency_variation,
                co2_emission_factor=vehicle_type['emission'],
                max_driving_time=timedelta(hours=10),  # 10 hours max per day
                start_location=depot
            )
            vehicles.append(vehicle)
        
        return vehicles
    
    def generate_problem_instance(self, 
                                city_name: str = "Test City",
                                center_lat: float = 40.7128,
                                center_lon: float = -74.0060,
                                n_delivery_points: int = 20,
                                n_vehicles: int = 3,
                                radius_km: float = 30) -> OptimizationProblem:
        """Generate complete problem instance"""
        
        # Create depot
        depot = Location(
            id="depot",
            name=f"{city_name} Depot",
            latitude=center_lat,
            longitude=center_lon
        )
        
        # Generate locations and delivery points
        locations = self.generate_city_locations(
            center_lat, center_lon, n_delivery_points + 5, radius_km
        )
        delivery_points = self.generate_delivery_points(locations, n_delivery_points)
        
        # Generate vehicles
        vehicles = self.generate_vehicles(depot, n_vehicles)
        
        return OptimizationProblem(
            vehicles=vehicles,
            delivery_points=delivery_points,
            depot=depot
        )
    
    def generate_real_city_problem(self, city: str = "new_york") -> OptimizationProblem:
        """Generate problem based on real city coordinates"""
        
        # Real city coordinates
        city_coords = {
            "new_york": (40.7128, -74.0060),
            "los_angeles": (34.0522, -118.2437),
            "chicago": (41.8781, -87.6298),
            "houston": (29.7604, -95.3698),
            "phoenix": (33.4484, -112.0740),
            "philadelphia": (39.9526, -75.1652),
            "san_antonio": (29.4241, -98.4936),
            "san_diego": (32.7157, -117.1611),
            "dallas": (32.7767, -96.7970),
            "san_jose": (37.3382, -121.8863)
        }
        
        if city not in city_coords:
            city = "new_york"  # Default
        
        center_lat, center_lon = city_coords[city]
        
        return self.generate_problem_instance(
            city_name=city.replace("_", " ").title(),
            center_lat=center_lat,
            center_lon=center_lon,
            n_delivery_points=25,
            n_vehicles=4,
            radius_km=40
        )
    
    def generate_benchmark_problems(self) -> List[OptimizationProblem]:
        """Generate a set of benchmark problems for testing"""
        problems = []
        
        # Small problem
        problems.append(self.generate_problem_instance(
            city_name="Small City",
            n_delivery_points=10,
            n_vehicles=2,
            radius_km=20
        ))
        
        # Medium problem
        problems.append(self.generate_problem_instance(
            city_name="Medium City",
            n_delivery_points=25,
            n_vehicles=3,
            radius_km=35
        ))
        
        # Large problem
        problems.append(self.generate_problem_instance(
            city_name="Large City",
            n_delivery_points=50,
            n_vehicles=5,
            radius_km=50
        ))
        
        return problems
