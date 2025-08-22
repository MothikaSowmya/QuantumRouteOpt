"""
Configuration settings for the quantum fleet optimization system
"""

import os
from typing import Dict, Any

# Application settings
APP_CONFIG = {
    'name': 'Quantum Fleet Optimizer',
    'version': '1.0.0',
    'description': 'Quantum-inspired fleet optimization system for smart logistics',
    'port': 5000,
    'host': '0.0.0.0',
    'debug': os.getenv('DEBUG', 'False').lower() == 'true'
}

# Default optimization parameters
OPTIMIZATION_CONFIG = {
    'default_objectives': {
        'distance': 0.4,
        'fuel': 0.3,
        'emissions': 0.3
    },
    'genetic_algorithm': {
        'population_size': 50,
        'generations': 100,
        'mutation_rate': 0.1,
        'crossover_rate': 0.8
    },
    'qaoa': {
        'p_layers': 2,
        'max_iterations': 100
    },
    'quantum_annealing': {
        'initial_temperature': 10.0,
        'final_temperature': 0.01,
        'annealing_steps': 100
    }
}

# Vehicle default parameters
VEHICLE_DEFAULTS = {
    'fuel_efficiency': {
        'truck': 8.0,    # km/L
        'van': 12.0,     # km/L
        'car': 15.0,     # km/L
        'electric': 100.0 # km/kWh equivalent
    },
    'emission_factors': {
        'diesel': 2.68,   # kg CO2/L
        'gasoline': 2.31, # kg CO2/L
        'electric': 0.0,  # kg CO2/kWh (assuming clean energy)
        'hybrid': 1.5     # kg CO2/L
    },
    'max_driving_hours': 10,  # hours per day
    'average_speed': 50       # km/h
}

# Environmental calculation parameters
ENVIRONMENTAL_CONFIG = {
    'fuel_prices': {
        'diesel': 1.2,    # USD per liter
        'gasoline': 1.1,  # USD per liter
        'electric': 0.3,  # USD per kWh
        'hybrid': 1.15    # USD per liter
    },
    'carbon_offset_prices': {
        'forest_protection': 15.0,     # USD per ton CO2
        'renewable_energy': 25.0,      # USD per ton CO2
        'direct_air_capture': 150.0    # USD per ton CO2
    },
    'emission_thresholds': {
        'low': 0.3,      # kg CO2 per km
        'medium': 0.5,   # kg CO2 per km
        'high': 0.7      # kg CO2 per km
    }
}

# Visualization settings
VISUALIZATION_CONFIG = {
    'map_settings': {
        'default_zoom': 11,
        'tile_layer': 'OpenStreetMap'
    },
    'colors': [
        '#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FECA57',
        '#FF9FF3', '#54A0FF', '#5F27CD', '#00D2D3', '#FF9F43'
    ],
    'chart_height': 500,
    'dashboard_layout': 'wide'
}

# Data generation settings
DATA_GENERATION_CONFIG = {
    'city_coordinates': {
        'new_york': (40.7128, -74.0060),
        'los_angeles': (34.0522, -118.2437),
        'chicago': (41.8781, -87.6298),
        'houston': (29.7604, -95.3698),
        'phoenix': (33.4484, -112.0740),
        'philadelphia': (39.9526, -75.1652),
        'san_antonio': (29.4241, -98.4936),
        'san_diego': (32.7157, -117.1611),
        'dallas': (32.7767, -96.7970),
        'san_jose': (37.3382, -121.8863)
    },
    'demand_range': (5, 50),      # kg
    'service_time_range': (15, 45), # minutes
    'time_window_duration': (2, 6), # hours
    'priority_range': (1, 5)        # 1-5 scale
}

# Constraint handling parameters
CONSTRAINT_CONFIG = {
    'capacity_buffer': 0.95,      # Use 95% of capacity as max
    'time_window_buffer': 0.1,    # 10% buffer for time windows
    'max_violations_per_route': 3, # Maximum violations before route rejection
    'repair_attempts': 5          # Maximum repair attempts per route
}

# Performance thresholds
PERFORMANCE_CONFIG = {
    'solution_quality_thresholds': {
        'excellent': 0.95,  # 95% of optimal
        'good': 0.85,       # 85% of optimal
        'acceptable': 0.75  # 75% of optimal
    },
    'computation_time_limits': {
        'small_problem': 10,    # seconds
        'medium_problem': 30,   # seconds
        'large_problem': 120    # seconds
    },
    'memory_limits': {
        'max_problem_size': 1000,  # maximum delivery points
        'max_vehicles': 50         # maximum vehicles
    }
}

# API and external service settings
API_CONFIG = {
    'qiskit_token': os.getenv('QISKIT_TOKEN', ''),
    'openai_api_key': os.getenv('OPENAI_API_KEY', ''),
    'max_requests_per_minute': 60,
    'timeout_seconds': 30
}

# Logging configuration
LOGGING_CONFIG = {
    'level': os.getenv('LOG_LEVEL', 'INFO'),
    'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    'log_to_file': os.getenv('LOG_TO_FILE', 'False').lower() == 'true',
    'log_file_path': 'quantum_fleet_optimizer.log'
}

def get_config(config_name: str) -> Dict[str, Any]:
    """Get configuration by name"""
    config_map = {
        'app': APP_CONFIG,
        'optimization': OPTIMIZATION_CONFIG,
        'vehicle': VEHICLE_DEFAULTS,
        'environmental': ENVIRONMENTAL_CONFIG,
        'visualization': VISUALIZATION_CONFIG,
        'data_generation': DATA_GENERATION_CONFIG,
        'constraint': CONSTRAINT_CONFIG,
        'performance': PERFORMANCE_CONFIG,
        'api': API_CONFIG,
        'logging': LOGGING_CONFIG
    }
    
    return config_map.get(config_name, {})

def update_config(config_name: str, updates: Dict[str, Any]) -> bool:
    """Update configuration settings"""
    config_map = {
        'app': APP_CONFIG,
        'optimization': OPTIMIZATION_CONFIG,
        'vehicle': VEHICLE_DEFAULTS,
        'environmental': ENVIRONMENTAL_CONFIG,
        'visualization': VISUALIZATION_CONFIG,
        'data_generation': DATA_GENERATION_CONFIG,
        'constraint': CONSTRAINT_CONFIG,
        'performance': PERFORMANCE_CONFIG,
        'api': API_CONFIG,
        'logging': LOGGING_CONFIG
    }
    
    if config_name not in config_map:
        return False
    
    config_map[config_name].update(updates)
    return True

# Validation functions
def validate_problem_size(n_points: int, n_vehicles: int) -> bool:
    """Validate problem size constraints"""
    return (n_points <= PERFORMANCE_CONFIG['memory_limits']['max_problem_size'] and 
            n_vehicles <= PERFORMANCE_CONFIG['memory_limits']['max_vehicles'])

def validate_objectives(objectives: Dict[str, float]) -> bool:
    """Validate optimization objectives"""
    if not objectives:
        return False
    
    total_weight = sum(objectives.values())
    return abs(total_weight - 1.0) < 0.01  # Allow small floating point errors

def get_algorithm_timeout(problem_size: int) -> int:
    """Get appropriate timeout based on problem size"""
    if problem_size <= 15:
        return PERFORMANCE_CONFIG['computation_time_limits']['small_problem']
    elif problem_size <= 35:
        return PERFORMANCE_CONFIG['computation_time_limits']['medium_problem']
    else:
        return PERFORMANCE_CONFIG['computation_time_limits']['large_problem']
