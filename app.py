import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import pydeck as pdk
import pulp

# --- PAGE SETUP ---
st.set_page_config(page_title="OptiRoute Analytics", layout="wide", initial_sidebar_state="expanded")

# --- GEOSPATIAL DATA ---
coords = {
    'DC_Cikampek': [-6.4025, 107.4616],
    'DC_Karawang': [-6.3086, 107.2954],
    'Assembly_Jakarta': [-6.2088, 106.8456],
    'Assembly_Bogor': [-6.5971, 106.7932]
}

# --- 1. THE CONTROL ROOM (SIDEBAR) ---
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/2830/2830305.png", width=50) 
    st.header("Command Center")
    st.divider()
    
    with st.expander("📊 Demand Forecast Shocks", expanded=True):
        demand_multiplier = st.slider("Month 3 Multiplier", 1.0, 5.0, 1.0, 0.5)
    
    with st.expander("💸 Financial Stressors"):
        truck_surcharge = st.number_input("Rate Surcharge (%)", 0, 100, 0, 5)
        holding_cost_penalty = st.slider("Holding Cost ($/unit)", 1, 50, 15)
    
    with st.expander("🏭 Facility Bottlenecks"):
        cikampek_capacity = st.slider("Cikampek Limit (kg)", 10000, 100000, 30000, 5000)
        karawang_capacity = st.slider("Karawang Limit (kg)", 10000, 100000, 20000, 5000)

    st.divider()
    run_button = st.button("🚀 EXECUTE DIGITAL TWIN", use_container_width=True, type="primary")

# --- 2. THE MATHEMATICAL ENGINE ---
def run_optimization():
    months = ['Month_1', 'Month_2', 'Month_3']
    dcs = ['DC_Cikampek', 'DC_Karawang']
    dests = ['Assembly_Jakarta', 'Assembly_Bogor']
    skus = ['SKU_Heavy_Axle', 'SKU_Light_Filter']

    weight = {'SKU_Heavy_Axle': 150, 'SKU_Light_Filter': 5}
    holding_cost = {'SKU_Heavy_Axle': holding_cost_penalty, 'SKU_Light_Filter': 1} 

    base_demand = {
        'Assembly_Jakarta': {'Month_1': {'SKU_Heavy_Axle': 50, 'SKU_Light_Filter': 200}, 'Month_2': {'SKU_Heavy_Axle': 50, 'SKU_Light_Filter': 200}, 'Month_3': {'SKU_Heavy_Axle': 300, 'SKU_Light_Filter': 1500}},
        'Assembly_Bogor': {'Month_1': {'SKU_Heavy_Axle': 40, 'SKU_Light_Filter': 150}, 'Month_2': {'SKU_Heavy_Axle': 40, 'SKU_Light_Filter': 150}, 'Month_3': {'SKU_Heavy_Axle': 200, 'SKU_Light_Filter': 1000}}
    }
    
    demand = base_demand.copy()
    demand['Assembly_Jakarta']['Month_3'] = {k: v * demand_multiplier for k, v in demand['Assembly_Jakarta']['Month_3'].items()}
    demand['Assembly_Bogor']['Month_3'] = {k: v * demand_multiplier for k, v in demand['Assembly_Bogor']['Month_3'].items()}

    monthly_processing_limit = {'DC_Cikampek': cikampek_capacity, 'DC_Karawang': karawang_capacity} 
    fixed_cost = {'DC_Cikampek': 150000, 'DC_Karawang': 120000} 

    truck_payload_limit = 5000 
    surcharge_multiplier = 1 + (truck_surcharge / 100)
    truck_rate = {
        'DC_Cikampek': {'Assembly_Jakarta': 800 * surcharge_multiplier, 'Assembly_Bogor': 1000 * surcharge_multiplier},
        'DC_Karawang': {'Assembly_Jakarta': 600 * surcharge_multiplier, 'Assembly_Bogor': 850 * surcharge_multiplier}
    }

    model = pulp.LpProblem("OptiRoute", pulp.LpMinimize)

    y = pulp.LpVariable.dicts("Open", dcs, cat='Binary')
    prod = pulp.LpVariable.dicts("Process", [(i, k, m) for i in dcs for k in skus for m in months], lowBound=0)
    inv = pulp.LpVariable.dicts("Inventory", [(i, k, m) for i in dcs for k in skus for m in months], lowBound=0)
    x = pulp.LpVariable.dicts("Flow", [(i, j, k, m) for i in dcs for j in dests for k in skus for m in months], lowBound=0)
    v = pulp.LpVariable.dicts("Trucks", [(i, j, m) for i in dcs for j in dests for m in months], lowBound=0, cat='Integer')

    model += pulp.lpSum([fixed_cost[i] * y[i] for i in dcs]) + \
             pulp.lpSum([truck_rate[i][j] * v[(i, j, m)] for i in dcs for j in dests for m in months]) + \
             pulp.lpSum([holding_cost[k] * inv[(i, k, m)] for i in dcs for k in skus for m in months])

    for j in dests:
        for k in skus:
            for m in months:
                model += pulp.lpSum([x[(i, j, k, m)] for i in dcs]) == demand[j][m][k]

    for i in dcs:
        for m_idx, m in enumerate(months):
            model += pulp.lpSum([prod[(i, k, m)] * weight[k] for k in skus]) <= monthly_processing_limit[i] * y[i]
            for j in dests:
                model += pulp.lpSum([x[(i, j, k, m)] * weight[k] for k in skus]) <= truck_payload_limit * v[(i, j, m)]
            for k in skus:
                prev_inv = 0 if m_idx == 0 else inv[(i, k, months[m_idx-1])]
                model += inv[(i, k, m)] == prev_inv + prod[(i, k, m)] - pulp.lpSum([x[(i, j, k, m)] for j in dests])

    model.solve()
    
    c_fac = sum(fixed_cost[i] * y[i].varValue for i in dcs)
    c_trk = sum(truck_rate[i][j] * v[(i, j, m)].varValue for i in dcs for j in dests for m in months)
    c_inv = sum(holding_cost[k] * inv[(i, k, m)].varValue for i in dcs for k in skus for m in months)
    
    return model, y, prod, inv, v, months, skus, dcs, dests, c_fac, c_trk, c_inv

# --- 3. THE UI DASHBOARD ---
st.title("OptiRoute Analytics: Digital Twin")

if run_button:
    with st.spinner("Compiling Supply Chain Matrix..."):
        model, y, prod, inv, v, months, skus, dcs, dests, c_fac, c_trk, c_inv = run_optimization()
        
        if pulp.LpStatus[model.status] != "Optimal":
            st.error("🚨 INFEASIBLE SCENARIO: Physical limits exceeded. Expand facility capacity in the sidebar.")
            st.stop()

        tab1, tab2, tab3 = st.tabs(["📊 Executive Summary", "🗺️ Geospatial Network", "🏭 Operations Floor"])
        
        # --- TAB 1: EXECUTIVE SUMMARY ---
        with tab1:
            total_cost = pulp.value(model.objective)
            total_trucks = sum(v[(i, j, m)].varValue for i in dcs for j in dests for m in months)
            
            cols = st.columns(3)
            cols[0].metric("Total Network Cost", f"${total_cost:,.0f}")
            cols[1].metric("Total FTL Leases", int(total_trucks))
            cols[2].metric("Active Facilities", sum(y[i].varValue for i in dcs))
            
            st.divider()
            col_chart, col_inv = st.columns(2)
            
            with col_chart:
                st.subheader("Cost Allocation Matrix")
                fig_waterfall = go.Figure(go.Waterfall(
                    orientation="v", measure=["relative", "relative", "relative", "total"],
                    x=["Facility Rent", "Fleet Leasing", "Inventory Holding", "Total Cost"],
                    y=[c_fac, c_trk, c_inv, total_cost], connector={"line":{"color":"rgb(63, 63, 63)"}},
                ))
                fig_waterfall.update_layout(margin=dict(l=20, r=20, t=30, b=20))
                st.plotly_chart(fig_waterfall, use_container_width=True)

            with col_inv:
                st.subheader("The 'Inventory Mountain'")
                inv_data = [{"Month": m, "SKU": k, "Units": sum(inv[(i, k, m)].varValue for i in dcs)} 
                            for m in months for k in skus if sum(inv[(i, k, m)].varValue for i in dcs) > 0]
                if inv_data:
                    fig_inv = px.bar(pd.DataFrame(inv_data), x="Month", y="Units", color="SKU", barmode="stack")
                    fig_inv.update_layout(margin=dict(l=20, r=20, t=30, b=20))
                    st.plotly_chart(fig_inv, use_container_width=True)
                else:
                    st.info("JIT Achieved: No inventory held across the quarter.")

        # --- TAB 2: GEOSPATIAL NETWORK ---
        with tab2:
            map_col, text_col = st.columns([3, 1], gap="large")
            
            with text_col:
                st.subheader("Network Diagnostics")
                st.info("🟢 **Routing Engine:** Optimal dispatch schedules locked.")
                st.warning(f"⚠️ **Peak Flow:** {int(sum(v[(i, 'Assembly_Jakarta', 'Month_3')].varValue for i in dcs))} total trucks routed to Jakarta in Month 3.")
                st.divider()
                st.markdown("**Constraint Status**")
                st.caption("Engine prioritizing FTL step-function cost minimization alongside multi-period holding penalties.")

            with map_col:
                map_data = [{"Origin": i, "Destination": j, "Trucks": v[(i, j, 'Month_3')].varValue,
                             "start_lon": coords[i][1], "start_lat": coords[i][0],
                             "end_lon": coords[j][1], "end_lat": coords[j][0]} 
                            for i in dcs for j in dests if v[(i, j, 'Month_3')].varValue > 0]
                
                if map_data:
                    view_state = pdk.ViewState(latitude=-6.35, longitude=107.1, zoom=9, pitch=45)
                    arc_layer = pdk.Layer("ArcLayer", data=pd.DataFrame(map_data), get_source_position=["start_lon", "start_lat"],
                                          get_target_position=["end_lon", "end_lat"], get_width="Trucks * 1.5",
                                          get_source_color=[0, 210, 106, 160], get_target_color=[250, 0, 0, 160], auto_highlight=True)
                    st.pydeck_chart(pdk.Deck(layers=[arc_layer], initial_view_state=view_state, tooltip={"text": "{Origin} to {Destination}: {Trucks} Trucks"}))
                else:
                    st.info("No shipments processed.")

        # --- TAB 3: OPERATIONS FLOOR ---
        with tab3:
            st.subheader("Fleet Dispatch Schedule")
            dispatch_data = [{"Month": m, "Origin": i, "Destination": j, "FTL Trucks": int(v[(i, j, m)].varValue)}
                             for m in months for i in dcs for j in dests if v[(i, j, m)].varValue > 0]
            
            df_dispatch = pd.DataFrame(dispatch_data)
            st.dataframe(df_dispatch, use_container_width=True)
            
            csv = df_dispatch.to_csv(index=False).encode('utf-8')
            st.download_button("📥 Export Routing Data (CSV)", data=csv, file_name='optiroute_dispatch_Q1.csv', mime='text/csv')
else:
    st.info("👈 Calibrate parameters in the Control Room and Execute.")