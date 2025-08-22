"""
Data models for fleet optimization system
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple
import numpy as np
from datetime import datetime, timedelta

@dataclass
class Location:
    """Represents a geographic location"""
    id: str
    name: str
    latitude: float
    longitude: float
    
    def distance_to(self, other: 'Location') -> float:
        """Calculate Haversine distance to another location in kilometers"""
        R = 6371  # Earth's radius in kilometers
        
        lat1_rad = np.radians(self.latitude)
        lon1_rad = np.radians(self.longitude)
        lat2_rad = np.radians(other.latitude)
        lon2_rad = np.radians(other.longitude)
        
        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad
        
        a = np.sin(dlat/2)**2 + np.cos(lat1_rad) * np.cos(lat2_rad) * np.sin(dlon/2)**2
        c = 2 * np.arcsin(np.sqrt(a))
        
        return R * c

@dataclass
class DeliveryPoint:
    """Represents a delivery destination"""
    location: Location
    demand: float  # Package weight/volume
    time_window_start: datetime
    time_window_end: datetime
    service_time: timedelta  # Time required for delivery
    priority: int = 1  # Higher number = higher priority
    
    @property
    def id(self) -> str:
        return self.location.id

@dataclass
class Vehicle:
    """Represents a delivery vehicle"""
    id: str
    name: str
    capacity: float  # Maximum cargo capacity
    fuel_efficiency: float  # km per liter
    co2_emission_factor: float  # kg CO2 per liter
    max_driving_time: timedelta  # Maximum driving time per day
    start_location: Location
    end_location: Optional[Location] = None  # If None, returns to start
    
    def __post_init__(self):
        if self.end_location is None:
            self.end_location = self.start_location

@dataclass
class Route:
    """Represents a vehicle route"""
    vehicle: Vehicle
    delivery_points: List[DeliveryPoint]
    total_distance: float = 0.0
    total_time: timedelta = field(default_factory=lambda: timedelta(0))
    total_fuel_consumption: float = 0.0
    total_co2_emissions: float = 0.0
    feasible: bool = True
    violation_reasons: List[str] = field(default_factory=list)
    
    def calculate_metrics(self):
        """Calculate route metrics"""
        if not self.delivery_points:
            return
        
        # Calculate total distance
        current_location = self.vehicle.start_location
        total_distance = 0.0
        total_time = timedelta(0)
        
        for point in self.delivery_points:
            distance = current_location.distance_to(point.location)
            total_distance += distance
            
            # Add travel time (assuming 50 km/h average speed)
            travel_time = timedelta(hours=distance / 50.0)
            total_time += travel_time + point.service_time
            
            current_location = point.location
        
        # Return to end location
        total_distance += current_location.distance_to(self.vehicle.end_location)
        total_time += timedelta(hours=current_location.distance_to(self.vehicle.end_location) / 50.0)
        
        # Calculate fuel consumption and emissions
        total_fuel = total_distance / self.vehicle.fuel_efficiency
        total_emissions = total_fuel * self.vehicle.co2_emission_factor
        
        self.total_distance = total_distance
        self.total_time = total_time
        self.total_fuel_consumption = total_fuel
        self.total_co2_emissions = total_emissions

@dataclass
class OptimizationResult:
    """Results from route optimization"""
    routes: List[Route]
    algorithm_name: str
    computation_time: float  # seconds
    total_distance: float = 0.0
    total_fuel_consumption: float = 0.0
    total_co2_emissions: float = 0.0
    cost_savings: float = 0.0  # compared to baseline
    emission_reduction: float = 0.0  # compared to baseline
    
    def __post_init__(self):
        """Calculate aggregate metrics"""
        self.total_distance = sum(route.total_distance for route in self.routes)
        self.total_fuel_consumption = sum(route.total_fuel_consumption for route in self.routes)
        self.total_co2_emissions = sum(route.total_co2_emissions for route in self.routes)

@dataclass
class OptimizationProblem:
    """Defines the optimization problem"""
    vehicles: List[Vehicle]
    delivery_points: List[DeliveryPoint]
    depot: Location
    objectives: Dict[str, float] = field(default_factory=lambda: {
        'distance': 0.4,
        'fuel': 0.3,
        'emissions': 0.3
    })  # Weights for multi-objective optimization
    
    def get_distance_matrix(self) -> np.ndarray:
        """Generate distance matrix between all locations"""
        all_locations = [self.depot] + [point.location for point in self.delivery_points]
        n = len(all_locations)
        matrix = np.zeros((n, n))
        
        for i in range(n):
            for j in range(n):
                if i != j:
                    matrix[i][j] = all_locations[i].distance_to(all_locations[j])
        
        return matrix
