import streamlit as st

def render_churn_chain(delivery_impact, repeat_rate):
    st.markdown(f"""
    <div class="combined-insight">
        <div class="ci-title">🔗 The Churn Chain</div>
        <div class="chain">
            <div class="chain-step">Late Delivery</div>
            <div class="chain-arrow">→</div>
            <div class="chain-step">Bad Reviews</div>
            <div class="chain-arrow">→</div>
            <div class="chain-step">No Return</div>
        </div>
        <div class="ci-body">
            Analysis shows 1-star orders take <b>{delivery_impact:.1f} more days</b> than 5-star orders. 
            With a repeat rate of only <b>{repeat_rate:.1f}%</b>, reducing delivery friction is the 
            single highest-leverage move to prevent "Invisible Churn."
        </div>
    </div>""", unsafe_allow_html=True)

def render_regional_insight(worst_states, worst_rate):
    st.markdown(f"""
    <div class="combined-insight" style="border-left-color: #f87171;">
        <div class="ci-title" style="color: #fca5a5;">🗺️ Regional Infrastructure Gap</div>
        <div class="ci-body">
            States like <b>{", ".join(worst_states)}</b> show a <b>{worst_rate:.1f}% late rate</b>. 
            This suggests a <b>logistics bottleneck</b> rather than a product quality issue. 
            Recommendation: Localized fulfillment centers for these high-risk zones.
        </div>
    </div>""", unsafe_allow_html=True)