# OptiRoute Analytics: Supply Chain Digital Twin 

A multi-echelon, multi-period supply chain optimization engine built to simulate and solve complex industrial logistics networks. 

OptiRoute utilizes Mixed-Integer Linear Programming (MILP) to minimize total network costs while strictly adhering to physical capacity bottlenecks, Full-Truckload (FTL) step-function pricing, and multi-period inventory holding strategies.

## Key Enterprise Features

* **Multi-Echelon Network Design:** Dynamically evaluates the cost-benefit of routing through different Distribution Centers (e.g., Cikampek vs. Karawang) to fulfill assembly plant demand.
* **FTL Step-Function Costs:** Abandons simplistic linear "per-unit" shipping costs. The engine calculates the exact number of physical trucks to lease based on volumetric and weight capacities, punishing the network for running empty air.
* **Multi-Period Inventory Balancing (4D):** Anticipates future demand shocks (e.g., Q4 volume spikes). The solver mathematically proves when it is cheaper to pre-build inventory and pay holding penalties rather than failing Just-In-Time (JIT) deliveries.
* **Geospatial & Financial Command Center:** Built with Streamlit, Plotly, and PyDeck to translate raw mathematical matrices into interactive routing maps and financial waterfall charts for executive decision-making.

## Technology Stack
* **Optimization Engine:** Python, PuLP (Linear/Integer Programming)
* **Data Processing:** Pandas, NumPy
* **Frontend UI:** Streamlit
* **Visualizations:** Plotly (Financials), PyDeck (Geospatial Routing)
* **Environment:** Visual Studio Code

## Local Installation & Usage

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/yourusername/OptiRoute-Analytics.git](https://github.com/yourusername/OptiRoute-Analytics.git)
   cd OptiRoute-Analytics
2. **Set up the virtual environment (VS Code standard):**
   ```bash
   python -m venv venv
    .\venv\Scripts\activate  # Windows
    # source venv/bin/activate  # Mac/Linux
3. **Install dependencies:**
   ```bash
   pip install streamlit pandas pulp plotly pydeck
4. **Launch the Digital Twin:**
   ```bash
   streamlit run app.py

## Optimization Scenario Example

In a stress-test scenario where Month 3 demand at the Jakarta Assembly Plant spikes by 250%, OptiRoute successfully predicts the capacity bottleneck at the Cikampek facility. The solver autonomously routes production to Month 2, absorbing a $15/unit inventory holding penalty to successfully prevent a Month 3 stockout, minimizing the total quarterly logistics spend to the absolute mathematical floor.