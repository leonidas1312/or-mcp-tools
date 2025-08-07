#!/usr/bin/env python3
"""
Healthcare Optimization MCP Server using FastMCP
Specialized for hospital operations, staff scheduling, and resource allocation
"""

from mcp.server.fastmcp import FastMCP
import json
import time
import math
from ortools.linear_solver import pywraplp
from ortools.constraint_solver import pywrapcp

# Initialize FastMCP server
mcp = FastMCP("Healthcare Optimization Server")

# NURSE SCHEDULING OPTIMIZATION
@mcp.tool()
def optimize_nurse_scheduling(
    nurses: list,
    shifts: list,
    departments: list,
    time_horizon: int = 7,
    min_coverage: dict = None,
    max_hours_per_nurse: int = 40
) -> dict:
    """
    Optimize nurse scheduling to ensure adequate coverage while respecting constraints.
    
    Args:
        nurses: List of nurses with skills, availability, and preferences
        shifts: List of shifts with start/end times and requirements
        departments: List of departments with specific staffing needs
        time_horizon: Scheduling horizon in days
        min_coverage: Minimum nurse coverage requirements by department and shift
        max_hours_per_nurse: Maximum hours per nurse per week
    
    Returns:
        Optimization result with optimal nurse schedule and coverage metrics
    """
    start_time = time.time()
    
    try:
        solver = pywraplp.Solver.CreateSolver('SCIP')
        if not solver:
            return {"error": "Could not create solver", "status": "error"}
        
        # Binary variables: x[n,s,d,t] = 1 if nurse n works shift s in department d on day t
        x = {}
        for n, nurse in enumerate(nurses):
            for s, shift in enumerate(shifts):
                for d, dept in enumerate(departments):
                    for t in range(time_horizon):
                        x[n,s,d,t] = solver.BoolVar(f'nurse_{n}_shift_{s}_dept_{d}_day_{t}')
        
        # Each nurse can work at most one shift per day
        for n in range(len(nurses)):
            for t in range(time_horizon):
                solver.Add(sum(x[n,s,d,t] for s in range(len(shifts)) 
                              for d in range(len(departments))) <= 1)
        
        # Minimum coverage constraints
        if min_coverage:
            for d, dept in enumerate(departments):
                for s, shift in enumerate(shifts):
                    for t in range(time_horizon):
                        min_nurses = min_coverage.get(f"{dept['name']}_{shift['name']}", 1)
                        solver.Add(sum(x[n,s,d,t] for n in range(len(nurses))) >= min_nurses)
        
        # Maximum hours per nurse constraint
        for n, nurse in enumerate(nurses):
            total_hours = sum(x[n,s,d,t] * shifts[s].get("duration", 8)
                             for s in range(len(shifts))
                             for d in range(len(departments))
                             for t in range(time_horizon))
            solver.Add(total_hours <= max_hours_per_nurse)
        
        # Nurse availability constraints
        for n, nurse in enumerate(nurses):
            unavailable_days = nurse.get("unavailable_days", [])
            for t in unavailable_days:
                if t < time_horizon:
                    solver.Add(sum(x[n,s,d,t] for s in range(len(shifts)) 
                                  for d in range(len(departments))) == 0)
        
        # Skill matching constraints
        for n, nurse in enumerate(nurses):
            nurse_skills = set(nurse.get("skills", []))
            for d, dept in enumerate(departments):
                required_skills = set(dept.get("required_skills", []))
                if required_skills and not nurse_skills.intersection(required_skills):
                    # Nurse doesn't have required skills for this department
                    solver.Add(sum(x[n,s,d,t] for s in range(len(shifts))
                                  for t in range(time_horizon)) == 0)
        
        # Objective: maximize nurse satisfaction and minimize overtime
        objective = solver.Objective()
        for n, nurse in enumerate(nurses):
            for s, shift in enumerate(shifts):
                for d, dept in enumerate(departments):
                    for t in range(time_horizon):
                        # Preference score (higher is better)
                        pref_score = nurse.get("preferences", {}).get(f"{dept['name']}_{shift['name']}", 5)
                        objective.SetCoefficient(x[n,s,d,t], pref_score)
        
        objective.SetMaximization()
        
        # Solve
        status = solver.Solve()
        solve_time = time.time() - start_time
        
        if status == pywraplp.Solver.OPTIMAL:
            schedule = []
            coverage_stats = {}
            nurse_hours = {}
            
            for n, nurse in enumerate(nurses):
                nurse_hours[nurse["name"]] = 0
                for s, shift in enumerate(shifts):
                    for d, dept in enumerate(departments):
                        for t in range(time_horizon):
                            if x[n,s,d,t].solution_value() > 0.5:
                                hours = shifts[s].get("duration", 8)
                                nurse_hours[nurse["name"]] += hours
                                
                                schedule.append({
                                    "nurse_name": nurse["name"],
                                    "shift_name": shift["name"],
                                    "department": dept["name"],
                                    "day": t,
                                    "start_time": shift.get("start_time", "08:00"),
                                    "end_time": shift.get("end_time", "16:00"),
                                    "hours": hours
                                })
            
            # Calculate coverage statistics
            for d, dept in enumerate(departments):
                for s, shift in enumerate(shifts):
                    coverage_key = f"{dept['name']}_{shift['name']}"
                    coverage_stats[coverage_key] = []
                    for t in range(time_horizon):
                        nurses_assigned = sum(x[n,s,d,t].solution_value() 
                                            for n in range(len(nurses)))
                        coverage_stats[coverage_key].append(int(nurses_assigned))
            
            return {
                "solution": {
                    "schedule": schedule,
                    "nurse_hours": nurse_hours,
                    "coverage_statistics": coverage_stats,
                    "total_shifts_assigned": len(schedule)
                },
                "objective_value": solver.Objective().Value(),
                "status": "optimal",
                "solve_time": solve_time,
                "metadata": {
                    "num_nurses": len(nurses),
                    "num_shifts": len(shifts),
                    "num_departments": len(departments),
                    "time_horizon_days": time_horizon,
                    "average_hours_per_nurse": sum(nurse_hours.values()) / len(nurses) if nurses else 0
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

# OPERATING ROOM SCHEDULING
@mcp.tool()
def optimize_or_scheduling(
    surgeries: list,
    operating_rooms: list,
    surgeons: list,
    time_slots: list,
    equipment_requirements: dict = None
) -> dict:
    """
    Optimize operating room scheduling to maximize utilization and minimize delays.
    
    Args:
        surgeries: List of surgeries with duration, priority, and requirements
        operating_rooms: List of available operating rooms with capabilities
        surgeons: List of surgeons with specialties and availability
        time_slots: List of available time slots
        equipment_requirements: Equipment requirements for each surgery type
    
    Returns:
        Optimization result with optimal OR schedule and utilization metrics
    """
    start_time = time.time()
    
    try:
        solver = pywraplp.Solver.CreateSolver('SCIP')
        if not solver:
            return {"error": "Could not create solver", "status": "error"}
        
        # Binary variables: x[s,r,t,d] = 1 if surgery s is scheduled in room r at time t with surgeon d
        x = {}
        for s, surgery in enumerate(surgeries):
            for r, room in enumerate(operating_rooms):
                for t, time_slot in enumerate(time_slots):
                    for d, surgeon in enumerate(surgeons):
                        x[s,r,t,d] = solver.BoolVar(f'surgery_{s}_room_{r}_time_{t}_surgeon_{d}')
        
        # Each surgery must be scheduled exactly once
        for s in range(len(surgeries)):
            solver.Add(sum(x[s,r,t,d] for r in range(len(operating_rooms))
                          for t in range(len(time_slots))
                          for d in range(len(surgeons))) == 1)
        
        # Room capacity constraints (one surgery per room per time slot)
        for r in range(len(operating_rooms)):
            for t in range(len(time_slots)):
                solver.Add(sum(x[s,r,t,d] for s in range(len(surgeries))
                              for d in range(len(surgeons))) <= 1)
        
        # Surgeon availability constraints (one surgery per surgeon per time slot)
        for d in range(len(surgeons)):
            for t in range(len(time_slots)):
                solver.Add(sum(x[s,r,t,d] for s in range(len(surgeries))
                              for r in range(len(operating_rooms))) <= 1)
        
        # Surgeon specialty matching
        for s, surgery in enumerate(surgeries):
            required_specialty = surgery.get("specialty", "general")
            for d, surgeon in enumerate(surgeons):
                surgeon_specialties = surgeon.get("specialties", ["general"])
                if required_specialty not in surgeon_specialties:
                    solver.Add(sum(x[s,r,t,d] for r in range(len(operating_rooms))
                                  for t in range(len(time_slots))) == 0)
        
        # Room capability matching
        for s, surgery in enumerate(surgeries):
            required_capabilities = set(surgery.get("required_capabilities", []))
            for r, room in enumerate(operating_rooms):
                room_capabilities = set(room.get("capabilities", []))
                if not required_capabilities.issubset(room_capabilities):
                    solver.Add(sum(x[s,r,t,d] for t in range(len(time_slots))
                                  for d in range(len(surgeons))) == 0)
        
        # Surgery duration constraints
        for s, surgery in enumerate(surgeries):
            duration = surgery.get("duration", 2)  # hours
            for r in range(len(operating_rooms)):
                for d in range(len(surgeons)):
                    for t in range(len(time_slots) - duration + 1):
                        # If surgery starts at time t, block subsequent time slots
                        if x[s,r,t,d].solution_value() > 0.5:
                            for dt in range(1, duration):
                                if t + dt < len(time_slots):
                                    solver.Add(sum(x[other_s,r,t+dt,other_d] 
                                                  for other_s in range(len(surgeries))
                                                  for other_d in range(len(surgeons))) == 0)
        
        # Objective: maximize priority-weighted scheduling and minimize delays
        objective = solver.Objective()
        for s, surgery in enumerate(surgeries):
            priority = surgery.get("priority", 1)
            urgency_bonus = surgery.get("urgency_bonus", 0)
            
            for r in range(len(operating_rooms)):
                for t in range(len(time_slots)):
                    for d in range(len(surgeons)):
                        # Earlier time slots get higher scores
                        time_penalty = t * 0.1
                        score = priority + urgency_bonus - time_penalty
                        objective.SetCoefficient(x[s,r,t,d], score)
        
        objective.SetMaximization()
        
        # Solve
        status = solver.Solve()
        solve_time = time.time() - start_time
        
        if status == pywraplp.Solver.OPTIMAL:
            or_schedule = []
            room_utilization = {}
            surgeon_utilization = {}
            
            for s, surgery in enumerate(surgeries):
                for r, room in enumerate(operating_rooms):
                    for t, time_slot in enumerate(time_slots):
                        for d, surgeon in enumerate(surgeons):
                            if x[s,r,t,d].solution_value() > 0.5:
                                or_schedule.append({
                                    "surgery_id": surgery.get("id", f"Surgery_{s}"),
                                    "patient_id": surgery.get("patient_id", f"Patient_{s}"),
                                    "room_name": room.get("name", f"OR_{r}"),
                                    "surgeon_name": surgeon.get("name", f"Surgeon_{d}"),
                                    "time_slot": time_slot.get("start_time", f"Slot_{t}"),
                                    "duration": surgery.get("duration", 2),
                                    "priority": surgery.get("priority", 1),
                                    "specialty": surgery.get("specialty", "general")
                                })
                                
                                # Update utilization tracking
                                room_key = room.get("name", f"OR_{r}")
                                if room_key not in room_utilization:
                                    room_utilization[room_key] = 0
                                room_utilization[room_key] += surgery.get("duration", 2)
                                
                                surgeon_key = surgeon.get("name", f"Surgeon_{d}")
                                if surgeon_key not in surgeon_utilization:
                                    surgeon_utilization[surgeon_key] = 0
                                surgeon_utilization[surgeon_key] += surgery.get("duration", 2)
            
            # Calculate utilization percentages
            total_available_hours = len(time_slots) * len(operating_rooms)
            total_scheduled_hours = sum(item["duration"] for item in or_schedule)
            overall_utilization = (total_scheduled_hours / total_available_hours * 100) if total_available_hours > 0 else 0
            
            return {
                "solution": {
                    "or_schedule": or_schedule,
                    "room_utilization": room_utilization,
                    "surgeon_utilization": surgeon_utilization,
                    "overall_utilization_percent": overall_utilization,
                    "total_surgeries_scheduled": len(or_schedule)
                },
                "objective_value": solver.Objective().Value(),
                "status": "optimal",
                "solve_time": solve_time,
                "metadata": {
                    "num_surgeries": len(surgeries),
                    "num_operating_rooms": len(operating_rooms),
                    "num_surgeons": len(surgeons),
                    "num_time_slots": len(time_slots),
                    "utilization_rate": overall_utilization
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

# RESOURCE ALLOCATION OPTIMIZATION
@mcp.tool()
def optimize_resource_allocation(
    resources: list,
    departments: list,
    demand_forecast: dict,
    budget_constraints: dict,
    time_periods: int = 12
) -> dict:
    """
    Optimize hospital resource allocation across departments and time periods.
    
    Args:
        resources: List of resources (equipment, supplies, staff) with costs
        departments: List of departments with resource needs
        demand_forecast: Forecasted demand for each resource by department and period
        budget_constraints: Budget limits by time period
        time_periods: Number of time periods to optimize
    
    Returns:
        Optimization result with optimal resource allocation plan
    """
    start_time = time.time()
    
    try:
        solver = pywraplp.Solver.CreateSolver('SCIP')
        if not solver:
            return {"error": "Could not create solver", "status": "error"}
        
        # Variables: x[r,d,t] = amount of resource r allocated to department d in period t
        x = {}
        for r, resource in enumerate(resources):
            for d, dept in enumerate(departments):
                for t in range(time_periods):
                    x[r,d,t] = solver.NumVar(0, solver.infinity(), f'resource_{r}_dept_{d}_period_{t}')
        
        # Budget constraints for each time period
        for t in range(time_periods):
            period_budget = budget_constraints.get(f"period_{t}", budget_constraints.get("default", 1000000))
            period_cost = sum(x[r,d,t] * resources[r].get("cost", 100)
                             for r in range(len(resources))
                             for d in range(len(departments)))
            solver.Add(period_cost <= period_budget)
        
        # Resource availability constraints
        for r, resource in enumerate(resources):
            max_available = resource.get("max_available", 1000)
            for t in range(time_periods):
                solver.Add(sum(x[r,d,t] for d in range(len(departments))) <= max_available)
        
        # Minimum demand satisfaction constraints
        for r, resource in enumerate(resources):
            for d, dept in enumerate(departments):
                for t in range(time_periods):
                    demand_key = f"{resource.get('name', f'Resource_{r}')}_{dept.get('name', f'Dept_{d}')}_period_{t}"
                    min_demand = demand_forecast.get(demand_key, 0)
                    solver.Add(x[r,d,t] >= min_demand)
        
        # Objective: maximize service level while minimizing costs
        objective = solver.Objective()
        for r, resource in enumerate(resources):
            for d, dept in enumerate(departments):
                for t in range(time_periods):
                    # Service level benefit (meeting demand)
                    demand_key = f"{resource.get('name', f'Resource_{r}')}_{dept.get('name', f'Dept_{d}')}_period_{t}"
                    demand = demand_forecast.get(demand_key, 0)
                    service_benefit = dept.get("priority", 1) * 100  # Higher priority departments get more weight
                    
                    # Cost penalty
                    cost_penalty = resources[r].get("cost", 100)
                    
                    # Net benefit
                    net_benefit = service_benefit - cost_penalty
                    objective.SetCoefficient(x[r,d,t], net_benefit)
        
        objective.SetMaximization()
        
        # Solve
        status = solver.Solve()
        solve_time = time.time() - start_time
        
        if status == pywraplp.Solver.OPTIMAL:
            allocation_plan = []
            department_allocations = {}
            resource_utilization = {}
            total_cost = 0
            
            for r, resource in enumerate(resources):
                resource_name = resource.get("name", f"Resource_{r}")
                resource_utilization[resource_name] = []
                
                for d, dept in enumerate(departments):
                    dept_name = dept.get("name", f"Department_{d}")
                    if dept_name not in department_allocations:
                        department_allocations[dept_name] = []
                    
                    for t in range(time_periods):
                        allocation = x[r,d,t].solution_value()
                        if allocation > 0.01:
                            cost = allocation * resource.get("cost", 100)
                            total_cost += cost
                            
                            allocation_plan.append({
                                "resource_name": resource_name,
                                "department": dept_name,
                                "period": t,
                                "allocation": allocation,
                                "cost": cost,
                                "resource_type": resource.get("type", "general")
                            })
                            
                            department_allocations[dept_name].append({
                                "resource": resource_name,
                                "period": t,
                                "allocation": allocation,
                                "cost": cost
                            })
                
                # Calculate resource utilization
                total_allocated = sum(x[r,d,t].solution_value() 
                                    for d in range(len(departments)) 
                                    for t in range(time_periods))
                max_possible = resource.get("max_available", 1000) * time_periods
                utilization_pct = (total_allocated / max_possible * 100) if max_possible > 0 else 0
                resource_utilization[resource_name] = utilization_pct
            
            return {
                "solution": {
                    "allocation_plan": allocation_plan,
                    "department_allocations": department_allocations,
                    "resource_utilization": resource_utilization,
                    "total_cost": total_cost,
                    "average_utilization": sum(resource_utilization.values()) / len(resource_utilization) if resource_utilization else 0
                },
                "objective_value": solver.Objective().Value(),
                "status": "optimal",
                "solve_time": solve_time,
                "metadata": {
                    "num_resources": len(resources),
                    "num_departments": len(departments),
                    "time_periods": time_periods,
                    "total_allocations": len(allocation_plan)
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

# RESOURCES - Healthcare optimization guides
@mcp.resource("healthcare-guide://{optimization_type}")
def get_healthcare_guide(optimization_type: str) -> str:
    """Get detailed guides for healthcare optimization problems"""
    guides = {
        "nurse_scheduling": """
# Nurse Scheduling Optimization Guide

## Overview
Optimizes nurse schedules to ensure adequate patient coverage while respecting nurse preferences and labor constraints.

## Use Cases
- Hospital shift scheduling
- Nurse-patient ratio optimization
- Skill-based assignments
- Work-life balance improvement

## Key Features
- Multi-shift, multi-department scheduling
- Skill and certification matching
- Preference optimization
- Coverage requirement enforcement

## Input Format
```json
{
  "nurses": [
    {"name": "Alice", "skills": ["ICU", "Emergency"], "unavailable_days": [0, 6], 
     "preferences": {"ICU_Night": 8, "Emergency_Day": 6}}
  ],
  "shifts": [{"name": "Day", "start_time": "07:00", "end_time": "19:00", "duration": 12}],
  "departments": [{"name": "ICU", "required_skills": ["ICU"]}],
  "min_coverage": {"ICU_Day": 3, "ICU_Night": 2},
  "max_hours_per_nurse": 40
}
```
        """,
        "or_scheduling": """
# Operating Room Scheduling Guide

## Overview
Optimizes surgical schedules to maximize OR utilization while respecting surgeon availability and equipment constraints.

## Use Cases
- Surgery scheduling optimization
- OR capacity planning
- Surgeon assignment
- Equipment allocation

## Key Features
- Multi-room, multi-surgeon coordination
- Specialty and capability matching
- Priority-based scheduling
- Duration and equipment constraints

## Input Format
```json
{
  "surgeries": [
    {"id": "S1", "duration": 3, "priority": 8, "specialty": "cardiac", 
     "required_capabilities": ["cardiac_monitor"]}
  ],
  "operating_rooms": [{"name": "OR1", "capabilities": ["cardiac_monitor", "imaging"]}],
  "surgeons": [{"name": "Dr. Smith", "specialties": ["cardiac", "general"]}],
  "time_slots": [{"start_time": "08:00", "duration": 2}]
}
```
        """,
        "resource_allocation": """
# Resource Allocation Optimization Guide

## Overview
Optimizes allocation of hospital resources across departments to maximize service levels while staying within budget.

## Use Cases
- Equipment distribution
- Supply chain optimization
- Staff allocation
- Budget planning

## Key Features
- Multi-resource, multi-department optimization
- Budget constraint management
- Demand forecasting integration
- Service level optimization

## Input Format
```json
{
  "resources": [
    {"name": "Ventilators", "cost": 5000, "max_available": 20, "type": "equipment"}
  ],
  "departments": [{"name": "ICU", "priority": 9}],
  "demand_forecast": {"Ventilators_ICU_period_0": 5},
  "budget_constraints": {"period_0": 100000, "default": 80000},
  "time_periods": 12
}
```
        """
    }
    
    return guides.get(optimization_type, f"No guide available for: {optimization_type}")

# Run the server
if __name__ == "__main__":
    mcp.run(transport="stdio")
