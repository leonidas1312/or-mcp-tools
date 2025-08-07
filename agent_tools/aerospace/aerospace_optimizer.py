#!/usr/bin/env python3
"""
Aerospace Optimization MCP Server using FastMCP
Specialized for flight planning, satellite scheduling, and aerospace operations
"""

from mcp.server.fastmcp import FastMCP
import json
import time
import math
from ortools.linear_solver import pywraplp
from ortools.constraint_solver import pywrapcp
from ortools.constraint_solver import routing_enums_pb2

# Initialize FastMCP server
mcp = FastMCP("Aerospace Optimization Server")

# FLIGHT PATH OPTIMIZATION
@mcp.tool()
def optimize_flight_path(
    waypoints: list,
    aircraft_specs: dict,
    weather_conditions: list = None,
    fuel_constraints: dict = None,
    start_waypoint: int = 0,
    end_waypoint: int = -1
) -> dict:
    """
    Optimize flight path considering fuel consumption, weather, and aircraft constraints.
    
    Args:
        waypoints: List of [lat, lon, altitude] coordinates for waypoints
        aircraft_specs: Aircraft specifications (max_speed, fuel_consumption_rate, max_altitude)
        weather_conditions: Optional weather data for each waypoint segment
        fuel_constraints: Optional fuel capacity and consumption constraints
        start_waypoint: Starting waypoint index
        end_waypoint: Ending waypoint index (-1 for last waypoint)
    
    Returns:
        Optimization result with optimal flight path, fuel consumption, and flight time
    """
    start_time = time.time()
    
    try:
        if end_waypoint == -1:
            end_waypoint = len(waypoints) - 1
        
        # Calculate distance matrix with 3D coordinates
        def calculate_3d_distance(wp1, wp2):
            # Simplified 3D distance calculation
            lat_diff = (wp1[0] - wp2[0]) * 111.32  # km per degree latitude
            lon_diff = (wp1[1] - wp2[1]) * 111.32 * math.cos(math.radians(wp1[0]))  # km per degree longitude
            alt_diff = (wp1[2] - wp2[2]) / 1000  # convert meters to km
            return math.sqrt(lat_diff**2 + lon_diff**2 + alt_diff**2)
        
        # Create distance matrix
        distances = {}
        for i, wp1 in enumerate(waypoints):
            distances[i] = {}
            for j, wp2 in enumerate(waypoints):
                if i == j:
                    distances[i][j] = 0
                else:
                    distances[i][j] = calculate_3d_distance(wp1, wp2)
        
        # Create routing model for path optimization
        manager = pywrapcp.RoutingIndexManager(len(waypoints), 1, start_waypoint)
        routing = pywrapcp.RoutingModel(manager)
        
        # Distance callback
        def distance_callback(from_index, to_index):
            from_node = manager.IndexToNode(from_index)
            to_node = manager.IndexToNode(to_index)
            base_distance = distances[from_node][to_node]
            
            # Apply weather penalty if provided
            if weather_conditions and from_node < len(weather_conditions):
                weather_factor = weather_conditions[from_node].get("difficulty_factor", 1.0)
                return int(base_distance * weather_factor * 100)  # Scale for integer arithmetic
            
            return int(base_distance * 100)
        
        transit_callback_index = routing.RegisterTransitCallback(distance_callback)
        routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
        
        # Fuel constraint if provided
        if fuel_constraints:
            def fuel_callback(from_index, to_index):
                from_node = manager.IndexToNode(from_index)
                to_node = manager.IndexToNode(to_index)
                distance = distances[from_node][to_node]
                fuel_consumption = distance * aircraft_specs.get("fuel_consumption_rate", 1.0)
                return int(fuel_consumption * 100)
            
            fuel_callback_index = routing.RegisterTransitCallback(fuel_callback)
            routing.AddDimension(
                fuel_callback_index,
                0,  # no slack
                int(fuel_constraints.get("max_fuel", 10000) * 100),  # maximum fuel
                True,  # start cumul to zero
                'Fuel')
        
        # Search parameters
        search_parameters = pywrapcp.DefaultRoutingSearchParameters()
        search_parameters.first_solution_strategy = (
            routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC)
        search_parameters.time_limit.FromSeconds(30)
        
        # Solve
        solution = routing.SolveWithParameters(search_parameters)
        solve_time = time.time() - start_time
        
        if solution:
            # Extract path
            index = routing.Start(0)
            path = []
            total_distance = 0
            total_fuel = 0
            
            while not routing.IsEnd(index):
                node_index = manager.IndexToNode(index)
                waypoint_info = {
                    "waypoint_index": node_index,
                    "coordinates": waypoints[node_index],
                    "lat": waypoints[node_index][0],
                    "lon": waypoints[node_index][1],
                    "altitude": waypoints[node_index][2]
                }
                
                if weather_conditions and node_index < len(weather_conditions):
                    waypoint_info["weather"] = weather_conditions[node_index]
                
                path.append(waypoint_info)
                
                previous_index = index
                index = solution.Value(routing.NextVar(index))
                
                if not routing.IsEnd(index):
                    from_node = manager.IndexToNode(previous_index)
                    to_node = manager.IndexToNode(index)
                    segment_distance = distances[from_node][to_node]
                    total_distance += segment_distance
                    total_fuel += segment_distance * aircraft_specs.get("fuel_consumption_rate", 1.0)
            
            # Add final waypoint
            final_node = manager.IndexToNode(index)
            path.append({
                "waypoint_index": final_node,
                "coordinates": waypoints[final_node],
                "lat": waypoints[final_node][0],
                "lon": waypoints[final_node][1],
                "altitude": waypoints[final_node][2]
            })
            
            # Calculate flight time
            avg_speed = aircraft_specs.get("cruise_speed", 500)  # km/h
            flight_time = total_distance / avg_speed
            
            return {
                "solution": {
                    "flight_path": path,
                    "total_distance_km": total_distance,
                    "total_fuel_consumption": total_fuel,
                    "estimated_flight_time_hours": flight_time,
                    "fuel_efficiency": total_distance / total_fuel if total_fuel > 0 else 0
                },
                "objective_value": total_distance,
                "status": "optimal",
                "solve_time": solve_time,
                "metadata": {
                    "num_waypoints": len(waypoints),
                    "start_waypoint": start_waypoint,
                    "end_waypoint": end_waypoint,
                    "aircraft_type": aircraft_specs.get("type", "unknown")
                }
            }
        else:
            return {
                "solution": {},
                "objective_value": 0,
                "status": "no_solution_found",
                "solve_time": solve_time
            }
            
    except Exception as e:
        return {"error": str(e), "status": "error", "solve_time": time.time() - start_time}

# SATELLITE SCHEDULING OPTIMIZATION
@mcp.tool()
def optimize_satellite_scheduling(
    satellites: list,
    ground_stations: list,
    communication_windows: list,
    data_priorities: list,
    max_schedule_time: int = 1440
) -> dict:
    """
    Optimize satellite communication scheduling to maximize data transmission.
    
    Args:
        satellites: List of satellites with capabilities and orbits
        ground_stations: List of ground stations with locations and capabilities
        communication_windows: List of available communication windows
        data_priorities: List of data transmission priorities
        max_schedule_time: Maximum scheduling horizon in minutes
    
    Returns:
        Optimization result with optimal satellite communication schedule
    """
    start_time = time.time()
    
    try:
        solver = pywraplp.Solver.CreateSolver('SCIP')
        if not solver:
            return {"error": "Could not create solver", "status": "error"}
        
        # Binary variables: x[s,g,w] = 1 if satellite s communicates with ground station g in window w
        x = {}
        for s, satellite in enumerate(satellites):
            for g, station in enumerate(ground_stations):
                for w, window in enumerate(communication_windows):
                    x[s,g,w] = solver.BoolVar(f'comm_{s}_{g}_{w}')
        
        # Each satellite can communicate with at most one ground station per time window
        for s in range(len(satellites)):
            for w in range(len(communication_windows)):
                solver.Add(sum(x[s,g,w] for g in range(len(ground_stations))) <= 1)
        
        # Each ground station can communicate with at most one satellite per time window
        for g in range(len(ground_stations)):
            for w in range(len(communication_windows)):
                solver.Add(sum(x[s,g,w] for s in range(len(satellites))) <= 1)
        
        # Communication window compatibility constraints
        for s, satellite in enumerate(satellites):
            for g, station in enumerate(ground_stations):
                for w, window in enumerate(communication_windows):
                    # Check if satellite and ground station are compatible for this window
                    if not is_communication_possible(satellite, station, window):
                        solver.Add(x[s,g,w] == 0)
        
        # Objective: maximize total data transmission value
        objective = solver.Objective()
        for s, satellite in enumerate(satellites):
            for g, station in enumerate(ground_stations):
                for w, window in enumerate(communication_windows):
                    # Calculate transmission value based on data priority and window duration
                    data_value = calculate_transmission_value(satellite, station, window, data_priorities)
                    objective.SetCoefficient(x[s,g,w], data_value)
        
        objective.SetMaximization()
        
        # Solve
        status = solver.Solve()
        solve_time = time.time() - start_time
        
        if status == pywraplp.Solver.OPTIMAL:
            schedule = []
            total_data_transmitted = 0
            
            for s, satellite in enumerate(satellites):
                for g, station in enumerate(ground_stations):
                    for w, window in enumerate(communication_windows):
                        if x[s,g,w].solution_value() > 0.5:
                            data_amount = calculate_data_amount(satellite, station, window)
                            total_data_transmitted += data_amount
                            
                            schedule.append({
                                "satellite_id": satellite["id"],
                                "ground_station_id": station["id"],
                                "window_start": window["start_time"],
                                "window_end": window["end_time"],
                                "duration_minutes": window["duration"],
                                "data_transmitted_mb": data_amount,
                                "priority": get_window_priority(s, g, w, data_priorities)
                            })
            
            return {
                "solution": {
                    "communication_schedule": schedule,
                    "total_data_transmitted_mb": total_data_transmitted,
                    "schedule_efficiency": len(schedule) / len(communication_windows) * 100,
                    "satellite_utilization": calculate_satellite_utilization(schedule, satellites)
                },
                "objective_value": solver.Objective().Value(),
                "status": "optimal",
                "solve_time": solve_time,
                "metadata": {
                    "num_satellites": len(satellites),
                    "num_ground_stations": len(ground_stations),
                    "num_windows": len(communication_windows),
                    "scheduled_communications": len(schedule)
                }
            }
        else:
            return {
                "solution": {},
                "objective_value": 0,
                "status": "infeasible",
                "solve_time": solve_time
            }
            
    except Exception as e:
        return {"error": str(e), "status": "error", "solve_time": time.time() - start_time}

# AIRCRAFT MAINTENANCE SCHEDULING
@mcp.tool()
def optimize_maintenance_scheduling(
    aircraft: list,
    maintenance_tasks: list,
    technicians: list,
    time_horizon: int = 30,
    maintenance_bays: int = 5
) -> dict:
    """
    Optimize aircraft maintenance scheduling to minimize downtime and costs.
    
    Args:
        aircraft: List of aircraft with maintenance requirements
        maintenance_tasks: List of maintenance tasks with durations and requirements
        technicians: List of available technicians with skills and availability
        time_horizon: Scheduling horizon in days
        maintenance_bays: Number of available maintenance bays
    
    Returns:
        Optimization result with optimal maintenance schedule
    """
    start_time = time.time()
    
    try:
        solver = pywraplp.Solver.CreateSolver('SCIP')
        if not solver:
            return {"error": "Could not create solver", "status": "error"}
        
        # Binary variables: x[a,t,d] = 1 if aircraft a gets maintenance task t on day d
        x = {}
        for a, plane in enumerate(aircraft):
            for t, task in enumerate(maintenance_tasks):
                for d in range(time_horizon):
                    x[a,t,d] = solver.BoolVar(f'maint_{a}_{t}_{d}')
        
        # Each aircraft must complete required maintenance tasks
        for a, plane in enumerate(aircraft):
            required_tasks = plane.get("required_tasks", [])
            for task_id in required_tasks:
                if task_id < len(maintenance_tasks):
                    solver.Add(sum(x[a,task_id,d] for d in range(time_horizon)) >= 1)
        
        # Maintenance bay capacity constraints
        for d in range(time_horizon):
            solver.Add(sum(x[a,t,d] for a in range(len(aircraft)) 
                          for t in range(len(maintenance_tasks))) <= maintenance_bays)
        
        # Technician availability constraints
        for d in range(time_horizon):
            for skill_type in ["mechanical", "electrical", "avionics"]:
                required_technicians = sum(
                    x[a,t,d] * maintenance_tasks[t].get("required_technicians", {}).get(skill_type, 0)
                    for a in range(len(aircraft))
                    for t in range(len(maintenance_tasks))
                )
                available_technicians = sum(
                    tech.get("skills", {}).get(skill_type, 0) * tech.get("availability", {}).get(d, 1)
                    for tech in technicians
                )
                solver.Add(required_technicians <= available_technicians)
        
        # Objective: minimize total maintenance cost and aircraft downtime
        objective = solver.Objective()
        for a, plane in enumerate(aircraft):
            for t, task in enumerate(maintenance_tasks):
                for d in range(time_horizon):
                    # Cost includes task cost and aircraft downtime cost
                    task_cost = task.get("cost", 1000)
                    downtime_cost = plane.get("daily_revenue", 10000) * task.get("duration_days", 1)
                    total_cost = task_cost + downtime_cost
                    objective.SetCoefficient(x[a,t,d], total_cost)
        
        objective.SetMinimization()
        
        # Solve
        status = solver.Solve()
        solve_time = time.time() - start_time
        
        if status == pywraplp.Solver.OPTIMAL:
            schedule = []
            total_cost = 0
            total_downtime = 0
            
            for a, plane in enumerate(aircraft):
                for t, task in enumerate(maintenance_tasks):
                    for d in range(time_horizon):
                        if x[a,t,d].solution_value() > 0.5:
                            task_cost = task.get("cost", 1000)
                            duration = task.get("duration_days", 1)
                            downtime_cost = plane.get("daily_revenue", 10000) * duration
                            
                            total_cost += task_cost + downtime_cost
                            total_downtime += duration
                            
                            schedule.append({
                                "aircraft_id": plane["id"],
                                "task_name": task["name"],
                                "scheduled_day": d,
                                "duration_days": duration,
                                "task_cost": task_cost,
                                "downtime_cost": downtime_cost,
                                "required_skills": task.get("required_technicians", {})
                            })
            
            return {
                "solution": {
                    "maintenance_schedule": schedule,
                    "total_cost": total_cost,
                    "total_downtime_days": total_downtime,
                    "average_aircraft_utilization": calculate_aircraft_utilization(schedule, aircraft, time_horizon)
                },
                "objective_value": solver.Objective().Value(),
                "status": "optimal",
                "solve_time": solve_time,
                "metadata": {
                    "num_aircraft": len(aircraft),
                    "num_tasks": len(maintenance_tasks),
                    "num_technicians": len(technicians),
                    "time_horizon_days": time_horizon,
                    "scheduled_maintenances": len(schedule)
                }
            }
        else:
            return {
                "solution": {},
                "objective_value": 0,
                "status": "infeasible",
                "solve_time": solve_time
            }
            
    except Exception as e:
        return {"error": str(e), "status": "error", "solve_time": time.time() - start_time}

# Helper functions for satellite scheduling
def is_communication_possible(satellite, station, window):
    """Check if communication is possible between satellite and station in given window"""
    # Simplified check - in reality would involve orbital mechanics
    return True

def calculate_transmission_value(satellite, station, window, priorities):
    """Calculate the value of data transmission"""
    base_value = window.get("duration", 10) * satellite.get("data_rate", 100)
    priority_multiplier = priorities[0] if priorities else 1.0
    return base_value * priority_multiplier

def calculate_data_amount(satellite, station, window):
    """Calculate amount of data that can be transmitted"""
    return window.get("duration", 10) * satellite.get("data_rate", 100)

def get_window_priority(s, g, w, priorities):
    """Get priority for a specific communication window"""
    return priorities[min(w, len(priorities)-1)] if priorities else 1.0

def calculate_satellite_utilization(schedule, satellites):
    """Calculate satellite utilization percentage"""
    if not satellites:
        return 0
    utilized_satellites = len(set(item["satellite_id"] for item in schedule))
    return utilized_satellites / len(satellites) * 100

def calculate_aircraft_utilization(schedule, aircraft, time_horizon):
    """Calculate aircraft utilization percentage"""
    if not aircraft or time_horizon == 0:
        return 0
    total_downtime = sum(item["duration_days"] for item in schedule)
    total_available_days = len(aircraft) * time_horizon
    return (1 - total_downtime / total_available_days) * 100

# RESOURCES - Aerospace optimization guides
@mcp.resource("aerospace-guide://{optimization_type}")
def get_aerospace_guide(optimization_type: str) -> str:
    """Get detailed guides for aerospace optimization problems"""
    guides = {
        "flight_path": """
# Flight Path Optimization Guide

## Overview
Optimizes aircraft flight paths considering fuel consumption, weather conditions, and aircraft constraints.

## Use Cases
- Commercial flight planning
- Military mission planning
- Drone route optimization
- Emergency flight routing

## Key Features
- 3D waypoint navigation
- Fuel consumption modeling
- Weather impact assessment
- Aircraft performance constraints

## Input Format
```json
{
  "waypoints": [[lat, lon, altitude], ...],
  "aircraft_specs": {"cruise_speed": 500, "fuel_consumption_rate": 2.5},
  "weather_conditions": [{"difficulty_factor": 1.2}],
  "fuel_constraints": {"max_fuel": 5000}
}
```
        """,
        "satellite": """
# Satellite Scheduling Optimization Guide

## Overview
Optimizes satellite communication schedules to maximize data transmission while respecting orbital constraints.

## Use Cases
- Earth observation scheduling
- Communication satellite planning
- Deep space mission coordination
- Ground station allocation

## Key Features
- Multi-satellite coordination
- Ground station compatibility
- Communication window optimization
- Data priority management

## Input Format
```json
{
  "satellites": [{"id": "SAT1", "data_rate": 100}],
  "ground_stations": [{"id": "GS1", "location": [lat, lon]}],
  "communication_windows": [{"start_time": 0, "end_time": 60, "duration": 60}],
  "data_priorities": [1.0, 0.8, 0.6]
}
```
        """,
        "maintenance": """
# Aircraft Maintenance Scheduling Guide

## Overview
Optimizes aircraft maintenance schedules to minimize downtime and costs while ensuring safety compliance.

## Use Cases
- Fleet maintenance planning
- Technician resource allocation
- Maintenance bay scheduling
- Cost optimization

## Key Features
- Multi-aircraft coordination
- Technician skill matching
- Resource capacity constraints
- Cost-downtime optimization

## Input Format
```json
{
  "aircraft": [{"id": "AC1", "required_tasks": [0, 1], "daily_revenue": 10000}],
  "maintenance_tasks": [{"name": "Engine Check", "cost": 5000, "duration_days": 2}],
  "technicians": [{"skills": {"mechanical": 2}, "availability": {...}}],
  "maintenance_bays": 5
}
```
        """
    }
    
    return guides.get(optimization_type, f"No guide available for: {optimization_type}")

# Run the server
if __name__ == "__main__":
    mcp.run(transport="stdio")
