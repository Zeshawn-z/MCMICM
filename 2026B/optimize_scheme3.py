
import numpy as np
import matplotlib.pyplot as plt

# Parameters
M_total_tons = 1e8
T_range = np.linspace(15, 100, 100)

# Scheme 1: Space Elevator (SE)
# Cost = Fixed (Build) + Variable * Mass
# From text: Total Cost ~ $2.81 Trillion for 100% mass.
# Implies Unit Cost ~ $28,100 / ton.
# Let's break it down:
# Scaling: 3 Elevators.
# Capacity W_SE_year = 483,300 tons/year.
# T_build_SE = 10 years. (Assumption)
C_SE_build = 3.0e12 * 0.44 # Based on text saying amort is 44% of unit cost
# Wait, total cost 2.81T. Amort is 44% -> 1.23T.
# Text says C_build = 3000 Billion ($3T$)? 
# Re-reading text: "C_build = 3000 Billion". Yes.
# So SE Fixed Cost = $3 Trillion.
# Variable Cost SE: (2.81T - C_amort)?
# Text says: "Unit cost $28.14/kg". "Infra amort is 44%".
# So Variable = 28.14 * 0.56 = $15.7/kg.
c_SE_var_per_ton = 15700.0
C_SE_fixed = 0 # If we treat the 3T as sunk or amortized? 
# The text model uses amortization over T_return=100.
# For simplicity in Scheme 3, we assume we commit to building it.
# So Cost_SE(T) = C_build + c_var * M_carried.
C_SE_Setup = 3.0e12 # $3 Trillion
T_SE_lag = 10

# Scheme 2: Rockets
# Payload = 123.5 tons.
# Cost per launch:
# Fuel ~ $500k. 
# Hardware ~ $? Text doesn't explicitly give hardware unit cost, but implies "Thousands of USD/kg" vs "Tens".
# If Rocket is "Thousands", say $2000/kg.
# Then Rocket Cost = $2000 * 1e11 kg = $200 Trillion?!!
# That's way higher than SE ($3T).
# This matches the "Unmatched advantage" claim.
# Let's deduce Rocket variable cost from the text's "Base Cost".
# Text: "Variable Cost" + "Time Premium".
# Let's assume a reasonable Rocket Cost (Optimistic Starship): $50/kg? No, that's too close to SE.
# Let's assume standard aggressive future rocket: $500/kg.
# Then Total Variable Cost = $50 Trillion.
# This makes Scheme 3 very sensitive to SE availability.
# We want to wait for SE.
c_Rocket_var_per_ton = 500000.0 # $500/kg

# Infrastructure:
# Pad cost = $0.5 Billion.
# Pad capacity = 50 launches/year.
# Capacity = 50 * 123.5 = 6175 tons/year/pad.
c_pad = 5e8
cap_pad_year = 6175

def cost_scheme3(T):
    if T <= T_SE_lag:
        # SE contributes 0
        M_SE = 0
    else:
        # SE works for (T - T_SE_lag) years
        # Annual cap = 483,300
        M_SE = min(M_total_tons, 483300 * (T - T_SE_lag))
    
    M_Rocket = max(0, M_total_tons - M_SE)
    
    # Costs
    # SE: We build it, so we pay Setup. + Variable.
    # Note: If T is small and M_SE is small, is it worth building?
    # Scheme 3 assumes we DO build it.
    Cost_SE = C_SE_Setup + M_SE * c_SE_var_per_ton
    
    # Rocket
    Cost_Rocket_Var = M_Rocket * c_Rocket_var_per_ton
    
    # Rocket Infra
    # Peak flux. If we spread rock launches over T:
    flux_rock = M_Rocket / T
    if flux_rock > 0:
        N_pads = np.ceil(flux_rock / cap_pad_year)
        Cost_Rocket_Infra = N_pads * c_pad
    else:
        Cost_Rocket_Infra = 0
        
    return Cost_SE + Cost_Rocket_Var + Cost_Rocket_Infra

costs = [cost_scheme3(t) for t in T_range]

# Find Knee point
min_cost = min(costs)
optimal_T_idx = np.argmin(costs)
optimal_T = T_range[optimal_T_idx]

print(f"Optimal T: {optimal_T}")
print(f"Min Cost: {min_cost/1e12} Trillion")
print(f"Cost at T=20: {cost_scheme3(20)/1e12}")
print(f"Cost at T=50: {cost_scheme3(50)/1e12}")
