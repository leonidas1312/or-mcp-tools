#!/usr/bin/env python3
"""
Logistics Optimization MCP Server using FastMCP
Specialized for supply chain, transportation, and distribution problems
"""

from mcp.server.fastmcp import FastMCP
import json
import time
import math
from ortools.linear_solver import pywraplp
from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp

# Initialize FastMCP server
mcp = FastMCP("Logistics Optimization Server")

# SUPPLY CHAIN DISTRIBUTION OPTIMIZATION
@mcp.tool()
def optimize_distribution_network(
    suppliers: list,
    customers: list, 
    transport_costs: dict,
    fixed_costs: dict = None
) -> dict:
    """
    Optimize supply chain distribution network to minimize total costs.
    
    Args:
        suppliers: List of suppliers with id, capacity, and cost_per_unit
        customers: List of customers with id and demand
        transport_costs: Dictionary with transport costs (key format: "supplier_index_customer_index")
        fixed_costs: Optional fixed costs for opening supplier-customer routes
    
    Returns:
        Optimization result with distribution plan, total cost, and solve time
    """
    start_time = time.time()
    
    try:
        solver = pywraplp.Solver.CreateSolver('SCIP')
        if not solver:
            return {"error": "Could not create solver", "status": "error"}
        
        # Variables: x[i,j] = amount shipped from supplier i to customer j
        x = {}
        for i, supplier in enumerate(suppliers):
            for j, customer in enumerate(customers):
                x[i,j] = solver.NumVar(0, solver.infinity(), f'x_{i}_{j}')
        
        # Binary variables for route activation (if fixed costs provided)
        y = {}
        if fixed_costs:
            for i in range(len(suppliers)):
                for j in range(len(customers)):
                    y[i,j] = solver.BoolVar(f'y_{i}_{j}')
        
        # Supply constraints
        for i, supplier in enumerate(suppliers):
            solver.Add(sum(x[i,j] for j in range(len(customers))) <= supplier["capacity"])
        
        # Demand constraints  
        for j, customer in enumerate(customers):
            solver.Add(sum(x[i,j] for i in range(len(suppliers))) >= customer["demand"])
        
        # Link flow and route variables
        if fixed_costs:
            for i in range(len(suppliers)):
                for j in range(len(customers)):
                    solver.Add(x[i,j] <= customers[j]["demand"] * y[i,j])
        
        # Objective function
        objective = solver.Objective()
        for i in range(len(suppliers)):
            for j in range(len(customers)):
                # Variable transport costs
                var_cost = transport_costs.get(f"{i}_{j}", 0)
                objective.SetCoefficient(x[i,j], var_cost)
                
                # Fixed costs if applicable
                if fixed_costs and y.get((i,j)):
                    fixed_cost = fixed_costs.get(f"{i}_{j}", 0)
                    objective.SetCoefficient(y[i,j], fixed_cost)
        
        objective.SetMinimization()
        
        # Solve
        status = solver.Solve()
        solve_time = time.time() - start_time
        
        # Extract solution
        solution = {}
        routes_used = []
        if status == pywraplp.Solver.OPTIMAL:
            for i in range(len(suppliers)):
                for j in range(len(customers)):
                    if x[i,j].solution_value() > 0:
                        solution[f"supplier_{i}_to_customer_{j}"] = x[i,j].solution_value()
                        routes_used.append({
                            "from": suppliers[i]["id"],
                            "to": customers[j]["id"],
                            "quantity": x[i,j].solution_value(),
                            "cost": x[i,j].solution_value() * transport_costs.get(f"{i}_{j}", 0)
                        })
        
        return {
            "solution": {
                "flows": solution,
                "routes": routes_used,
                "total_cost": solver.Objective().Value() if status == pywraplp.Solver.OPTIMAL else 0
            },
            "objective_value": solver.Objective().Value() if status == pywraplp.Solver.OPTIMAL else 0,
            "status": "optimal" if status == pywraplp.Solver.OPTIMAL else "infeasible",
            "solve_time": solve_time,
            "metadata": {
                "num_suppliers": len(suppliers),
                "num_customers": len(customers),
                "total_supply": sum(s["capacity"] for s in suppliers),
                "total_demand": sum(c["demand"] for c in customers),
                "routes_activated": len(routes_used)
            }
        }
    except Exception as e:
        return {"error": str(e), "status": "error", "solve_time": time.time() - start_time}

# VEHICLE ROUTING WITH TIME WINDOWS
@mcp.tool()
def optimize_delivery_routes(
    locations: list,
    vehicle_capacities: list,
    demands: list,
    time_windows: list = None,
    service_times: list = None,
    depot_index: int = 0
) -> dict:
    """
    Optimize delivery routes with capacity and time window constraints.
    
    Args:
        locations: List of [x, y] coordinates for each location
        vehicle_capacities: List of capacity limits for each vehicle
        demands: List of demands at each location (depot should be 0)
        time_windows: Optional list of [earliest, latest] time windows for each location
        service_times: Optional list of service times at each location
        depot_index: Index of the depot location (default: 0)
    
    Returns:
        Optimization result with optimized delivery routes and schedules
    """
    start_time = time.time()
    
    try:
        # Calculate distance matrix
        def compute_euclidean_distance_matrix(locations):
            distances = {}
            for from_counter, from_node in enumerate(locations):
                distances[from_counter] = {}
                for to_counter, to_node in enumerate(locations):
                    if from_counter == to_counter:
                        distances[from_counter][to_counter] = 0
                    else:
                        distances[from_counter][to_counter] = int(
                            math.sqrt((from_node[0] - to_node[0]) ** 2 + 
                                    (from_node[1] - to_node[1]) ** 2))
            return distances
        
        distance_matrix = compute_euclidean_distance_matrix(locations)
        
        # Create routing model
        manager = pywrapcp.RoutingIndexManager(len(locations), len(vehicle_capacities), depot_index)
        routing = pywrapcp.RoutingModel(manager)
        
        # Distance callback
        def distance_callback(from_index, to_index):
            from_node = manager.IndexToNode(from_index)
            to_node = manager.IndexToNode(to_index)
            return distance_matrix[from_node][to_node]
        
        transit_callback_index = routing.RegisterTransitCallback(distance_callback)
        routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
        
        # Capacity constraint
        def demand_callback(from_index):
            from_node = manager.IndexToNode(from_index)
            return demands[from_node]
        
        demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
        routing.AddDimensionWithVehicleCapacity(
            demand_callback_index,
            0,  # null capacity slack
            vehicle_capacities,  # vehicle maximum capacities
            True,  # start cumul to zero
            'Capacity')
        
        # Time window constraints
        if time_windows:
            def time_callback(from_index, to_index):
                from_node = manager.IndexToNode(from_index)
                to_node = manager.IndexToNode(to_index)
                service_time = service_times[from_node] if service_times else 0
                return distance_matrix[from_node][to_node] + service_time
            
            time_callback_index = routing.RegisterTransitCallback(time_callback)
            horizon = max(tw[1] for tw in time_windows)
            routing.AddDimension(
                time_callback_index,
                horizon,  # allow waiting time
                horizon,  # maximum time per vehicle
                False,  # don't force start cumul to zero
                'Time')
            
            time_dimension = routing.GetDimensionOrDie('Time')
            for location_idx, time_window in enumerate(time_windows):
                if location_idx == depot_index:
                    continue
                index = manager.NodeToIndex(location_idx)
                time_dimension.CumulVar(index).SetRange(time_window[0], time_window[1])
        
        # Search parameters
        search_parameters = pywrapcp.DefaultRoutingSearchParameters()
        search_parameters.first_solution_strategy = (
            routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC)
        search_parameters.local_search_metaheuristic = (
            routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH)
        search_parameters.time_limit.FromSeconds(30)
        
        # Solve
        solution = routing.SolveWithParameters(search_parameters)
        solve_time = time.time() - start_time
        
        if solution:
            routes = []
            total_distance = 0
            total_load = 0
            
            for vehicle_id in range(len(vehicle_capacities)):
                index = routing.Start(vehicle_id)
                route = []
                route_distance = 0
                route_load = 0
                route_time = 0
                
                while not routing.IsEnd(index):
                    node_index = manager.IndexToNode(index)
                    route_info = {
                        "location_index": node_index,
                        "coordinates": locations[node_index],
                        "demand": demands[node_index]
                    }
                    
                    if time_windows and solution.HasDimension('Time'):
                        time_var = routing.GetDimensionOrDie('Time').CumulVar(index)
                        route_info["arrival_time"] = solution.Value(time_var)
                        route_info["time_window"] = time_windows[node_index] if node_index < len(time_windows) else [0, 999999]
                    
                    route.append(route_info)
                    route_load += demands[node_index]
                    previous_index = index
                    index = solution.Value(routing.NextVar(index))
                    route_distance += routing.GetArcCostForVehicle(previous_index, index, vehicle_id)
                
                # Add depot at end
                node_index = manager.IndexToNode(index)
                route.append({
                    "location_index": node_index,
                    "coordinates": locations[node_index],
                    "demand": demands[node_index]
                })
                
                routes.append({
                    "vehicle_id": vehicle_id,
                    "route": route,
                    "distance": route_distance,
                    "load": route_load,
                    "capacity_utilization": route_load / vehicle_capacities[vehicle_id] * 100
                })
                
                total_distance += route_distance
                total_load += route_load
            
            return {
                "solution": {
                    "routes": routes,
                    "total_distance": total_distance,
                    "total_load": total_load,
                    "average_capacity_utilization": total_load / sum(vehicle_capacities) * 100
                },
                "objective_value": total_distance,
                "status": "optimal",
                "solve_time": solve_time,
                "metadata": {
                    "num_locations": len(locations),
                    "num_vehicles": len(vehicle_capacities),
                    "depot_index": depot_index,
                    "has_time_windows": time_windows is not None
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

# WAREHOUSE LOCATION OPTIMIZATION
@mcp.tool()
def optimize_warehouse_locations(
    potential_locations: list,
    customers: list,
    fixed_costs: list,
    transport_costs: dict,
    max_warehouses: int = None
) -> dict:
    """
    Optimize warehouse locations to minimize total costs (fixed + transportation).
    
    Args:
        potential_locations: List of potential warehouse locations with coordinates
        customers: List of customers with coordinates and demand
        fixed_costs: List of fixed costs for opening each warehouse
        transport_costs: Dictionary with transport costs per unit per distance
        max_warehouses: Maximum number of warehouses to open (optional)
    
    Returns:
        Optimization result with selected warehouse locations and assignments
    """
    start_time = time.time()
    
    try:
        solver = pywraplp.Solver.CreateSolver('SCIP')
        if not solver:
            return {"error": "Could not create solver", "status": "error"}
        
        # Binary variables: y[i] = 1 if warehouse i is opened
        y = {}
        for i in range(len(potential_locations)):
            y[i] = solver.BoolVar(f'warehouse_{i}')
        
        # Binary variables: x[i,j] = 1 if customer j is served by warehouse i
        x = {}
        for i in range(len(potential_locations)):
            for j in range(len(customers)):
                x[i,j] = solver.BoolVar(f'assign_{i}_{j}')
        
        # Each customer must be served by exactly one warehouse
        for j in range(len(customers)):
            solver.Add(sum(x[i,j] for i in range(len(potential_locations))) == 1)
        
        # Can only assign customers to open warehouses
        for i in range(len(potential_locations)):
            for j in range(len(customers)):
                solver.Add(x[i,j] <= y[i])
        
        # Maximum number of warehouses constraint
        if max_warehouses:
            solver.Add(sum(y[i] for i in range(len(potential_locations))) <= max_warehouses)
        
        # Objective: minimize fixed costs + transportation costs
        objective = solver.Objective()
        
        # Fixed costs
        for i in range(len(potential_locations)):
            objective.SetCoefficient(y[i], fixed_costs[i])
        
        # Transportation costs
        for i in range(len(potential_locations)):
            for j in range(len(customers)):
                # Calculate distance
                warehouse_loc = potential_locations[i]
                customer_loc = customers[j]["coordinates"]
                distance = math.sqrt((warehouse_loc[0] - customer_loc[0]) ** 2 + 
                                   (warehouse_loc[1] - customer_loc[1]) ** 2)
                
                # Transport cost = distance * demand * cost_per_unit_distance
                transport_cost = distance * customers[j]["demand"] * transport_costs.get("per_unit_distance", 1.0)
                objective.SetCoefficient(x[i,j], transport_cost)
        
        objective.SetMinimization()
        
        # Solve
        status = solver.Solve()
        solve_time = time.time() - start_time
        
        # Extract solution
        if status == pywraplp.Solver.OPTIMAL:
            selected_warehouses = []
            customer_assignments = []
            total_fixed_cost = 0
            total_transport_cost = 0
            
            for i in range(len(potential_locations)):
                if y[i].solution_value() > 0.5:
                    selected_warehouses.append({
                        "warehouse_id": i,
                        "location": potential_locations[i],
                        "fixed_cost": fixed_costs[i]
                    })
                    total_fixed_cost += fixed_costs[i]
            
            for i in range(len(potential_locations)):
                for j in range(len(customers)):
                    if x[i,j].solution_value() > 0.5:
                        warehouse_loc = potential_locations[i]
                        customer_loc = customers[j]["coordinates"]
                        distance = math.sqrt((warehouse_loc[0] - customer_loc[0]) ** 2 + 
                                           (warehouse_loc[1] - customer_loc[1]) ** 2)
                        transport_cost = distance * customers[j]["demand"] * transport_costs.get("per_unit_distance", 1.0)
                        total_transport_cost += transport_cost
                        
                        customer_assignments.append({
                            "customer_id": j,
                            "warehouse_id": i,
                            "distance": distance,
                            "transport_cost": transport_cost
                        })
            
            return {
                "solution": {
                    "selected_warehouses": selected_warehouses,
                    "customer_assignments": customer_assignments,
                    "total_fixed_cost": total_fixed_cost,
                    "total_transport_cost": total_transport_cost,
                    "total_cost": total_fixed_cost + total_transport_cost
                },
                "objective_value": solver.Objective().Value(),
                "status": "optimal",
                "solve_time": solve_time,
                "metadata": {
                    "num_potential_locations": len(potential_locations),
                    "num_customers": len(customers),
                    "warehouses_opened": len(selected_warehouses),
                    "max_warehouses": max_warehouses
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

# RESOURCES - Logistics optimization guides
@mcp.resource("logistics-guide://{optimization_type}")
def get_logistics_guide(optimization_type: str) -> str:
    """Get detailed guides for logistics optimization problems"""
    guides = {
        "distribution": """
# Distribution Network Optimization Guide

## Overview
Optimizes supply chain distribution to minimize transportation and fixed costs while meeting customer demands.

## Use Cases
- Multi-echelon distribution networks
- Supplier-customer allocation
- Transportation cost minimization
- Route activation decisions

## Key Features
- Variable and fixed cost optimization
- Capacity constraints
- Demand satisfaction
- Route activation modeling

## Input Format
```json
{
  "suppliers": [{"id": "S1", "capacity": 100, "cost_per_unit": 2.0}],
  "customers": [{"id": "C1", "demand": 80}],
  "transport_costs": {"0_0": 5.0},
  "fixed_costs": {"0_0": 100.0}
}
```
        """,
        "delivery": """
# Delivery Route Optimization Guide

## Overview
Optimizes vehicle routes with capacity and time window constraints for efficient delivery operations.

## Use Cases
- Last-mile delivery optimization
- Service technician routing
- Time-sensitive deliveries
- Multi-vehicle coordination

## Key Features
- Capacity constraints
- Time window compliance
- Service time modeling
- Route efficiency optimization

## Input Format
```json
{
  "locations": [[0,0], [10,10]],
  "vehicle_capacities": [50, 50],
  "demands": [0, 15],
  "time_windows": [[0, 480], [60, 120]],
  "service_times": [0, 15]
}
```
        """,
        "warehouse": """
# Warehouse Location Optimization Guide

## Overview
Determines optimal warehouse locations to minimize total costs including fixed facility costs and transportation costs.

## Use Cases
- Distribution center planning
- Facility location decisions
- Network design optimization
- Cost-service trade-offs

## Key Features
- Fixed cost modeling
- Distance-based transport costs
- Customer assignment optimization
- Capacity planning support

## Input Format
```json
{
  "potential_locations": [[0,0], [50,50]],
  "customers": [{"coordinates": [10,10], "demand": 20}],
  "fixed_costs": [1000, 1200],
  "transport_costs": {"per_unit_distance": 0.1},
  "max_warehouses": 2
}
```
        """
    }
    
    return guides.get(optimization_type, f"No guide available for: {optimization_type}")

# Run the server
if __name__ == "__main__":
    mcp.run(transport="stdio")
