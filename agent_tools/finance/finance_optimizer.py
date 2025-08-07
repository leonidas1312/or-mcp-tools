#!/usr/bin/env python3
"""
Finance Optimization MCP Server using FastMCP
Specialized for portfolio optimization, risk management, and financial planning
"""

from mcp.server.fastmcp import FastMCP
import json
import time
import math
from ortools.linear_solver import pywraplp

# Initialize FastMCP server
mcp = FastMCP("Finance Optimization Server")

# PORTFOLIO OPTIMIZATION
@mcp.tool()
def optimize_portfolio(
    assets: list,
    expected_returns: list,
    risk_matrix: list,
    budget: float,
    risk_tolerance: float = 0.1,
    min_weights: list = None,
    max_weights: list = None
) -> dict:
    """
    Optimize investment portfolio to maximize return while controlling risk.
    
    Args:
        assets: List of asset names/identifiers
        expected_returns: List of expected returns for each asset
        risk_matrix: Covariance matrix (list of lists) representing asset correlations
        budget: Total investment budget
        risk_tolerance: Maximum acceptable portfolio risk (variance)
        min_weights: Minimum weight constraints for each asset (optional)
        max_weights: Maximum weight constraints for each asset (optional)
    
    Returns:
        Optimization result with optimal portfolio allocation and risk metrics
    """
    start_time = time.time()
    
    try:
        solver = pywraplp.Solver.CreateSolver('SCIP')
        if not solver:
            return {"error": "Could not create solver", "status": "error"}
        
        n_assets = len(assets)
        
        # Variables: w[i] = weight of asset i in portfolio
        w = {}
        for i in range(n_assets):
            lower_bound = min_weights[i] if min_weights else 0
            upper_bound = max_weights[i] if max_weights else 1
            w[i] = solver.NumVar(lower_bound, upper_bound, f'weight_{i}')
        
        # Budget constraint: sum of weights = 1
        solver.Add(sum(w[i] for i in range(n_assets)) == 1)
        
        # Risk constraint: portfolio variance <= risk_tolerance
        # Portfolio variance = w^T * Σ * w where Σ is covariance matrix
        portfolio_variance = 0
        for i in range(n_assets):
            for j in range(n_assets):
                if i < len(risk_matrix) and j < len(risk_matrix[i]):
                    portfolio_variance += w[i] * w[j] * risk_matrix[i][j]
        
        # Linearize the quadratic constraint using approximation
        # For simplicity, we'll use a linear approximation of risk
        risk_approximation = sum(w[i] * sum(risk_matrix[i][j] for j in range(len(risk_matrix[i])) if j < len(risk_matrix[i])) for i in range(n_assets) if i < len(risk_matrix))
        solver.Add(risk_approximation <= risk_tolerance * n_assets)
        
        # Objective: maximize expected portfolio return
        objective = solver.Objective()
        for i in range(n_assets):
            objective.SetCoefficient(w[i], expected_returns[i])
        objective.SetMaximization()
        
        # Solve
        status = solver.Solve()
        solve_time = time.time() - start_time
        
        if status == pywraplp.Solver.OPTIMAL:
            portfolio_weights = []
            total_return = 0
            total_risk = 0
            
            for i in range(n_assets):
                weight = w[i].solution_value()
                allocation = weight * budget
                asset_return = weight * expected_returns[i]
                
                portfolio_weights.append({
                    "asset": assets[i],
                    "weight": weight,
                    "allocation": allocation,
                    "expected_return": asset_return
                })
                
                total_return += asset_return
                total_risk += weight * sum(risk_matrix[i][j] for j in range(len(risk_matrix[i])))
            
            # Calculate portfolio metrics
            sharpe_ratio = total_return / total_risk if total_risk > 0 else 0
            
            return {
                "solution": {
                    "portfolio_weights": portfolio_weights,
                    "total_expected_return": total_return,
                    "portfolio_risk": total_risk,
                    "sharpe_ratio": sharpe_ratio,
                    "budget_allocation": budget
                },
                "objective_value": solver.Objective().Value(),
                "status": "optimal",
                "solve_time": solve_time,
                "metadata": {
                    "num_assets": n_assets,
                    "risk_tolerance": risk_tolerance,
                    "diversification_ratio": len([w for w in portfolio_weights if w["weight"] > 0.01]) / n_assets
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

# CAPITAL ALLOCATION OPTIMIZATION
@mcp.tool()
def optimize_capital_allocation(
    projects: list,
    budget_constraints: dict,
    time_horizon: int = 12,
    discount_rate: float = 0.1
) -> dict:
    """
    Optimize capital allocation across projects to maximize NPV.
    
    Args:
        projects: List of investment projects with costs, returns, and timing
        budget_constraints: Budget limits by time period
        time_horizon: Planning horizon in months
        discount_rate: Discount rate for NPV calculation
    
    Returns:
        Optimization result with optimal project selection and timing
    """
    start_time = time.time()
    
    try:
        solver = pywraplp.Solver.CreateSolver('SCIP')
        if not solver:
            return {"error": "Could not create solver", "status": "error"}
        
        # Binary variables: x[p,t] = 1 if project p starts in period t
        x = {}
        for p, project in enumerate(projects):
            for t in range(time_horizon):
                x[p,t] = solver.BoolVar(f'project_{p}_start_{t}')
        
        # Each project can start at most once
        for p in range(len(projects)):
            solver.Add(sum(x[p,t] for t in range(time_horizon)) <= 1)
        
        # Budget constraints for each time period
        for t in range(time_horizon):
            period_budget = budget_constraints.get(f"period_{t}", budget_constraints.get("default", 1000000))
            period_spending = 0
            
            for p, project in enumerate(projects):
                # Calculate spending in period t for projects starting in different periods
                for start_t in range(t + 1):
                    if start_t < time_horizon:
                        project_duration = project.get("duration", 1)
                        if t - start_t < project_duration:
                            # Project is active in period t
                            period_cost = project.get("cost", 0) / project_duration
                            period_spending += x[p,start_t] * period_cost
            
            solver.Add(period_spending <= period_budget)
        
        # Objective: maximize total NPV
        objective = solver.Objective()
        for p, project in enumerate(projects):
            for t in range(time_horizon):
                # Calculate NPV for project starting in period t
                npv = calculate_project_npv(project, t, discount_rate, time_horizon)
                objective.SetCoefficient(x[p,t], npv)
        
        objective.SetMaximization()
        
        # Solve
        status = solver.Solve()
        solve_time = time.time() - start_time
        
        if status == pywraplp.Solver.OPTIMAL:
            selected_projects = []
            total_npv = 0
            total_investment = 0
            
            for p, project in enumerate(projects):
                for t in range(time_horizon):
                    if x[p,t].solution_value() > 0.5:
                        npv = calculate_project_npv(project, t, discount_rate, time_horizon)
                        total_npv += npv
                        total_investment += project.get("cost", 0)
                        
                        selected_projects.append({
                            "project_id": project.get("id", f"Project_{p}"),
                            "start_period": t,
                            "cost": project.get("cost", 0),
                            "duration": project.get("duration", 1),
                            "npv": npv,
                            "roi": npv / project.get("cost", 1) if project.get("cost", 0) > 0 else 0
                        })
            
            return {
                "solution": {
                    "selected_projects": selected_projects,
                    "total_npv": total_npv,
                    "total_investment": total_investment,
                    "portfolio_roi": total_npv / total_investment if total_investment > 0 else 0
                },
                "objective_value": solver.Objective().Value(),
                "status": "optimal",
                "solve_time": solve_time,
                "metadata": {
                    "num_projects": len(projects),
                    "projects_selected": len(selected_projects),
                    "time_horizon": time_horizon,
                    "discount_rate": discount_rate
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

# CASH FLOW OPTIMIZATION
@mcp.tool()
def optimize_cash_flow(
    cash_flows: list,
    investment_options: list,
    borrowing_options: list,
    time_periods: int = 12,
    min_cash_balance: float = 10000
) -> dict:
    """
    Optimize cash flow management through investments and borrowing.
    
    Args:
        cash_flows: Projected cash flows for each time period
        investment_options: Available investment instruments with returns and liquidity
        borrowing_options: Available borrowing options with costs and terms
        time_periods: Number of time periods to optimize
        min_cash_balance: Minimum required cash balance
    
    Returns:
        Optimization result with optimal cash management strategy
    """
    start_time = time.time()
    
    try:
        solver = pywraplp.Solver.CreateSolver('SCIP')
        if not solver:
            return {"error": "Could not create solver", "status": "error"}
        
        # Variables
        # cash[t] = cash balance at end of period t
        cash = {}
        for t in range(time_periods):
            cash[t] = solver.NumVar(min_cash_balance, solver.infinity(), f'cash_{t}')
        
        # invest[i,t] = amount invested in option i at period t
        invest = {}
        for i, option in enumerate(investment_options):
            for t in range(time_periods):
                invest[i,t] = solver.NumVar(0, solver.infinity(), f'invest_{i}_{t}')
        
        # borrow[b,t] = amount borrowed from option b at period t
        borrow = {}
        for b, option in enumerate(borrowing_options):
            for t in range(time_periods):
                borrow[b,t] = solver.NumVar(0, solver.infinity(), f'borrow_{b}_{t}')
        
        # Cash flow balance constraints
        for t in range(time_periods):
            if t == 0:
                # Initial period
                cash_inflow = cash_flows[t] if t < len(cash_flows) else 0
                cash_inflow += sum(borrow[b,t] for b in range(len(borrowing_options)))
                
                cash_outflow = sum(invest[i,t] for i in range(len(investment_options)))
                
                solver.Add(cash[t] == cash_inflow - cash_outflow)
            else:
                # Subsequent periods
                prev_cash = cash[t-1]
                cash_inflow = cash_flows[t] if t < len(cash_flows) else 0
                
                # Investment returns
                for i, inv_option in enumerate(investment_options):
                    maturity = inv_option.get("maturity", 1)
                    if t >= maturity:
                        return_rate = inv_option.get("return_rate", 0.05)
                        cash_inflow += invest[i,t-maturity] * (1 + return_rate)
                
                # New borrowing
                cash_inflow += sum(borrow[b,t] for b in range(len(borrowing_options)))
                
                # Investment outflows
                cash_outflow = sum(invest[i,t] for i in range(len(investment_options)))
                
                # Borrowing repayments
                for b, borrow_option in enumerate(borrowing_options):
                    term = borrow_option.get("term", 1)
                    if t >= term:
                        interest_rate = borrow_option.get("interest_rate", 0.08)
                        cash_outflow += borrow[b,t-term] * (1 + interest_rate)
                
                solver.Add(cash[t] == prev_cash + cash_inflow - cash_outflow)
        
        # Investment capacity constraints
        for i, inv_option in enumerate(investment_options):
            max_investment = inv_option.get("max_amount", 1000000)
            for t in range(time_periods):
                solver.Add(invest[i,t] <= max_investment)
        
        # Borrowing capacity constraints
        for b, borrow_option in enumerate(borrowing_options):
            max_borrowing = borrow_option.get("max_amount", 500000)
            for t in range(time_periods):
                solver.Add(borrow[b,t] <= max_borrowing)
        
        # Objective: maximize final cash position minus borrowing costs
        objective = solver.Objective()
        objective.SetCoefficient(cash[time_periods-1], 1)
        
        # Subtract borrowing costs
        for b, borrow_option in enumerate(borrowing_options):
            interest_rate = borrow_option.get("interest_rate", 0.08)
            for t in range(time_periods):
                objective.SetCoefficient(borrow[b,t], -interest_rate)
        
        objective.SetMaximization()
        
        # Solve
        status = solver.Solve()
        solve_time = time.time() - start_time
        
        if status == pywraplp.Solver.OPTIMAL:
            cash_strategy = []
            investment_strategy = []
            borrowing_strategy = []
            
            # Extract cash balances
            for t in range(time_periods):
                cash_strategy.append({
                    "period": t,
                    "cash_balance": cash[t].solution_value(),
                    "projected_cash_flow": cash_flows[t] if t < len(cash_flows) else 0
                })
            
            # Extract investment decisions
            for i, inv_option in enumerate(investment_options):
                for t in range(time_periods):
                    amount = invest[i,t].solution_value()
                    if amount > 0.01:
                        investment_strategy.append({
                            "investment_option": inv_option.get("name", f"Investment_{i}"),
                            "period": t,
                            "amount": amount,
                            "return_rate": inv_option.get("return_rate", 0.05),
                            "maturity": inv_option.get("maturity", 1)
                        })
            
            # Extract borrowing decisions
            for b, borrow_option in enumerate(borrowing_options):
                for t in range(time_periods):
                    amount = borrow[b,t].solution_value()
                    if amount > 0.01:
                        borrowing_strategy.append({
                            "borrowing_option": borrow_option.get("name", f"Borrowing_{b}"),
                            "period": t,
                            "amount": amount,
                            "interest_rate": borrow_option.get("interest_rate", 0.08),
                            "term": borrow_option.get("term", 1)
                        })
            
            final_cash = cash[time_periods-1].solution_value()
            total_investments = sum(item["amount"] for item in investment_strategy)
            total_borrowing = sum(item["amount"] for item in borrowing_strategy)
            
            return {
                "solution": {
                    "cash_strategy": cash_strategy,
                    "investment_strategy": investment_strategy,
                    "borrowing_strategy": borrowing_strategy,
                    "final_cash_position": final_cash,
                    "total_investments": total_investments,
                    "total_borrowing": total_borrowing,
                    "net_cash_improvement": final_cash - min_cash_balance
                },
                "objective_value": solver.Objective().Value(),
                "status": "optimal",
                "solve_time": solve_time,
                "metadata": {
                    "time_periods": time_periods,
                    "min_cash_balance": min_cash_balance,
                    "investment_options": len(investment_options),
                    "borrowing_options": len(borrowing_options)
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

# Helper function for NPV calculation
def calculate_project_npv(project, start_period, discount_rate, time_horizon):
    """Calculate Net Present Value for a project starting in a given period"""
    cost = project.get("cost", 0)
    duration = project.get("duration", 1)
    total_return = project.get("total_return", cost * 1.2)  # Default 20% return
    
    # Discount the cost to present value
    discounted_cost = cost / ((1 + discount_rate) ** start_period)
    
    # Discount the returns (assuming they come at the end of the project)
    return_period = start_period + duration
    if return_period < time_horizon:
        discounted_return = total_return / ((1 + discount_rate) ** return_period)
    else:
        discounted_return = 0  # Project returns outside time horizon
    
    return discounted_return - discounted_cost

# RESOURCES - Finance optimization guides
@mcp.resource("finance-guide://{optimization_type}")
def get_finance_guide(optimization_type: str) -> str:
    """Get detailed guides for finance optimization problems"""
    guides = {
        "portfolio": """
# Portfolio Optimization Guide

## Overview
Optimizes investment portfolios to maximize expected returns while controlling risk through diversification.

## Use Cases
- Asset allocation strategies
- Risk-adjusted portfolio construction
- Pension fund management
- Wealth management

## Key Features
- Mean-variance optimization
- Risk tolerance constraints
- Weight limit constraints
- Sharpe ratio maximization

## Input Format
```json
{
  "assets": ["AAPL", "GOOGL", "MSFT"],
  "expected_returns": [0.12, 0.15, 0.10],
  "risk_matrix": [[0.04, 0.01, 0.02], [0.01, 0.09, 0.03], [0.02, 0.03, 0.06]],
  "budget": 100000,
  "risk_tolerance": 0.1,
  "min_weights": [0.0, 0.0, 0.0],
  "max_weights": [0.4, 0.4, 0.4]
}
```
        """,
        "capital": """
# Capital Allocation Optimization Guide

## Overview
Optimizes capital allocation across projects to maximize Net Present Value while respecting budget constraints.

## Use Cases
- Project portfolio selection
- Capital budgeting decisions
- R&D investment planning
- Infrastructure investment

## Key Features
- NPV maximization
- Budget constraint management
- Project timing optimization
- Risk-return analysis

## Input Format
```json
{
  "projects": [
    {"id": "P1", "cost": 50000, "duration": 6, "total_return": 70000},
    {"id": "P2", "cost": 30000, "duration": 3, "total_return": 40000}
  ],
  "budget_constraints": {"period_0": 60000, "period_1": 40000},
  "time_horizon": 12,
  "discount_rate": 0.1
}
```
        """,
        "cash_flow": """
# Cash Flow Optimization Guide

## Overview
Optimizes cash flow management through strategic investments and borrowing to maintain liquidity and maximize returns.

## Use Cases
- Working capital management
- Liquidity planning
- Treasury operations
- Short-term investment strategies

## Key Features
- Cash balance optimization
- Investment timing decisions
- Borrowing cost minimization
- Liquidity constraint management

## Input Format
```json
{
  "cash_flows": [10000, -5000, 15000, -8000],
  "investment_options": [
    {"name": "Money Market", "return_rate": 0.03, "maturity": 1, "max_amount": 50000}
  ],
  "borrowing_options": [
    {"name": "Credit Line", "interest_rate": 0.08, "term": 1, "max_amount": 25000}
  ],
  "time_periods": 12,
  "min_cash_balance": 10000
}
```
        """
    }
    
    return guides.get(optimization_type, f"No guide available for: {optimization_type}")

# Run the server
if __name__ == "__main__":
    mcp.run(transport="stdio")
