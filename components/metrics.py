import streamlit as st

def render_kpi_card(label, value, delta="", color="#58a6ff"):
    st.markdown(f"""
    <div class="metric-card" style="border-left-color:{color}">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-delta">{delta}</div>
    </div>""", unsafe_allow_html=True)

def render_all_metrics(m):
    cols = st.columns(7)
    render_kpi_card(cols[0], "Revenue", f"R${m['revenue']:,.0f}")
    render_kpi_card(cols[1], "Orders", f"{m['orders']:,}")
    render_kpi_card(cols[2], "Avg Review", f"{m['avg_review']:.2f}/5")
    # ... and so on for all 7