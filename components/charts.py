import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st
import pandas as pd

def set_chart_style():
    plt.rcParams.update({
        "figure.facecolor": "#0d1117",
        "axes.facecolor": "#0d1117",
        "axes.edgecolor": "#30363d",
        "axes.labelcolor": "#8b949e",
        "xtick.color": "#8b949e",
        "ytick.color": "#8b949e",
        "grid.color": "#30363d",
        "text.color": "#c9d1d9",
    })

def render_revenue_chart(df):
    set_chart_style()
    # PREPARE DATA: Group by month so we have a 'date' column
    monthly = df.set_index('order_purchase_timestamp').resample('M')['payment_value'].sum().reset_index()
    monthly.columns = ['date', 'revenue']

    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(monthly["date"], monthly["revenue"], color="#58a6ff", linewidth=3)
    ax.fill_between(monthly["date"], monthly["revenue"], alpha=0.2, color="#58a6ff")
    
    ax.set_ylabel("Revenue (R$)", fontsize=10)
    plt.xticks(rotation=45)
    st.pyplot(fig)

def render_retention_heatmap(df):
    set_chart_style()
    # Simple placeholder to prevent crash - replace with your cohort logic if needed
    st.info("Retention Heatmap logic loading...")