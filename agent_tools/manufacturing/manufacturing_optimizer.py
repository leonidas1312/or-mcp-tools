#!/usr/bin/env python3
"""
OR-Tools Optimization MCP Server using FastMCP
Following the Composio guide technique for building MCP servers
"""

from mcp.server.fastmcp import FastMCP
import json
import time
import math
from ortools.linear_solver import pywraplp
from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp

# Initialize FastMCP server
mcp = FastMCP("OR-Tools Optimization Server")

# SUPPLY CHAIN OPTIMIZATION TOOL
@mcp.tool()
def optimize_supply_chain(
    suppliers: list,
    customers: list, 
    transport_costs: dict
) -> dict:
    """
    Optimize supply chain distribution using linear programming.
    
    Args:
        suppliers: List of suppliers with id, capacity, and cost_per_unit
        customers: List of customers with id and demand
        transport_costs: Dictionary with transport costs (key format: "supplier_index_customer_index")
    
    Returns:
        Optimization result with solution, objective value, status, and solve time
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
        
        # Supply constraints
        for i, supplier in enumerate(suppliers):
            solver.Add(sum(x[i,j] for j in range(len(customers))) <= supplier["capacity"])
        
        # Demand constraints  
        for j, customer in enumerate(customers):
            solver.Add(sum(x[i,j] for i in range(len(suppliers))) >= customer["demand"])
        
        # Objective function
        objective = solver.Objective()
        for i in range(len(suppliers)):
            for j in range(len(customers)):
                cost = transport_costs.get(f"{i}_{j}", 0)
                objective.SetCoefficient(x[i,j], cost)
        objective.SetMinimization()
        
        # Solve
        status = solver.Solve()
        solve_time = time.time() - start_time
        
        # Extract solution
        solution = {}
        if status == pywraplp.Solver.OPTIMAL:
            for i in range(len(suppliers)):
                for j in range(len(customers)):
                    if x[i,j].solution_value() > 0:
                        solution[f"supplier_{i}_to_customer_{j}"] = x[i,j].solution_value()
        
        return {
            "solution": solution,
            "objective_value": solver.Objective().Value() if status == pywraplp.Solver.OPTIMAL else 0,
            "status": "optimal" if status == pywraplp.Solver.OPTIMAL else "infeasible",
            "solve_time": solve_time,
            "metadata": {
                "num_suppliers": len(suppliers),
                "num_customers": len(customers),
                "total_supply": sum(s["capacity"] for s in suppliers),
                "total_demand": sum(c["demand"] for c in customers)
            }
        }
    except Exception as e:
        return {"error": str(e), "status": "error", "solve_time": time.time() - start_time}

# VEHICLE ROUTING PROBLEM TOOL
@mcp.tool()
def solve_vehicle_routing(
    locations: list,
    vehicle_capacities: list,
    demands: list,
    depot_index: int = 0
) -> dict:
    """
    Solve Vehicle Routing Problem with capacity constraints.
    
    Args:
        locations: List of [x, y] coordinates for each location
        vehicle_capacities: List of capacity limits for each vehicle
        demands: List of demands at each location (depot should be 0)
        depot_index: Index of the depot location (default: 0)
    
    Returns:
        Optimization result with routes, total distance, and solve time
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
                
                while not routing.IsEnd(index):
                    node_index = manager.IndexToNode(index)
                    route.append({
                        "location_index": node_index,
                        "coordinates": locations[node_index],
                        "demand": demands[node_index]
                    })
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
                    "load": route_load
                })
                
                total_distance += route_distance
                total_load += route_load
            
            return {
                "solution": {
                    "routes": routes,
                    "total_distance": total_distance,
                    "total_load": total_load
                },
                "objective_value": total_distance,
                "status": "optimal",
                "solve_time": solve_time,
                "metadata": {
                    "num_locations": len(locations),
                    "num_vehicles": len(vehicle_capacities),
                    "depot_index": depot_index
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

# TRAVELING SALESMAN PROBLEM TOOL
@mcp.tool()
def solve_tsp(locations: list, start_index: int = 0) -> dict:
    """
    Solve Traveling Salesman Problem to find shortest route.
    
    Args:
        locations: List of [x, y] coordinates for each location
        start_index: Starting location index (default: 0)
    
    Returns:
        Optimization result with route, total distance, and solve time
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
        manager = pywrapcp.RoutingIndexManager(len(locations), 1, start_index)
        routing = pywrapcp.RoutingModel(manager)
        
        # Distance callback
        def distance_callback(from_index, to_index):
            from_node = manager.IndexToNode(from_index)
            to_node = manager.IndexToNode(to_index)
            return distance_matrix[from_node][to_node]
        
        transit_callback_index = routing.RegisterTransitCallback(distance_callback)
        routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
        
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
            index = routing.Start(0)
            route = []
            total_distance = 0
            
            while not routing.IsEnd(index):
                node_index = manager.IndexToNode(index)
                route.append({
                    "location_index": node_index,
                    "coordinates": locations[node_index]
                })
                previous_index = index
                index = solution.Value(routing.NextVar(index))
                total_distance += routing.GetArcCostForVehicle(previous_index, index, 0)
            
            # Add starting point at end to complete the tour
            node_index = manager.IndexToNode(index)
            route.append({
                "location_index": node_index,
                "coordinates": locations[node_index]
            })
            
            return {
                "solution": {
                    "route": route,
                    "total_distance": total_distance
                },
                "objective_value": total_distance,
                "status": "optimal",
                "solve_time": solve_time,
                "metadata": {
                    "num_locations": len(locations),
                    "start_index": start_index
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

# JOB SCHEDULING OPTIMIZATION TOOL
@mcp.tool()
def optimize_job_scheduling(
    jobs: list,
    machines: list,
    processing_times: dict
) -> dict:
    """
    Solve job shop scheduling problem to minimize makespan.

    Args:
        jobs: List of job identifiers
        machines: List of machine identifiers
        processing_times: Dictionary with processing times (key format: "job,machine" or "job_machine")

    Returns:
        Optimization result with schedule, makespan, and solve time
    """
    start_time = time.time()

    try:
        # Create the model
        model = pywrapcp.Solver("JobShop")

        # Create variables
        all_tasks = {}
        machine_to_jobs = {}

        for job_id, job in enumerate(jobs):
            for machine_id, machine in enumerate(machines):
                # Try different key formats for processing times
                key_formats = [f"{job},{machine}", f"{job}_{machine}", f"{job_id},{machine_id}", f"{job_id}_{machine_id}"]
                duration = 0
                for key_format in key_formats:
                    if key_format in processing_times:
                        duration = processing_times[key_format]
                        break

                if duration > 0:
                    task = model.FixedDurationIntervalVar(
                        0, 1000000, duration, False, f"job_{job}_machine_{machine}")
                    all_tasks[job_id, machine_id] = task

                    if machine_id not in machine_to_jobs:
                        machine_to_jobs[machine_id] = []
                    machine_to_jobs[machine_id].append(task)

        # Add disjunctive constraints for machines
        for machine_id in machine_to_jobs:
            model.Add(model.DisjunctiveConstraint(machine_to_jobs[machine_id], f"machine_{machine_id}"))

        # Precedence constraints (jobs must be processed in order)
        for job_id in range(len(jobs)):
            for machine_id in range(len(machines) - 1):
                if (job_id, machine_id) in all_tasks and (job_id, machine_id + 1) in all_tasks:
                    model.Add(all_tasks[job_id, machine_id].EndExpr() <=
                             all_tasks[job_id, machine_id + 1].StartExpr())

        # Objective: minimize makespan
        makespan = model.Max([all_tasks[job_id, machine_id].EndExpr()
                             for job_id, machine_id in all_tasks])
        objective = model.Minimize(makespan, 1)

        # Create search
        db = model.Phase([all_tasks[job_id, machine_id] for job_id, machine_id in all_tasks],
                        model.INTERVAL_DEFAULT)

        # Solve
        model.NewSearch(db, [objective])

        solution = {}
        if model.NextSolution():
            schedule = {}
            for job_id, job in enumerate(jobs):
                schedule[job] = {}
                for machine_id, machine in enumerate(machines):
                    if (job_id, machine_id) in all_tasks:
                        task = all_tasks[job_id, machine_id]
                        schedule[job][machine] = {
                            "start_time": task.StartMin(),
                            "end_time": task.EndMin(),
                            "duration": task.DurationMin()
                        }

            solution = {
                "schedule": schedule,
                "makespan": makespan.Min()
            }
            status = "optimal"
        else:
            status = "no_solution_found"

        model.EndSearch()
        solve_time = time.time() - start_time

        return {
            "solution": solution,
            "objective_value": solution.get("makespan", 0) if solution else 0,
            "status": status,
            "solve_time": solve_time,
            "metadata": {
                "num_jobs": len(jobs),
                "num_machines": len(machines),
                "total_tasks": len(all_tasks)
            }
        }

    except Exception as e:
        return {"error": str(e), "status": "error", "solve_time": time.time() - start_time}

# RESOURCES - Dynamic optimization reports
@mcp.resource("optimization-report://{optimizer_type}")
def get_optimization_report(optimizer_type: str) -> str:
    """Get a detailed report about an optimization type"""
    reports = {
        "supply_chain": """
# Supply Chain Optimization Report

## Overview
This optimizer solves distribution problems using linear programming to minimize total transportation costs while satisfying supply and demand constraints.

## Use Cases
- Distribution network optimization
- Warehouse allocation
- Manufacturing supply planning
- Logistics cost minimization

## Input Requirements
- Suppliers: capacity and cost per unit
- Customers: demand requirements  
- Transport costs: cost matrix between suppliers and customers

## Algorithm
Uses SCIP (Solving Constraint Integer Programs) solver for linear programming optimization.
        """,
        "vehicle_routing": """
# Vehicle Routing Problem Report

## Overview
Solves the Vehicle Routing Problem (VRP) with capacity constraints to find optimal routes for a fleet of vehicles.

## Use Cases
- Delivery route optimization
- Service technician scheduling
- School bus routing
- Waste collection optimization

## Input Requirements
- Locations: coordinates of all stops
- Vehicle capacities: maximum load for each vehicle
- Demands: required service/delivery at each location

## Algorithm
Uses Google OR-Tools constraint programming with guided local search metaheuristic.
        """,
        "tsp": """
# Traveling Salesman Problem Report

## Overview
Finds the shortest possible route that visits each location exactly once and returns to the starting point.

## Use Cases
- Sales route planning
- Circuit board drilling
- DNA sequencing
- Tour planning

## Input Requirements
- Locations: coordinates of all points to visit
- Start index: starting location (optional)

## Algorithm
Uses constraint programming with path cheapest arc heuristic and guided local search.
        """,
        "job_scheduling": """
# Job Shop Scheduling Report

## Overview
Solves job shop scheduling problems to minimize makespan (total completion time) while respecting machine availability and job precedence constraints.

## Use Cases
- Manufacturing scheduling
- Project task scheduling
- Resource allocation
- Production planning

## Input Requirements
- Jobs: list of job identifiers
- Machines: list of machine identifiers
- Processing times: time required for each job on each machine

## Algorithm
Uses constraint programming with disjunctive constraints and interval variables to model the scheduling problem.
        """
    }
    
    return reports.get(optimizer_type, f"No report available for optimizer type: {optimizer_type}")

# Run the server
if __name__ == "__main__":
    mcp.run(transport="stdio")
