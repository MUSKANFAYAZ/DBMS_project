import streamlit as st
import requests
import pandas as pd
from datetime import datetime, date
import time

try:
    from streamlit_option_menu import option_menu
except ImportError:
    st.error("Please run: pip install streamlit-option-menu")
    st.stop()

try:
    from fpdf import FPDF
except ImportError:
    FPDF = None

# --- CONFIGURATION ---
st.set_page_config(
    page_title="Logistics Pro",
    page_icon="🚚",
    layout="wide",
    initial_sidebar_state="expanded"
)

API_URL = "http://127.0.0.1:8000"

# --- CUSTOM CSS (FIXED FOR VISIBILITY) ---
st.markdown("""
    <style>
    /* Import Google Font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* Main Background - Force White */
    .stApp {
        background-color: #f8fbff;
    }

    /* FORCE TEXT COLOR - This fixes the invisible text issue */
    .stApp, .stMarkdown, div[data-testid="stMetricLabel"], div[data-testid="stMetricValue"], p, li {
        color: #1e293b !important; /* Dark Slate Color */
    }

    /* Headers - Force Dark */
    h1, h2, h3, h4, h5, h6 {
        color: #1e293b !important;
        font-weight: 700;
    }

    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background-color: #0f172a; /* Dark Slate Background */
    }
    
    /* Sidebar Text - Force Light */
    section[data-testid="stSidebar"] h1, 
    section[data-testid="stSidebar"] h2, 
    section[data-testid="stSidebar"] h3, 
    section[data-testid="stSidebar"] p, 
    section[data-testid="stSidebar"] span, 
    section[data-testid="stSidebar"] div,
    section[data-testid="stSidebar"] a {
        color: #f1f5f9 !important; /* White/Light Text */
    }

    /* Metrics Cards */
    div[data-testid="metric-container"] {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        transition: transform 0.2s;
    }
    div[data-testid="metric-container"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
    }
    div[data-testid="metric-container"] label {
        color: #64748b !important; /* Slightly lighter for label */
    }
    div[data-testid="metric-container"] div[data-testid="stMetricValue"] {
        color: #1e293b !important; /* Dark for value */
    }

    /* Tabs Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 20px;
        background-color: transparent;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        background-color: #ffffff;
        border-radius: 8px;
        box-shadow: 0 1px 2px rgba(0,0,0,0.05);
        border: 1px solid #e2e8f0;
        padding: 0 20px;
    }
    .stTabs [aria-selected="true"] {
        background-color: #ff6b00 !important;
        color: white !important;
        font-weight: 600;
    }
    /* Fix tab text color when not selected */
    .stTabs [data-baseweb="tab"] p {
        color: #64748b !important;
    }
    .stTabs [aria-selected="true"] p {
        color: white !important;
    }

    /* Buttons */
    .stButton > button {
        border-radius: 8px;
        font-weight: 600;
        border: none;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        transition: all 0.2s;
        color: #1e293b; /* Default button text dark */
    }
    
    /* Primary Action Button (Orange) */
    button[kind="primary"] {
        background: linear-gradient(135deg, #ff6b00 0%, #ea580c 100%);
        border: none !important;
    }
    /* Force text white specifically for primary buttons */
    button[kind="primary"] p, button[kind="primary"] div {
        color: white !important;
    }
    button[kind="primary"]:hover {
        box-shadow: 0 4px 12px rgba(234, 88, 12, 0.4);
    }

    /* Forms & Containers */
    [data-testid="stForm"] {
        background-color: white;
        padding: 2rem;
        border-radius: 12px;
        border: 1px solid #e2e8f0;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
    }
    
    /* Tables */
    [data-testid="stDataFrame"] {
        background-color: white;
        padding: 1rem;
        border-radius: 12px;
        border: 1px solid #e2e8f0;
    }
    
    /* Inputs */
    .stTextInput label, .stNumberInput label, .stSelectbox label {
        color: #1e293b !important;
    }
    </style>
""", unsafe_allow_html=True)

# --- NAVIGATION ---
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/2830/2830305.png", width=50) # Placeholder Icon
    st.markdown("<h2 style='color: white; margin-top: -10px;'>Logistics Pro</h2>", unsafe_allow_html=True)
    
    selected = option_menu(
        menu_title=None,
        options=["Dashboard", "Suppliers", "Products", "Orders", "Shipments", "Reports"],
        icons=["speedometer2", "buildings", "box-seam", "cart3", "truck", "file-earmark-bar-graph"],
        menu_icon="cast",
        default_index=0,
        styles={
            "container": {"padding": "0!important", "background-color": "transparent"},
            "icon": {"color": "#94a3b8", "font-size": "18px"}, 
            "nav-link": {"font-size": "15px", "text-align": "left", "margin":"5px", "--hover-color": "#1e293b", "color": "#cbd5e1"},
            "nav-link-selected": {"background-color": "#ff6b00", "color": "white", "font-weight": "600"},
        }
    )
    
    st.markdown("---")
    st.caption("🟢 System Online | v2.2.0")

# --- HELPER FUNCTIONS ---
def fetch_data(endpoint, params=None):
    try:
        response = requests.get(f"{API_URL}/{endpoint}", params=params)
        if response.status_code == 200:
            return response.json()
        return []
    except:
        return []

def send_data(endpoint, payload):
    try:
        response = requests.post(f"{API_URL}/{endpoint}", json=payload)
        return response
    except Exception as e:
        return None

def update_data(endpoint, payload):
    try:
        response = requests.put(f"{API_URL}/{endpoint}", json=payload)
        return response
    except Exception as e:
        return None

def delete_data(endpoint):
    try:
        response = requests.delete(f"{API_URL}/{endpoint}")
        return response
    except Exception as e:
        return None

# --- PDF GENERATOR ---
def create_pdf(dataframe, title):
    if not FPDF: return None
    class PDF(FPDF):
        def header(self):
            self.set_font('Arial', 'B', 15)
            self.cell(0, 10, title, 0, 1, 'C')
            self.ln(10)
        def footer(self):
            self.set_y(-15)
            self.set_font('Arial', 'I', 8)
            self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

    pdf = PDF()
    pdf.add_page()
    pdf.set_font("Arial", size=10)
    cols = dataframe.columns.tolist()
    col_width = 190 / len(cols) if cols else 190
    
    pdf.set_font("Arial", 'B', 10)
    for col in cols:
        pdf.cell(col_width, 10, str(col).upper(), 1, 0, 'C')
    pdf.ln()
    
    pdf.set_font("Arial", size=10)
    for _, row in dataframe.iterrows():
        for col in cols:
            val = str(row[col])
            if len(val) > 20: val = val[:17] + "..."
            pdf.cell(col_width, 10, val, 1, 0, 'C')
        pdf.ln()
    return pdf.output(dest='S').encode('latin-1')

# --- MAIN LOGIC ---

if selected == "Dashboard":
    st.title("📊 Operational Overview")
    st.markdown("real-time supply chain analytics")
    st.markdown("---")

    with st.spinner("Syncing data..."):
        products = fetch_data("products/")
        orders = fetch_data("orders/")
        shipments = fetch_data("shipments/")
        suppliers = fetch_data("suppliers/")

    # Metric Row
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Products", len(products), "+2 this week")
    col2.metric("Active Orders", len(orders), "12 Pending")
    col3.metric("Shipments", len(shipments), "-1 Delayed", delta_color="inverse")
    col4.metric("Suppliers", len(suppliers), "Global")

    st.markdown("### 📈 Analytics")
    c1, c2 = st.columns([2, 1])
    
    with c1:
        st.caption("Inventory Distribution by Product Volume")
        if products:
            df_prod = pd.DataFrame(products)
            if not df_prod.empty:
                # Simple Bar Chart
                chart_data = df_prod[['name', 'quantity_available']].set_index('name')
                st.bar_chart(chart_data, color="#ff6b00")
        else:
            st.info("No data for visualization")

    with c2:
        st.caption("Recent Activity Log")
        with st.container(border=True):
            if orders:
                st.markdown("**Latest Orders**")
                df_o = pd.DataFrame(orders).tail(4)[['order_id', 'order_date', 'status']]
                st.dataframe(df_o, hide_index=True, use_container_width=True)
            else:
                st.info("No recent activity")

elif selected == "Suppliers":
    st.title("🏭 Supplier Network")
    
    tab1, tab2 = st.tabs(["Add New", "Directory"])
    
    with tab1:
        c1, c2 = st.columns([1, 2])
        with c1:
            st.info("💡 **Tip:** Ensure contact details are verified before adding a new supplier.")
        with c2:
            with st.form("supplier_form"):
                st.subheader("Register Supplier")
                col_a, col_b = st.columns(2)
                name = col_a.text_input("Company Name")
                contact = col_b.text_input("Contact Person")
                phone = col_a.text_input("Phone")
                address = col_b.text_input("Address")
                min_cap = st.number_input("Min Capacity", value=50.0, step=10.0)
                
                if st.form_submit_button("Save Supplier", type="primary", use_container_width=True):
                    if name and address:
                        payload = {"name": name, "address": address, "contact_person": contact, "phone_number": phone, "min_capacity": min_cap}
                        res = send_data("suppliers/", payload)
                        if res and res.status_code == 200:
                            st.toast("✅ Supplier added successfully!")
                            time.sleep(1)
                            st.rerun()
                        else:
                            st.toast("❌ Failed to add supplier")
                    else:
                        st.toast("⚠️ Name and Address are required")

    with tab2:
        suppliers = fetch_data("suppliers/")
        if suppliers:
            df_sup = pd.DataFrame(suppliers)
            st.dataframe(
                df_sup,
                use_container_width=True,
                column_config={
                    "name": "Company",
                    "contact_person": "Contact",
                    "min_capacity": st.column_config.NumberColumn("Capacity", format="%d units")
                }
            )
            
            st.markdown("### Actions")
            with st.expander("Update or Remove Supplier"):
                s_map = {s['name']: s for s in suppliers}
                sel_name = st.selectbox("Select Supplier", list(s_map.keys()))
                if sel_name:
                    s_data = s_map[sel_name]
                    if st.button("🗑️ Delete Supplier"):
                         delete_data(f"suppliers/{s_data['supplier_id']}")
                         st.toast("Deleted!")
                         time.sleep(1)
                         st.rerun()

elif selected == "Products":
    st.title("📦 Inventory Control")
    
    tab1, tab2 = st.tabs(["Inventory List", "Stock Entry"])
    
    with tab1:
        products = fetch_data("products/")
        if products:
            df_p = pd.DataFrame(products)
            
            # Search Bar
            search = st.text_input("🔍 Search Inventory...", placeholder="Type product name")
            if search:
                df_p = df_p[df_p['name'].str.contains(search, case=False)]

            st.dataframe(
                df_p,
                use_container_width=True,
                column_config={
                    "unit_price": st.column_config.NumberColumn("Price", format="$%.2f"),
                    "quantity_available": st.column_config.ProgressColumn("Stock Level", format="%d", min_value=0, max_value=100),
                }
            )
        else:
            st.info("Inventory is empty.")

    with tab2:
        with st.container():
            st.markdown("#### New Item Entry")
            with st.form("prod_form"):
                c1, c2, c3 = st.columns(3)
                name = c1.text_input("Product Name")
                qty = c2.number_input("Initial Stock", min_value=0)
                price = c3.number_input("Unit Price ($)", min_value=0.0)
                desc = st.text_area("Description", height=80)
                vol = st.number_input("Volume (m³)", value=1.0)
                
                if st.form_submit_button("Add to Inventory", type="primary"):
                     payload = {"name": name, "description": desc, "unit_price": price, "quantity_available": qty, "volume_per_unit": vol}
                     res = send_data("products/", payload)
                     if res and res.status_code == 200:
                         st.toast("✅ Product Added")
                     else:
                         st.toast("❌ Error adding product")

elif selected == "Orders":
    st.title("🛒 Order Processing")
    
    c1, c2 = st.columns([1, 2])
    
    with c1:
        st.markdown("### New Order")
        with st.container(border=True):
            products = fetch_data("products/")
            suppliers = fetch_data("suppliers/")
            
            if products and suppliers:
                with st.form("new_order"):
                    p_map = {p['name']: p['product_id'] for p in products}
                    s_map = {s['name']: s['supplier_id'] for s in suppliers}
                    
                    sel_p = st.selectbox("Product", list(p_map.keys()))
                    sel_s = st.selectbox("Supplier", list(s_map.keys()))
                    qty = st.number_input("Quantity", min_value=1)
                    
                    if st.form_submit_button("Place Order", type="primary", use_container_width=True):
                        payload = {
                            "product_id": p_map[sel_p],
                            "supplier_id": s_map[sel_s],
                            "quantity_ordered": qty,
                            "order_date": datetime.now().isoformat()
                        }
                        res = send_data("orders/", payload)
                        if res and res.status_code == 200:
                             st.toast("✅ Order Placed")
                        else:
                             st.toast("❌ Failed")
            else:
                st.warning("Setup Products & Suppliers first.")

    with c2:
        st.markdown("### Order History")
        filter_opt = st.radio("Show", ["All", "Pending"], horizontal=True, label_visibility="collapsed")
        
        orders = fetch_data("orders/")
        if orders:
            df_o = pd.DataFrame(orders)
            if filter_opt == "Pending":
                # Assuming 'status' field exists or logic implies it
                if 'status' in df_o.columns:
                    df_o = df_o[df_o['status'] == 'Pending']
            
            st.dataframe(
                df_o, 
                use_container_width=True,
                hide_index=True
            )

elif selected == "Shipments":
    st.title("🚚 Logistics & Dispatch")
    
    # Using an Expander for the creation form to keep UI clean
    with st.expander("📦 Create New Consignment", expanded=False):
        all_orders = fetch_data("orders/")
        pending_orders = [o for o in all_orders if o.get('status') in ['Pending', None]]
        
        if pending_orders:
             # Multi-select
             labels = {f"Order #{o['order_id']} (Supplier {o['supplier_id']})": o for o in pending_orders}
             selection = st.multiselect("Select Orders to Bundle", list(labels.keys()))
             
             if selection:
                 sel_objs = [labels[k] for k in selection]
                 # Quick validation
                 s_ids = {o['supplier_id'] for o in sel_objs}
                 if len(s_ids) > 1:
                     st.error("Error: Consolidated shipments must be from the SAME supplier.")
                 else:
                     st.success(f"{len(selection)} orders selected for dispatch.")
                     
                     c1, c2 = st.columns(2)
                     prio = c1.selectbox("Priority", ["normal", "urgent"])
                     arr_date = c2.date_input("Est. Arrival")
                     
                     if st.button("Confirm Shipment", type="primary"):
                         payload = {
                             "order_ids": [o['order_id'] for o in sel_objs],
                             "shipment_date": datetime.now().isoformat(),
                             "estimated_arrival_date": datetime.combine(arr_date, datetime.min.time()).isoformat(),
                             "status": "Pending",
                             "priority": prio
                         }
                         res = send_data("shipments/", payload)
                         if res and res.status_code == 200:
                             st.toast("✅ Shipment Created!")
                             time.sleep(1)
                             st.rerun()
                         else:
                             st.toast("❌ Error creating shipment")
        else:
            st.info("No pending orders available to ship.")

    st.markdown("### 🛰️ Live Tracking")
    shipments = fetch_data("shipments/")
    if shipments:
        df_s = pd.DataFrame(shipments)
        
        # Color code status
        def color_status(val):
            color = 'orange' if val == 'Pending' else 'green' if val == 'Delivered' else 'blue'
            return f'color: {color}'

        st.dataframe(
            df_s,
            use_container_width=True,
            column_config={
                "shipment_id": "ID",
                "priority": st.column_config.TextColumn("Priority", help="Urgency Level"),
                "status": "Status"
            }
        )
    else:
        st.info("No active shipments.")

elif selected == "Reports":
    st.title("📑 Data Exports")
    
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("""
        Generate standard reports for auditing and record keeping.
        Select the data source below.
        """)
        
        r_type = st.selectbox("Report Type", ["Products", "Orders", "Shipments", "Suppliers"])
        
        if st.button("Generate Report", type="primary"):
            endpoint = f"{r_type.lower()}/"
            data = fetch_data(endpoint)
            if data:
                df = pd.DataFrame(data)
                
                # CSV
                csv = df.to_csv(index=False).encode('utf-8')
                st.download_button(
                    f"⬇️ Download CSV",
                    csv,
                    f"{r_type}_report.csv",
                    "text/csv"
                )
                
                # PDF
                if FPDF:
                    pdf_data = create_pdf(df, f"{r_type} Report")
                    if pdf_data:
                        st.download_button(
                            f"⬇️ Download PDF",
                            pdf_data,
                            f"{r_type}_report.pdf",
                            "application/pdf"
                        )
            else:
                st.error("No data found to export")
    
    with c2:
        # Just a visual placeholder 
        st.info("Report Preview Area")
        if 'data' in locals() and data:
            st.dataframe(df.head(5), use_container_width=True)