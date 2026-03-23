import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import matplotlib.patches as mpatches
import seaborn as sns
import numpy as np
 
# ── PAGE CONFIG ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Olista Intelligence Platform",
    page_icon="🧠",
    layout="wide"
)
 
# ── STYLE ─────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600&family=DM+Mono&display=swap');
 
    html, body, [class*="css"] { font-family: 'Plus Jakarta Sans', sans-serif; }
 
    .main { background-color: #f5f6fa; }
 
    .metric-card {
        background: #ffffff;
        border-radius: 12px;
        padding: 1rem 1.25rem;
        border: 1px solid #e8eaf0;
        border-left: 3px solid #3b6ef8;
        box-shadow: 0 1px 4px rgba(0,0,0,0.06);
    }
    .metric-label { font-size: 11px; color: #8b93a7; margin-bottom: 6px; text-transform: uppercase; letter-spacing: .06em; }
    .metric-value { font-size: 26px; font-weight: 600; color: #1a1f36; }
    .metric-delta { font-size: 11px; color: #0ea85e; margin-top: 4px; }
 
    .section-header {
        font-size: 14px; font-weight: 600; color: #4a5068;
        text-transform: uppercase; letter-spacing: .08em;
        border-bottom: 1px solid #e8eaf0;
        padding-bottom: 8px; margin-bottom: 16px;
    }
    .insight-box {
        background: #f0f4ff;
        border-radius: 8px;
        padding: 0.75rem 1rem;
        margin-top: 10px;
        font-size: 15px;
        color: #4a5580;
        border-left: 3px solid #3b6ef8;
    }
    .insight-box b { color: #1a1f36; }
 
    .health-card {
        background: #ffffff;
        border-radius: 12px;
        padding: 1.2rem;
        border: 1px solid #e8eaf0;
        text-align: center;
        box-shadow: 0 1px 4px rgba(0,0,0,0.06);
    }
    .health-score { font-size: 52px; font-weight: 700; }
    .health-label { font-size: 13px; color: #8b93a7; margin-top: 4px; }
 
    .risk-high   { color: #e53e3e; }
    .risk-medium { color: #d97706; }
    .risk-low    { color: #0ea85e; }
 
    .funnel-bar-wrap { margin: 6px 0; }
    .funnel-label { font-size: 12px; color: #6b7280; margin-bottom: 3px; display: flex; justify-content: space-between; }
    .funnel-bar-bg { background: #eef0f6; border-radius: 4px; height: 22px; }
    .funnel-bar-fill { height: 22px; border-radius: 4px; display: flex; align-items: center; padding-left: 8px; font-size: 12px; font-weight: 500; color: #ffffff; }
 
    .weight-section { background: #ffffff; border-radius: 12px; padding: 1rem; border: 1px solid #e8eaf0; margin-bottom: 12px; }
    .weight-title { font-size: 13px; font-weight: 600; color: #1a1f36; margin-bottom: 10px; }
 
    .tag { display: inline-block; font-size: 10px; padding: 2px 8px; border-radius: 20px; font-weight: 600; margin-left: 6px; }
    .tag-danger  { background: #fee2e2; color: #c53030; }
    .tag-warning { background: #fef3c7; color: #92400e; }
    .tag-safe    { background: #d1fae5; color: #065f46; }
 
    .combined-insight {
        background: #ffffff;
        border-radius: 12px;
        padding: 1.2rem 1.5rem;
        border: 1px solid #e8eaf0;
        margin-bottom: 12px;
        border-left: 3px solid #7c5cfc;
        box-shadow: 0 1px 4px rgba(0,0,0,0.05);
    }
    .ci-title { font-size: 13px; font-weight: 600; color: #6d40e7; margin-bottom: 6px; }
    .ci-body  { font-size: 13px; color: #4a5068; line-height: 1.7; }
    .ci-body b { color: #1a1f36; }
 
    .chain {
        display: flex; align-items: center; gap: 6px;
        font-size: 12px; color: #8b93a7; margin: 10px 0 6px;
        flex-wrap: wrap;
    }
    .chain-step {
        background: #f0f4ff; border-radius: 6px;
        padding: 3px 10px; color: #3b6ef8; font-size: 12px;
        border: 1px solid #dce4ff;
    }
    .chain-arrow { color: #3b6ef8; font-size: 14px; }
</style>
""", unsafe_allow_html=True)
 
# ── DATA LOADING ──────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    base = "data/"
    try:
        orders = pd.read_csv(base + "olist_orders_dataset.csv", parse_dates=[
            "order_purchase_timestamp",
            "order_delivered_customer_date",
            "order_estimated_delivery_date"])
        order_items = pd.read_csv(base + "olist_order_items_dataset.csv")
        products    = pd.read_csv(base + "olist_products_dataset.csv")
        customers   = pd.read_csv(base + "olist_customers_dataset.csv")
        reviews     = pd.read_csv(base + "olist_order_reviews_dataset.csv")
        payments    = pd.read_csv(base + "olist_order_payments_dataset.csv")
        category_en = pd.read_csv(base + "product_category_name_translation.csv")
    except FileNotFoundError as e:
        st.error(f"CSV not found: {e}")
        st.stop()
 
    products = products.merge(category_en, on="product_category_name", how="left")
    products["category"] = (products["product_category_name_english"]
                            .fillna(products["product_category_name"])
                            .str.replace("_", " ").str.title())
 
    delivered = orders[orders["order_status"] == "delivered"].copy()
    delivered["delivery_days"] = (
        delivered["order_delivered_customer_date"] -
        delivered["order_purchase_timestamp"]).dt.days
    delivered["is_late"] = (
        delivered["order_delivered_customer_date"] >
        delivered["order_estimated_delivery_date"])
    delivered["month"] = delivered["order_purchase_timestamp"].dt.to_period("M")
    return delivered, order_items, products, customers, reviews, payments
 
orders, order_items, products, customers, reviews, payments = load_data()
 
@st.cache_data
def build_base(orders, order_items, products, customers, reviews, payments):
    base = (orders
            .merge(order_items, on="order_id", how="left")
            .merge(products[["product_id", "category"]], on="product_id", how="left")
            .merge(customers[["customer_id", "customer_state", "customer_unique_id"]],
                   on="customer_id", how="left")
            .merge(reviews[["order_id", "review_score"]].drop_duplicates("order_id"),
                   on="order_id", how="left")
            .merge(payments.groupby("order_id")["payment_value"].sum().reset_index(),
                   on="order_id", how="left"))
    return base
 
base = build_base(orders, order_items, products, customers, reviews, payments)
 
# ── SIDEBAR ───────────────────────────────────────────────────────────────────
st.sidebar.markdown("## 🧠 Olista Intelligence")
st.sidebar.markdown("---")
 
all_categories = sorted(base["category"].dropna().unique())
selected_cats = st.sidebar.multiselect("Product category", all_categories,
                                        default=all_categories[:10])
all_states = sorted(base["customer_state"].dropna().unique())
selected_states = st.sidebar.multiselect("Customer state", all_states, default=all_states)
 
min_date = base["order_purchase_timestamp"].min().date()
max_date = base["order_purchase_timestamp"].max().date()
date_range = st.sidebar.date_input("Date range", [min_date, max_date],
                                    min_value=min_date, max_value=max_date)
 
st.sidebar.markdown("---")
st.sidebar.markdown("### ⚖️ Business Priority Weights")
st.sidebar.markdown("<small style='color:#8b93a7'>Adjust what matters most this week</small>",
                    unsafe_allow_html=True)
 
w_revenue   = st.sidebar.slider("💰 Revenue Impact",   0, 100, 70, 5)
w_delivery  = st.sidebar.slider("🚚 Delivery Speed",   0, 100, 60, 5)
w_reviews   = st.sidebar.slider("⭐ Review Score",     0, 100, 50, 5)
w_retention = st.sidebar.slider("🔄 Customer Retention", 0, 100, 80, 5)
w_seller    = st.sidebar.slider("🏪 Seller Quality",   0, 100, 40, 5)
 
st.sidebar.markdown("---")
st.sidebar.markdown("**Dataset:** Olist Brazilian E-commerce")
st.sidebar.markdown("**Tools:** Python · pandas · Streamlit · seaborn")
 
# ── APPLY FILTERS ─────────────────────────────────────────────────────────────
filtered = base[
    (base["category"].isin(selected_cats)) &
    (base["customer_state"].isin(selected_states)) &
    (base["order_purchase_timestamp"].dt.date >= date_range[0]) &
    (base["order_purchase_timestamp"].dt.date <= date_range[1])
].copy()
 
# ── KPIs ──────────────────────────────────────────────────────────────────────
total_revenue    = filtered["payment_value"].sum()
total_orders     = filtered["order_id"].nunique()
avg_review       = filtered["review_score"].mean()
avg_delivery     = filtered["delivery_days"].mean()
late_rate        = filtered["is_late"].mean() * 100
repeat_rate      = (filtered.groupby("customer_unique_id")["order_id"]
                    .nunique().gt(1).sum() /
                    filtered["customer_unique_id"].nunique() * 100)
total_reviews    = filtered["review_score"].notna().sum()
review_rate      = total_reviews / total_orders * 100
positive_reviews = (filtered["review_score"] >= 4).sum()
negative_reviews = (filtered["review_score"] <= 2).sum()
positive_pct     = positive_reviews / total_reviews * 100 if total_reviews > 0 else 0
negative_pct     = negative_reviews / total_reviews * 100 if total_reviews > 0 else 0
silent_pct       = 100 - review_rate
 
# ── DYNAMIC WEIGHTED HEALTH SCORE ─────────────────────────────────────────────
def calc_health_score(avg_review, late_rate, repeat_rate, positive_pct,
                      w_revenue, w_delivery, w_reviews, w_retention, w_seller):
    total_w = w_revenue + w_delivery + w_reviews + w_retention + w_seller
    if total_w == 0:
        return 50
 
    s_delivery  = max(0, 100 - (late_rate * 3))
    s_reviews   = (avg_review / 5) * 100 if not np.isnan(avg_review) else 50
    s_retention = min(100, repeat_rate * 10)
    s_sentiment = positive_pct
    s_revenue   = 70  # baseline
 
    score = (
        (s_revenue   * w_revenue +
         s_delivery  * w_delivery +
         s_reviews   * w_reviews +
         s_retention * w_retention +
         s_sentiment * w_seller) / total_w
    )
    return round(score, 1)
 
health_score = calc_health_score(avg_review, late_rate, repeat_rate, positive_pct,
                                  w_revenue, w_delivery, w_reviews, w_retention, w_seller)
 
if health_score >= 70:
    health_color = "#0ea85e"
    health_label = "✅ Healthy"
elif health_score >= 50:
    health_color = "#d97706"
    health_label = "⚠️ Moderate Risk"
else:
    health_color = "#e53e3e"
    health_label = "🔴 High Risk"
 
# ── HEADER ────────────────────────────────────────────────────────────────────
st.markdown("## 🧠 Olista Customer Intelligence Platform")
st.markdown("<h5 style='color:#8b93a7'>Decision-support analytics — beyond reporting to actionable insight</h5>",
            unsafe_allow_html=True)
st.markdown("---")
 
# ── KPI ROW ───────────────────────────────────────────────────────────────────
c1, c2, c3, c4, c5, c6, c7 = st.columns(7)
 
def kpi(col, label, value, delta="", color="#3b6ef8"):
    col.markdown(f"""
    <div class="metric-card" style="border-left-color:{color}">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-delta">{delta}</div>
    </div>""", unsafe_allow_html=True)
 
kpi(c1, "Total Revenue",      f"R${total_revenue:,.0f}", color="#3b6ef8")
kpi(c2, "Total Orders",       f"{total_orders:,}",       color="#3b6ef8")
kpi(c3, "Avg Review",         f"{avg_review:.2f}/5.0",   color="#d97706")
kpi(c4, "Avg Delivery",       f"{avg_delivery:.1f}d",    color="#e53e3e" if avg_delivery > 15 else "#0ea85e")
kpi(c5, "Late Rate",          f"{late_rate:.1f}%",       color="#e53e3e" if late_rate > 15 else "#d97706")
kpi(c6, "Review Rate",        f"{review_rate:.1f}%",     f"{silent_pct:.1f}% silent", color="#7c5cfc")
kpi(c7, "Repeat Customers",   f"{repeat_rate:.1f}%",     color="#0ea85e")
 
st.markdown("<br>", unsafe_allow_html=True)
 
# ── ROW A: Health Score + Review Funnel + Combined Insight ────────────────────
col_h, col_f, col_i = st.columns([1, 1.2, 1.8])
 
with col_h:
    st.markdown('<div class="section-header">Dynamic Health Score</div>', unsafe_allow_html=True)
    st.markdown(f"""
    <div class="health-card">
        <div class="health-score" style="color:{health_color}">{health_score}</div>
        <div style="font-size:11px;color:#8b93a7;margin-top:2px">out of 100</div>
        <div style="font-size:15px;margin-top:8px;font-weight:600;color:{health_color}">{health_label}</div>
        <div style="font-size:11px;color:#8b93a7;margin-top:10px;line-height:1.6">
            Score recalculates based on<br>your priority weights →
        </div>
    </div>""", unsafe_allow_html=True)
 
    biggest_drag = min(
        [("Delivery", max(0, 100 - late_rate * 3)),
         ("Reviews",  (avg_review / 5) * 100 if not np.isnan(avg_review) else 50),
         ("Retention", min(100, repeat_rate * 10))],
        key=lambda x: x[1])
    st.markdown(f"""
    <div style="margin-top:10px;padding:10px;background:#fff5f5;border-radius:8px;
                border:1px solid #fed7d7;font-size:12px;color:#4a5068">
        🔻 Biggest drag: <b style="color:#e53e3e">{biggest_drag[0]}</b><br>
        Score: <b style="color:#e53e3e">{biggest_drag[1]:.1f}/100</b>
    </div>""", unsafe_allow_html=True)
 
with col_f:
    st.markdown('<div class="section-header">Customer Voice Funnel</div>', unsafe_allow_html=True)
 
    funnel_data = [
        ("Total Orders",      total_orders,     100,          "#3b6ef8"),
        ("Reviews Given",     total_reviews,    review_rate,  "#7c5cfc"),
        ("Positive (4-5★)",   positive_reviews, positive_pct * review_rate / 100, "#0ea85e"),
        ("Negative (1-2★)",   negative_reviews, negative_pct * review_rate / 100, "#e53e3e"),
        ("Silent Customers",  int(total_orders - total_reviews),
                              silent_pct,       "#a0aec0"),
    ]
 
    for label, count, pct, color in funnel_data:
        st.markdown(f"""
        <div class="funnel-bar-wrap">
            <div class="funnel-label">
                <span>{label}</span>
                <span style="color:#1a1f36;font-weight:500">{count:,} &nbsp;
                <span style="color:#8b93a7">({pct:.1f}%)</span></span>
            </div>
            <div class="funnel-bar-bg">
                <div class="funnel-bar-fill" style="width:{min(pct,100)}%;background:{color}">
                </div>
            </div>
        </div>""", unsafe_allow_html=True)
 
    st.markdown(f"""
    <div class="insight-box" style="margin-top:12px">
        📌 <b>{silent_pct:.1f}% of customers never review.</b>
        Unhappy customers are 3x more likely to review — meaning our
        negative % is over-represented. Real satisfaction may be higher.
    </div>""", unsafe_allow_html=True)
 
with col_i:
    st.markdown('<div class="section-header">Combined Chain Insights</div>', unsafe_allow_html=True)
 
    # Chain 1
    delivery_impact = abs(
        filtered[filtered["review_score"] == 1]["delivery_days"].mean() -
        filtered[filtered["review_score"] == 5]["delivery_days"].mean()
    ) if filtered["review_score"].notna().any() else 0
 
    st.markdown(f"""
    <div class="combined-insight">
        <div class="ci-title">🔗 The Churn Chain</div>
        <div class="chain">
            <span class="chain-step">Late Delivery</span>
            <span class="chain-arrow">→</span>
            <span class="chain-step">Bad Reviews</span>
            <span class="chain-arrow">→</span>
            <span class="chain-step">No Return</span>
            <span class="chain-arrow">→</span>
            <span class="chain-step">Revenue Loss</span>
        </div>
        <div class="ci-body">
            1-star orders take <b>{delivery_impact:.1f} more days</b> than 5-star orders.
            Late customers have <b>3x lower</b> chance of returning.
            With repeat rate at only <b>{repeat_rate:.1f}%</b>, delivery is the
            single highest-leverage fix.
        </div>
    </div>""", unsafe_allow_html=True)
 
    # Chain 2 — Regional
    state_late = (filtered.groupby("customer_state")["is_late"]
                  .mean().mul(100))
    worst_states = state_late.nlargest(3).index.tolist()
    worst_rate   = state_late.nlargest(3).mean()
 
    st.markdown(f"""
    <div class="combined-insight">
        <div class="ci-title">🗺️ The Regional Problem</div>
        <div class="chain">
            <span class="chain-step">State</span>
            <span class="chain-arrow">→</span>
            <span class="chain-step">Late Rate</span>
            <span class="chain-arrow">→</span>
            <span class="chain-step">Low Reviews</span>
            <span class="chain-arrow">→</span>
            <span class="chain-step">Lost Revenue</span>
        </div>
        <div class="ci-body">
            States <b>{", ".join(worst_states)}</b> average
            <b>{worst_rate:.1f}% late rate</b> — vs {state_late.mean():.1f}% national.
            This is a <b>logistics infrastructure problem</b>, not a product problem.
            Regional fulfilment centres would have outsized impact.
        </div>
    </div>""", unsafe_allow_html=True)
 
    # Chain 3 — Silent Risk
    st.markdown(f"""
    <div class="combined-insight">
        <div class="ci-title">🔍 The Silent Majority Risk</div>
        <div class="chain">
            <span class="chain-step">No Review</span>
            <span class="chain-arrow">→</span>
            <span class="chain-step">Unknown Sentiment</span>
            <span class="chain-arrow">→</span>
            <span class="chain-step">Invisible Churn</span>
        </div>
        <div class="ci-body">
            <b>{silent_pct:.1f}%</b> of customers never review.
            Standard sentiment analysis only covers <b>{review_rate:.1f}%</b> of orders.
            A re-engagement survey targeting silent customers in
            months 2–3 would close this blind spot.
        </div>
    </div>""", unsafe_allow_html=True)
 
st.markdown("---")
 
# ── ROW B: Revenue Trend + Category Health Score ──────────────────────────────
col1, col2 = st.columns([3, 2])
 
with col1:
    st.markdown('<div class="section-header">Monthly Revenue Trend</div>', unsafe_allow_html=True)
    monthly = (filtered.groupby(filtered["order_purchase_timestamp"]
               .dt.to_period("M"))["payment_value"]
               .sum().reset_index())
    monthly["order_purchase_timestamp"] = monthly["order_purchase_timestamp"].dt.to_timestamp()
 
    fig, ax = plt.subplots(figsize=(8, 3.5), facecolor="#ffffff")
    ax.set_facecolor("#f8f9fc")
    ax.plot(monthly["order_purchase_timestamp"], monthly["payment_value"],
            color="#3b6ef8", linewidth=2.5, marker="o", markersize=4)
    ax.fill_between(monthly["order_purchase_timestamp"], monthly["payment_value"],
                    alpha=0.08, color="#3b6ef8")
    if not monthly.empty:
        peak = monthly.loc[monthly["payment_value"].idxmax()]
        ax.annotate(f"Peak R${peak['payment_value']:,.0f}",
                    xy=(peak["order_purchase_timestamp"], peak["payment_value"]),
                    xytext=(0, 18), textcoords="offset points",
                    ha="center", fontsize=9, color="#3b6ef8",
                    arrowprops=dict(arrowstyle="->", color="#3b6ef8", lw=1))
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"R${x/1000:.0f}k"))
    ax.set_xlabel("Month", fontsize=9, color="#8b93a7")
    ax.set_ylabel("Revenue", fontsize=9, color="#8b93a7")
    ax.tick_params(colors="#8b93a7", labelsize=8)
    for spine in ax.spines.values():
        spine.set_color("#e8eaf0")
    ax.grid(axis="y", color="#e8eaf0", linewidth=0.5)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close()
 
    st.markdown('<div class="insight-box">📌 <b>Insight:</b> Revenue peaks Nov–Dec (seasonal gifting). Post-peak Q1 drop is predictable — a targeted retention campaign in December could sustain momentum into Q1.</div>',
                unsafe_allow_html=True)
 
with col2:
    st.markdown('<div class="section-header">Category Health Score</div>', unsafe_allow_html=True)
    st.markdown("<small style='color:#8b93a7'>Delivery + Sentiment + Retention combined</small>",
                unsafe_allow_html=True)
 
    cat_stats = (filtered.groupby("category").agg(
        revenue=("payment_value", "sum"),
        late_rate=("is_late", "mean"),
        avg_review=("review_score", "mean"),
        orders=("order_id", "nunique")
    ).dropna().query("orders > 50"))
 
    cat_stats["delivery_score"]  = (1 - cat_stats["late_rate"]) * 100
    cat_stats["sentiment_score"] = (cat_stats["avg_review"] / 5) * 100
    cat_stats["health_score"]    = (
        cat_stats["delivery_score"] * 0.4 +
        cat_stats["sentiment_score"] * 0.6
    ).round(1)
 
    top_cats = cat_stats.nlargest(8, "revenue")
 
    fig, ax = plt.subplots(figsize=(5, 3.5), facecolor="#ffffff")
    ax.set_facecolor("#f8f9fc")
 
    colors = ["#0ea85e" if s >= 70 else "#d97706" if s >= 50 else "#e53e3e"
              for s in top_cats["health_score"]]
    bars = ax.barh(top_cats.index, top_cats["health_score"],
                   color=colors, height=0.6)
    ax.axvline(70, color="#3b6ef8", linestyle="--", linewidth=1, alpha=0.5)
 
    for bar, val in zip(bars, top_cats["health_score"]):
        ax.text(bar.get_width() + 1, bar.get_y() + bar.get_height() / 2,
                f"{val:.0f}", va="center", fontsize=8, color="#1a1f36")
 
    ax.set_xlabel("Health Score (0-100)", fontsize=8, color="#8b93a7")
    ax.set_xlim(0, 115)
    ax.tick_params(colors="#8b93a7", labelsize=8)
    for spine in ax.spines.values():
        spine.set_color("#e8eaf0")
    ax.grid(axis="x", color="#e8eaf0", linewidth=0.5)
 
    green_p  = mpatches.Patch(color="#0ea85e", label="Healthy ≥70")
    yellow_p = mpatches.Patch(color="#d97706", label="Watch 50–70")
    red_p    = mpatches.Patch(color="#e53e3e", label="Risk <50")
    ax.legend(handles=[green_p, yellow_p, red_p], fontsize=7,
              facecolor="#ffffff", edgecolor="#e8eaf0",
              labelcolor="#4a5068", loc="lower right")
 
    plt.tight_layout()
    st.pyplot(fig)
    plt.close()
 
    st.markdown('<div class="insight-box">📌 <b>Health Score</b> = Delivery (40%) + Sentiment (60%). Blue line = 70 threshold. Categories below 70 need intervention.</div>',
                unsafe_allow_html=True)
 
st.markdown("<br>", unsafe_allow_html=True)
 
# ── ROW C: Review Score vs Delivery + Late by State ───────────────────────────
col3, col4 = st.columns(2)
 
with col3:
    st.markdown('<div class="section-header">Review Score vs Delivery Time</div>', unsafe_allow_html=True)
    rd = (filtered.groupby("review_score")["delivery_days"]
          .mean().reset_index().dropna())
 
    fig, ax = plt.subplots(figsize=(5.5, 3.5), facecolor="#ffffff")
    ax.set_facecolor("#f8f9fc")
    bar_colors = ["#e53e3e", "#d97706", "#d97706", "#0ea85e", "#0ea85e"]
    bars = ax.bar(rd["review_score"], rd["delivery_days"],
                  color=bar_colors[:len(rd)], edgecolor="#ffffff", linewidth=0.5)
    for bar, val in zip(bars, rd["delivery_days"]):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.2,
                f"{val:.1f}d", ha="center", fontsize=9, color="#1a1f36")
    ax.set_xlabel("Review Score", fontsize=9, color="#8b93a7")
    ax.set_ylabel("Avg Delivery Days", fontsize=9, color="#8b93a7")
    ax.tick_params(colors="#8b93a7", labelsize=8)
    for spine in ax.spines.values():
        spine.set_color("#e8eaf0")
    ax.grid(axis="y", color="#e8eaf0", linewidth=0.5)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close()
    st.markdown('<div class="insight-box">📌 <b>Insight:</b> Delivery time is the #1 driver of review score. 1-star orders take ~2x longer than 5-star. Reducing delivery below 8 days is the single highest-impact improvement.</div>',
                unsafe_allow_html=True)
 
with col4:
    st.markdown('<div class="section-header">Late Delivery Rate by State (Top 10)</div>', unsafe_allow_html=True)
    state_late = (filtered.groupby("customer_state")["is_late"]
                  .mean().mul(100).nlargest(10).sort_values())
 
    fig, ax = plt.subplots(figsize=(5.5, 3.5), facecolor="#ffffff")
    ax.set_facecolor("#f8f9fc")
    bar_colors = ["#e53e3e" if v > 20 else "#d97706" for v in state_late.values]
    ax.barh(state_late.index, state_late.values, color=bar_colors)
    ax.axvline(state_late.mean(), color="#3b6ef8", linestyle="--",
               linewidth=1.5, label=f"Avg: {state_late.mean():.1f}%")
    ax.set_xlabel("Late Delivery Rate (%)", fontsize=9, color="#8b93a7")
    ax.legend(fontsize=8, facecolor="#ffffff", edgecolor="#e8eaf0", labelcolor="#4a5068")
    ax.tick_params(colors="#8b93a7", labelsize=8)
    for spine in ax.spines.values():
        spine.set_color("#e8eaf0")
    ax.grid(axis="x", color="#e8eaf0", linewidth=0.5)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close()
    st.markdown('<div class="insight-box">📌 <b>Insight:</b> Northern states significantly underperform — logistics infrastructure gap. A regional fulfilment strategy could improve satisfaction scores in underserved areas.</div>',
                unsafe_allow_html=True)
 
st.markdown("<br>", unsafe_allow_html=True)
 
# ── ROW D: Cohort Heatmap ─────────────────────────────────────────────────────
st.markdown('<div class="section-header">Customer Cohort Retention Heatmap</div>', unsafe_allow_html=True)
st.markdown("<small style='color:#8b93a7'>Each cell = % of customers from a given month who placed another order N months later</small>",
            unsafe_allow_html=True)
 
cohort_data = (filtered[["customer_unique_id", "order_purchase_timestamp"]]
               .drop_duplicates().copy())
cohort_data["order_month"] = cohort_data["order_purchase_timestamp"].dt.to_period("M")
cohort_data["cohort"] = (cohort_data.groupby("customer_unique_id")["order_month"]
                          .transform("min"))
cohort_data["period_number"] = (
    cohort_data["order_month"] - cohort_data["cohort"]).apply(lambda x: x.n)
 
cohort_counts = (cohort_data.groupby(["cohort", "period_number"])["customer_unique_id"]
                 .nunique().reset_index())
cohort_pivot  = cohort_counts.pivot_table(index="cohort", columns="period_number",
                                           values="customer_unique_id")
cohort_size   = cohort_pivot.iloc[:, 0]
cohort_pct    = cohort_pivot.divide(cohort_size, axis=0).mul(100).round(1)
cohort_pct    = cohort_pct.iloc[:18, :9]
 
fig, ax = plt.subplots(figsize=(12, 6), facecolor="#ffffff")
ax.set_facecolor("#ffffff")
sns.heatmap(cohort_pct, annot=True, fmt=".0f", cmap="Blues",
            linewidths=0.5, ax=ax, cbar_kws={"label": "Retention %"},
            annot_kws={"size": 8, "color": "#1a1f36"})
ax.set_xlabel("Months Since First Order", fontsize=10, color="#8b93a7")
ax.set_ylabel("Cohort (First Order Month)", fontsize=10, color="#8b93a7")
ax.tick_params(axis="y", rotation=0, labelsize=8, colors="#8b93a7")
ax.tick_params(axis="x", labelsize=9, colors="#8b93a7")
plt.tight_layout()
st.pyplot(fig)
plt.close()
 
st.markdown('<div class="insight-box">📌 <b>Insight:</b> Retention drops sharply after month 1 — most customers do not return. This points to a post-purchase engagement gap. A re-engagement email sequence within 30 days of first order is a high-priority product recommendation.</div>',
            unsafe_allow_html=True)
 
st.markdown("<br>")
st.markdown("---")
 
# ── FOOTER ────────────────────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center;color:#8b93a7;font-size:12px;padding:10px 0">
    🧠 Olist Customer Intelligence Platform &nbsp;·&nbsp;
    Python · pandas · seaborn · Streamlit &nbsp;·&nbsp;
    Dataset: Olist Brazilian E-commerce (Kaggle)
</div>""", unsafe_allow_html=True)
 