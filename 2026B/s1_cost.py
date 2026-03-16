
import math

class SpaceElevatorCostModel:
    def __init__(self, params):
        self.params = params
        
        # Physical Constants
        self.G = 6.67430e-11
        self.M_E = 5.972e24
        self.R_E = 6371e3
        self.g0 = 9.80665
        
        # Derived Constants
        # Period T_earth = 86164.0905 s (Sidereal day)
        self.omega = 2 * math.pi / 86164.0905
        # GEO Radius: R_GEO^3 = GM / omega^2
        self.R_GEO = (self.G * self.M_E / self.omega**2)**(1/3)

    def calculate_phase1_unit_costs(self):
        """
        Returns dictionary of unit costs [USD/kg] for Phase 1.
        """
        p = self.params
        
        # 1. Amortization Base Rate (C_infra,0)
        # C_build is total build cost, W_year is total annual design capacity (kg)
        # Note: W_year in formula is system capacity.
        # C_infra_0 = C_build / (T_return * W_year)
        c_infra_0 = p['C_build'] / (p['T_return'] * p['W_year_capacity'])
        
        # 2. Usage Fee (C_usage)
        c_usage = p['alpha'] * c_infra_0
        
        # 3. Electricity Cost (C_elec)
        # Delta Phi = GM(1/Re - 1/Rgeo)
        delta_phi_geo = self.G * self.M_E * (1/self.R_E - 1/self.R_GEO)
        print("单位质量所需电能 (J/kg):", delta_phi_geo)
        # J/kg -> kWh/kg: Divide by 3.6e6
        # Account for efficiency
        c_elec = (delta_phi_geo / (3.6e6 * p['eta_sys'])) * p['P_elec']
        
        return {
            'c_infra_0': c_infra_0,
            'c_usage': c_usage,
            'c_elec': c_elec,
            'delta_phi_geo': delta_phi_geo
        }

    def calculate_phase2_unit_costs(self):
        """
        Returns dictionary of unit costs [USD/kg] for Phase 2.
        """
        p = self.params
        
        # Rocket Equation Mass Ratio
        # m_0 / m_f = exp(delta_v / (Isp * g0))
        # m_prop / m_pay = (1 + kappa) * (exp(...) - 1)
        
        exponent = p['delta_v_AM'] / (p['I_sp'] * self.g0)
        prop_pay_ratio = (1 + p['kappa']) * (math.exp(exponent) - 1)
        
        # 1. Propellant Cost (per kg payload)
        c_prop = prop_pay_ratio * p['P_prop']
        
        # 2. Vehicle Cost (per kg payload)
        # c_veh = (1/m_pay) * (C_otv/N_life + C_ops)
        c_veh = (1 / p['m_pay_per_mission']) * ( (p['C_OTV'] / p['N_life']) + p['C_ops'] )
        
        return {
            'c_prop': c_prop,
            'c_veh': c_veh,
            'c_transit': c_prop + c_veh,
            'prop_pay_ratio': prop_pay_ratio
        }

    def calculate_total_project(self):
        """
        Calculates total project metrics.
        """
        p = self.params
        
        phase1 = self.calculate_phase1_unit_costs()
        phase2 = self.calculate_phase2_unit_costs()
        
        # Effective Capacity for mission
        w_eff = p['beta'] * p['W_year_capacity']
        
        # Mission Duration
        t_mission = p['M_total'] / w_eff
        
        # Amortization Cost
        # M_paid = min(M_total, beta * W_year * T_return)
        # This is the amount of mass that pays the amortization fee
        amortization_mass_limit = p['beta'] * p['W_year_capacity'] * p['T_return']
        m_paid = min(p['M_total'], amortization_mass_limit)
        
        cost_cap = m_paid * phase1['c_infra_0']
        
        # Variable Cost (Usage + Elec + Transit) * M_total
        unit_var_cost = phase1['c_usage'] + phase1['c_elec'] + phase2['c_transit']
        cost_var = p['M_total'] * unit_var_cost
        
        total_cost = cost_cap + cost_var
        
        return {
            'T_mission_years': t_mission,
            'Cost_Capital_Total': cost_cap,
            'Cost_Variable_Total': cost_var,
            'Cost_Total': total_cost,
            'Unit_Cost_Average': total_cost / p['M_total'], # USD/kg
            'Phase1_Unit_Costs': phase1,
            'Phase2_Unit_Costs': phase2,
            'params': p
        }

# --- Usage Example ---
if __name__ == "__main__":
    # Parameters provided by user
    # Note: Units should be standard SI [kg, m, s] or converted appropriately before passed
    
    # 100 million tons
    M_TOTAL_KG = 100 * 1e6 * 1000 
    
    # 179,000 tons per elevator * 3 elevators
    # Note: If C_build is for 1 elevator, and we scale up, we should multiply C_build by 3 as well.
    # User said: "Set Cbuild=100 billion (1 elevator)... Total of three elevators"
    NUM_ELEVATORS = 3
    W_PER_ELEVATOR_TONS = 179000
    W_YEAR_CAPACITY_KG = NUM_ELEVATORS * W_PER_ELEVATOR_TONS * 1000
    
    C_BUILD_TOTAL = 100e9 * NUM_ELEVATORS # 100 Billion per elevator * 3
    
    params = {
        'M_total': M_TOTAL_KG,
        'C_build': C_BUILD_TOTAL,
        'W_year_capacity': W_YEAR_CAPACITY_KG,
        'T_return': 100,      # years
        'alpha': 0.4,
        'beta': 0.9,
        
        'P_elec': 0.2,        # USD/kWh
        'eta_sys': 0.6,
        
        'delta_v_AM': 2700,   # m/s (2.7 km/s)
        'I_sp': 450,          # s
        'kappa': 0.3,
        'P_prop': 3.0,        # USD/kg
        
        'C_OTV': 1e9,         # USD 5 Billion
        'N_life': 1000,
        'C_ops': 0.5e6,       # USD 0.5 Million
        'm_pay_per_mission': 100 * 1000 # 100 tons in kg
    }
    
    print("-" * 30)
    print(f"INPUTS:")
    print(f"  Total Need: {params['M_total']/1e9:.2f} Million Tons") # Wait, 10^8 tons = 100 Million Tons. 10^11 kg.
    print(f"  System Capacity (3 elevators): {params['W_year_capacity']/1e6:.2f} k-Tons/year")
    print("-" * 30)

    model = SpaceElevatorCostModel(params)
    results = model.calculate_total_project()
    
    p1 = results['Phase1_Unit_Costs']
    p2 = results['Phase2_Unit_Costs']
    
    print("RESULTS SUMMARY:")
    print(f"1. Mission Duration: {results['T_mission_years']:.2f} Years")
    print(f"2. Total Cost: ${results['Cost_Total']/1e12:.4f} Trillion USD")
    print(f"3. Average Cost per kg: ${results['Unit_Cost_Average']:.2f} /kg")
    print("\nBREAKDOWN (Unit Costs USD/kg):")
    print("  PHASE 1 (Earth -> Apex):")
    print(f"    - Amortization (Base): ${p1['c_infra_0']:.2f}")
    print(f"    - Usage Fee (alpha*Base): ${p1['c_usage']:.2f}")
    print(f"    - Electricity: ${p1['c_elec']:.2f}")
    print("  PHASE 2 (Apex -> Moon):")
    print(f"    - Propellant Cost: ${p2['c_prop']:.2f} (Ratio: {p2['prop_pay_ratio']:.2f} kg_prop/kg_pay)")
    print(f"    - Vehicle Ops/Depreciation: ${p2['c_veh']:.2f}")
    print(f"    - Total Phase 2: ${p2['c_transit']:.2f}")
    
