"""
Constraint handling for fleet optimization
"""

from typing import List, Tuple, Dict, Optional
from datetime import datetime, timedelta
import numpy as np

from models.fleet_models import Route, Vehicle, DeliveryPoint, OptimizationProblem

class ConstraintHandler:
    """Handles various constraints for vehicle routing optimization"""
    
    def __init__(self, problem: OptimizationProblem):
        self.problem = problem
        
    def validate_route(self, route: Route) -> Tuple[bool, List[str]]:
        """
        Validate a route against all constraints
        Returns (is_feasible, violation_reasons)
        """
        violations = []
        
        # Check capacity constraint
        if not self._check_capacity_constraint(route):
            total_demand = sum(point.demand for point in route.delivery_points)
            violations.append(
                f"Capacity violated: {total_demand:.2f} > {route.vehicle.capacity:.2f}"
            )
        
        # Check time window constraints
        time_violations = self._check_time_window_constraints(route)
        violations.extend(time_violations)
        
        # Check maximum driving time
        if not self._check_max_driving_time(route):
            violations.append(
                f"Driving time exceeded: {route.total_time} > {route.vehicle.max_driving_time}"
            )
        
        # Check route continuity
        if not self._check_route_continuity(route):
            violations.append("Route continuity violated")
        
        return len(violations) == 0, violations
    
    def _check_capacity_constraint(self, route: Route) -> bool:
        """Check if vehicle capacity is not exceeded"""
        total_demand = sum(point.demand for point in route.delivery_points)
        return total_demand <= route.vehicle.capacity
    
    def _check_time_window_constraints(self, route: Route) -> List[str]:
        """Check time window constraints for all delivery points"""
        violations = []
        
        # Start time (assuming 8 AM start)
        current_time = datetime.now().replace(hour=8, minute=0, second=0, microsecond=0)
        current_location = route.vehicle.start_location
        
        for i, point in enumerate(route.delivery_points):
            # Calculate travel time to this point
            travel_distance = current_location.distance_to(point.location)
            travel_time = timedelta(hours=travel_distance / 50.0)  # Assume 50 km/h average speed
            
            arrival_time = current_time + travel_time
            
            # Check if arrival is within time window
            if arrival_time < point.time_window_start:
                # Early arrival - wait until window opens
                current_time = point.time_window_start + point.service_time
                violations.append(
                    f"Early arrival at {point.location.name}: {arrival_time} < {point.time_window_start}"
                )
            elif arrival_time > point.time_window_end:
                # Late arrival - constraint violation
                violations.append(
                    f"Late arrival at {point.location.name}: {arrival_time} > {point.time_window_end}"
                )
                current_time = arrival_time + point.service_time
            else:
                # On-time arrival
                current_time = arrival_time + point.service_time
            
            current_location = point.location
        
        return violations
    
    def _check_max_driving_time(self, route: Route) -> bool:
        """Check if maximum driving time is exceeded"""
        return route.total_time <= route.vehicle.max_driving_time
    
    def _check_route_continuity(self, route: Route) -> bool:
        """Check if route forms a continuous path"""
        if not route.delivery_points:
            return True
        
        # For now, assume all routes are continuous
        # In a real implementation, this would check for connectivity
        return True
    
    def repair_route(self, route: Route) -> Route:
        """
        Attempt to repair a violated route
        """
        repaired_route = Route(
            vehicle=route.vehicle,
            delivery_points=route.delivery_points.copy()
        )
        
        # Try to repair capacity violations
        if not self._check_capacity_constraint(repaired_route):
            repaired_route = self._repair_capacity_violation(repaired_route)
        
        # Try to repair time window violations
        repaired_route = self._repair_time_violations(repaired_route)
        
        # Recalculate metrics and validate
        repaired_route.calculate_metrics()
        is_feasible, violations = self.validate_route(repaired_route)
        repaired_route.feasible = is_feasible
        repaired_route.violation_reasons = violations
        
        return repaired_route
    
    def _repair_capacity_violation(self, route: Route) -> Route:
        """Remove points with lowest priority until capacity constraint is satisfied"""
        points = route.delivery_points.copy()
        
        while points:
            total_demand = sum(point.demand for point in points)
            if total_demand <= route.vehicle.capacity:
                break
            
            # Remove point with lowest priority
            min_priority_idx = min(range(len(points)), key=lambda i: points[i].priority)
            points.pop(min_priority_idx)
        
        return Route(vehicle=route.vehicle, delivery_points=points)
    
    def _repair_time_violations(self, route: Route) -> Route:
        """Reorder points to minimize time window violations"""
        if not route.delivery_points:
            return route
        
        # Sort points by time window start time
        sorted_points = sorted(route.delivery_points, key=lambda p: p.time_window_start)
        
        return Route(vehicle=route.vehicle, delivery_points=sorted_points)
    
    def optimize_with_constraints(self, routes: List[Route]) -> List[Route]:
        """
        Optimize routes while respecting constraints
        """
        optimized_routes = []
        
        for route in routes:
            is_feasible, violations = self.validate_route(route)
            
            if not is_feasible:
                # Try to repair the route
                repaired_route = self.repair_route(route)
                optimized_routes.append(repaired_route)
            else:
                optimized_routes.append(route)
        
        return optimized_routes
    
    def get_constraint_summary(self, routes: List[Route]) -> Dict[str, any]:
        """Get summary of constraint violations across all routes"""
        summary = {
            'total_routes': len(routes),
            'feasible_routes': 0,
            'capacity_violations': 0,
            'time_violations': 0,
            'driving_time_violations': 0,
            'total_violations': 0
        }
        
        for route in routes:
            is_feasible, violations = self.validate_route(route)
            
            if is_feasible:
                summary['feasible_routes'] += 1
            
            for violation in violations:
                summary['total_violations'] += 1
                if 'capacity' in violation.lower():
                    summary['capacity_violations'] += 1
                elif 'time' in violation.lower():
                    summary['time_violations'] += 1
                elif 'driving' in violation.lower():
                    summary['driving_time_violations'] += 1
        
        summary['feasibility_rate'] = summary['feasible_routes'] / summary['total_routes'] if summary['total_routes'] > 0 else 0
        
        return summary
