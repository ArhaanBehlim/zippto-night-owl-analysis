import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Zippto Night Owl Dashboard", page_icon="🌙", layout="wide")

st.title("🌙 Zippto Night Owl: Profitability & Experiment Dashboard")
st.markdown("10-minute grocery app midnight-to-4 AM delivery analysis (Launch: 28 Sep 2026 – 22 Nov 2026)")

# Key Metrics Row
col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Delivered Orders (16w)", "316,981")
col2.metric("Night Order Share", "16.89%", "29,343 orders")
col3.metric("Night CM / Order", "-₹21.52", delta="vs ₹97.17 Day", delta_color="inverse")
col4.metric("Night Repeat Rate", "85.72%", "7,687 / 8,968 users")
col5.metric("Free Delivery Lift", "+14.85%", "0.7467 vs 0.6501")

st.divider()

# Load Summary Data
@st.cache_data
def load_data():
    city_gmv = pd.DataFrame({
        "City": ["Bengaluru", "Mumbai", "Gurugram", "Hyderabad"],
        "Net GMV (₹)": [32123771.74, 29164027.49, 17017372.66, 16815852.52],
        "Night Orders": [10070, 8973, 5239, 5061],
        "Night CM / Order (₹)": [-1.77, -9.41, -50.65, -52.14],
        "Store Night Cost (₹)": [515200, 515200, 515200, 515200],
    })
    day_vs_night = pd.DataFrame({
        "Period": ["Day", "Night"],
        "AOV (₹)": [575.30, 475.08],
        "On-Time %": [66.58, 80.31],
        "Refund Rate %": [1.81, 2.72],
        "CM / Order (₹)": [97.17, -21.52],
    })
    exp_df = pd.DataFrame({
        "Group": ["Control", "Free Delivery"],
        "Assigned Users": [20902, 21098],
        "Total Night Orders": [13589, 15754],
        "Night Orders / User": [0.6501, 0.7467],
    })
    return city_gmv, day_vs_night, exp_df

city_df, period_df, exp_df = load_data()

# Row 1: City Net GMV & City Night CM/Order
c1, c2 = st.columns(2)
with c1:
    st.subheader("Net GMV by City (Since Launch)")
    fig_gmv = px.bar(city_df, x="City", y="Net GMV (₹)", text_auto=".2s", color="City")
    fig_gmv.update_layout(showlegend=False)
    st.plotly_chart(fig_gmv, use_container_width=True)

with c2:
    st.subheader("Contribution Margin per Night Order by City (₹)")
    fig_cm = px.bar(
        city_df.sort_values("Night CM / Order (₹)"),
        x="City", y="Night CM / Order (₹)", text_auto=".2f",
        color="Night CM / Order (₹)", color_continuous_scale="RdYlGn"
    )
    st.plotly_chart(fig_cm, use_container_width=True)

# Row 2: Day vs Night Comparison & Experiment
c3, c4 = st.columns(2)
with c3:
    st.subheader("Day vs. Night Performance")
    metric_choice = st.selectbox("Select Metric", ["AOV (₹)", "On-Time %", "Refund Rate %", "CM / Order (₹)"])
    fig_comp = px.bar(period_df, x="Period", y=metric_choice, text_auto=".2f", color="Period")
    fig_comp.update_layout(showlegend=False)
    st.plotly_chart(fig_comp, use_container_width=True)

with c4:
    st.subheader("A/B Test: Free Delivery Experiment (+14.85% Lift)")
    fig_exp = px.bar(exp_df, x="Group", y="Night Orders / User", text_auto=".4f", color="Group")
    fig_exp.update_layout(showlegend=False)
    st.plotly_chart(fig_exp, use_container_width=True)

# Summary Table
st.subheader("Executive Recommendation")
st.info(
    "**Scale Bengaluru (-₹1.77/order) & Mumbai (-₹9.41/order)** where unit economics are close to break-even. "
    "**Consolidate night-enabled stores in Hyderabad (-₹52.14/order) & Gurugram (-₹50.65/order)** from 4 to 2 stores "
    "to cut fixed store-night burn (₹2,300/store-night) while introducing a minimum order value (MOV) to lift AOV."
)
