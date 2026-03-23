import streamlit as st

def apply_custom_styles():
    st.markdown("""
    <style>
        /* Base Page Styling */
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&display=swap');
        
        html, body, [class*="css"] { 
            font-family: 'DM Sans', sans-serif; 
        }

        .main { background-color: #0d1117; }

        /* KPI Metric Cards - BOOSTED SIZES */
        .metric-card {
            background: #161b22;
            border-radius: 12px;
            padding: 1.25rem;
            border: 1px solid #30363d;
            border-left: 4px solid #58a6ff;
            height: 100%;
        }
        .metric-label { 
            font-size: 13px; /* Was 11px */
            color: #8b949e; 
            margin-bottom: 8px; 
            text-transform: uppercase; 
            letter-spacing: 0.05em;
            font-weight: 600;
        }
        .metric-value { 
            font-size: 30px; /* Was 26px */
            font-weight: 700; 
            color: #f0f6fc; 
        }
        .metric-delta { 
            font-size: 13px; 
            color: #3fb950; 
            margin-top: 6px; 
            font-weight: 500;
        }

        /* Section Headers */
        .section-header {
            font-size: 16px; /* Was 14px */
            font-weight: 700; 
            color: #c9d1d9;
            text-transform: uppercase; 
            letter-spacing: .1em;
            border-bottom: 1px solid #30363d;
            padding-bottom: 10px; 
            margin-bottom: 20px;
        }

        /* Insight Box - HIGH CONTRAST */
        .insight-box {
            background: #161b22;
            border-radius: 8px;
            padding: 1rem;
            margin-top: 12px;
            font-size: 15px; /* Was 13px */
            color: #c9d1d9; /* Lighter text for readability */
            border-left: 4px solid #58a6ff;
            line-height: 1.6;
        }
        .insight-box b { color: #ffffff; font-weight: 700; }

        /* Health Score Card */
        .health-card {
            background: #161b22;
            border-radius: 16px;
            padding: 2rem;
            border: 1px solid #30363d;
            text-align: center;
            box-shadow: 0 4px 20px rgba(0,0,0,0.3);
        }
        .health-score { font-size: 64px; font-weight: 800; } /* Was 52px */
        
        /* Chain Insights - BOLDER STEPS */
        .chain-step {
            background: #21262d; 
            border-radius: 8px;
            padding: 6px 14px; 
            color: #f0f6fc; 
            font-size: 14px;
            font-weight: 600;
            border: 1px solid #30363d;
        }
    </style>
    """, unsafe_allow_html=True)