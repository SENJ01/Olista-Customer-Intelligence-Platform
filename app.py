import streamlit as st
from styles import apply_custom_styles
from data_loader import load_all_data
from utils import calc_health_score
from components.metrics import render_all_metrics
from components.charts import render_revenue_chart, render_retention_heatmap
from components.insights import render_churn_chain, render_regional_insight

# 1. SETUP & THEME
st.set_page_config(page_title="Olista Intelligence", layout="wide")
apply_custom_styles()

# 2. DATA INGESTION (Cached via data_loader)
try:
    df = load_all_data()
except Exception as e:
    st.error(f"Error loading data: {e}. Ensure your CSV files are in the /data folder.")
    st.stop()

# 3. SIDEBAR (Business Priority Logic)
st.sidebar.title("🧠 Olista Intelligence")
st.sidebar.markdown("---")
st.sidebar.header("⚖️ Business Priorities")

# Dynamic weights for the Health Score
w_delivery = st.sidebar.slider("Delivery Speed Weight", 0, 100, 60)
w_reviews = st.sidebar.slider("Review Quality Weight", 0, 100, 50)
w_revenue = st.sidebar.slider("Revenue Impact Weight", 0, 100, 70)
w_retention = st.sidebar.slider("Retention Weight", 0, 100, 80)

weights = {
    'delivery': w_delivery, 
    'reviews': w_reviews, 
    'revenue': w_revenue, 
    'retention': w_retention
}

# 4. CALCULATION LAYER
# A. Calculate Repeat Rate
customer_counts = df.groupby("customer_unique_id")["order_id"].nunique()
repeat_customers = (customer_counts > 1).sum()
total_unique_customers = df["customer_unique_id"].nunique()
repeat_rate = (repeat_customers / total_unique_customers * 100) if total_unique_customers > 0 else 0

# B. Build Metrics Dictionary (Ensuring all keys match components/metrics.py)
metrics = {
    'revenue': df['payment_value'].sum(),
    'orders': df['order_id'].nunique(),
    'avg_review': df['review_score'].mean(),
    'avg_delivery': df['delivery_days'].mean(),
    'late_rate': df['is_late'].mean() * 100,
    'repeat_rate': repeat_rate,
    'review_rate': (df['review_score'].count() / df['order_id'].nunique() * 100)
}

# C. Calculate Dynamic Health Score
health = calc_health_score(metrics, weights)

# 5. UI LAYER (Dashboard Layout)
st.markdown("## 🧠 Olista Customer Intelligence Platform")
st.markdown("<p style='font-size:16px; color:#8b949e;'>Decision-support analytics — beyond reporting to actionable insight</p>", unsafe_allow_html=True)
st.markdown("---")

# Row 1: KPI Metrics
render_all_metrics(metrics)

st.markdown("<br>", unsafe_allow_html=True)

# Row 2: Health Score & Insights
col_h, col_i = st.columns([1, 2])

with col_h:
    st.markdown("<div class='section-header'>Dynamic Health Score</div>", unsafe_allow_html=True)
    
    # Determine risk level for the UI
    risk_status = "Good" if health > 75 else "Moderate Risk" if health > 50 else "High Risk"
    risk_color = "#3fb950" if health > 75 else "#d29922" if health > 50 else "#f85149"
    
    st.markdown(f"""
    <div class="health-card">
        <div class="health-score" style="color:{risk_color}">{health}</div>
        <div style="color:#8b949e; margin-bottom:10px;">out of 100</div>
        <div style="font-weight:bold; color:{risk_color};">⚠️ {risk_status}</div>
    </div>
    """, unsafe_allow_html=True)

with col_i:
    st.markdown("<div class='section-header'>Combined Chain Insights</div>", unsafe_allow_html=True)
    
    # Calculate delivery impact for the insight card
    late_delivery_avg = df[df['review_score'] <= 2]['delivery_days'].mean()
    fast_delivery_avg = df[df['review_score'] >= 4]['delivery_days'].mean()
    impact = late_delivery_avg - fast_delivery_avg
    
    render_churn_chain(impact, metrics['repeat_rate'])
    
    # Identify worst state
    worst_state = df.groupby('customer_state')['is_late'].mean().idxmax()
    worst_rate = df.groupby('customer_state')['is_late'].mean().max() * 100
    render_regional_insight([worst_state], worst_rate)

# Row 3: Charts
st.markdown("<br>", unsafe_allow_html=True)
st.markdown("<div class='section-header'>Growth & Performance Trends</div>", unsafe_allow_html=True)
c1, c2 = st.columns(2)
with c1:
    # Assuming your charts.py has these functions
    render_revenue_chart(df) 
with c2:
    render_retention_heatmap(df) # Ensure charts.py handles the data processing