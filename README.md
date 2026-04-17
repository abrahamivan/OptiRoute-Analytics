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

## The Mathematical Engine (MILP Formulation)

OptiRoute is powered by a Mixed-Integer Linear Programming (MILP) model. The solver is designed to navigate the Curse of Dimensionality by optimizing across four dimensions: Facilities ($i$), Destinations ($j$), Product SKUs ($k$), and Time Periods ($m$).

### 1. Sets and Indices
* $I$: Set of candidate Distribution Centers (e.g., Cikampek, Karawang)
* $J$: Set of Assembly Plants / Destinations (e.g., Jakarta, Bogor)
* $K$: Set of Product SKUs (e.g., Heavy Axles, Light Filters)
* $M$: Set of Time Periods (Months 1, 2, 3)

### 2. Parameters (Data Inputs)
* $D_{jkm}$: Demand for product $k$ at destination $j$ in month $m$ (units).
* $W_k$: Physical weight of product $k$ (kg/unit).
* $H_k$: Inventory holding cost for product $k$ ($/unit/month).
* $F_i$: Fixed operational cost of opening facility $i$ ($).
* $C_{ij}$: Step-function transportation cost to lease one FTL truck from $i$ to $j$ ($/truck).
* $V_{max}$: Maximum weight payload capacity per truck (kg).
* $P_{max, i}$: Maximum monthly processing capacity at facility $i$ (kg).

### 3. Decision Variables
The digital twin utilizes a mix of continuous, binary, and integer variables to mirror physical logistics:
* $y_i \in \{0, 1\}$: Binary variable. $1$ if facility $i$ is open, $0$ if closed.
* $v_{ijm} \in \mathbb{Z}^+$: General integer variable. The exact number of FTL trucks leased for route $i \rightarrow j$ in month $m$.
* $x_{ijkm} \ge 0$: Continuous variable. Units of product $k$ shipped from $i$ to $j$ in month $m$.
* $prod_{ikm} \ge 0$: Continuous variable. Units of product $k$ processed at facility $i$ in month $m$.
* $inv_{ikm} \ge 0$: Continuous variable. Units of product $k$ held in inventory at facility $i$ at the end of month $m$.

### 4. Objective Function
The primary objective is to minimize the **Total Quarterly Network Cost ($Z$)**, which is the sum of fixed facility overhead, integer truck leasing costs, and continuous inventory holding penalties.

$$\text{Minimize } Z = \sum_{i \in I} F_i y_i + \sum_{i \in I} \sum_{j \in J} \sum_{m \in M} C_{ij} v_{ijm} + \sum_{i \in I} \sum_{k \in K} \sum_{m \in M} H_k inv_{ikm}$$

### 5. Constraints (The Physical Laws of the Supply Chain)

**A. Strict Demand Fulfillment:**
Every assembly plant must receive its exact required volume for every SKU, every month. No stockouts permitted.
$$\sum_{i \in I} x_{ijkm} = D_{jkm} \quad \forall j \in J, k \in K, m \in M$$

**B. Facility Bottlenecks (Weight-Based):**
A distribution center cannot process more physical weight than its operational limit allows. If the facility is closed ($y_i = 0$), processing capacity becomes zero.
$$\sum_{k \in K} (prod_{ikm} \cdot W_k) \le P_{max, i} \cdot y_i \quad \forall i \in I, m \in M$$

**C. FTL Step-Function Payload Limit:**
The total physical weight of all SKUs loaded onto a specific route cannot exceed the maximum payload capacity of the exact number of trucks leased.
$$\sum_{k \in K} (x_{ijkm} \cdot W_k) \le V_{max} \cdot v_{ijm} \quad \forall i \in I, j \in J, m \in M$$

**D. Multi-Period Inventory Balance Equation:**
The foundational law of continuous supply chains. The inventory at the end of this month equals the inventory from last month, plus what was processed, minus what was shipped out.
$$inv_{ikm} = inv_{ik(m-1)} + prod_{ikm} - \sum_{j \in J} x_{ijkm} \quad \forall i \in I, k \in K, m \in M$$

## Local Installation & Usage

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/yourusername/OptiRoute-Analytics.git](https://github.com/abrahamivan/OptiRoute-Analytics.git)
   cd OptiRoute-Analytics
2. **Set up the virtual environment (VS Code standard):**
   ```bash
   python -m venv venv
    .\venv\Scripts\activate  # Windows
    source venv/bin/activate  # Mac/Linux
3. **Install dependencies:**
   ```bash
   pip install streamlit pandas pulp plotly pydeck
4. **Launch the Digital Twin:**
   ```bash
   streamlit run app.py

## Optimization Scenario Example

In a stress-test scenario where Month 3 demand at the Jakarta Assembly Plant spikes by 250%, OptiRoute successfully predicts the capacity bottleneck at the Cikampek facility. The solver autonomously routes production to Month 2, absorbing a $15/unit inventory holding penalty to successfully prevent a Month 3 stockout, minimizing the total quarterly logistics spend to the absolute mathematical floor.
