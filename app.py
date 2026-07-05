import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# 1. Dashboard Layout Page Configuration
st.set_page_config(page_title="Superstore Master Analytics Dashboard", layout="wide")
st.title("📊 Superstore Business Intelligence Dashboard")
st.write("An end-to-end performance tracking system presenting historical trends, profit distributions, and pricing audits.")

# 2. Safe Data Loading Mechanism
@st.cache_data
def load_data():
    # Utilizing windows-1252 to bypass the classic file encoding restrictions smoothly
    data = pd.read_csv("data/Superstore.csv", encoding="windows-1252")
    # Convert dates to datetime immediately for accurate timeline plotting
    data['Order Date'] = pd.to_datetime(data['Order Date'])
    return data

df = load_data()

# 3. Setting Up Clean Structural Dashboard Tabs 
tab1, tab2, tab3, tab4 = st.tabs([
    "📈 Regional Performance", 
    "💰 Department Profits & Losses", 
    "📅 Monthly Sales Trends", 
    "🔍 Markdown & Pricing Audits"
])

# --- TAB 1: REGIONAL MARKET PERFORMANCE ---
with tab1:
    st.header("Geographic Market Performance")
    
    # Regional Filtering Configuration Sidebar elements moved to page body
    available_regions = df['Region'].unique()
    selected_region = st.selectbox("Filter Metrics by Market Region:", available_regions, key="reg_box")
    filtered_df = df[df['Region'] == selected_region]
    
    # KPI Grid Layout Cards
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(label="Total Sales Volume", value=f"${round(filtered_df['Sales'].sum(), 2):,}")
    with col2:
        st.metric(label="Net Section Profit", value=f"${round(filtered_df['Profit'].sum(), 2):,}")
    with col3:
        st.metric(label="Average Discount Rate", value=f"{round(filtered_df['Discount'].mean() * 100, 1)}%")
        
    st.dataframe(filtered_df.head(20), use_container_width=True)

# --- TAB 2: DEPARTMENTAL PROFITS & LOSSES ---
with tab2:
    st.header("Financial Performance Breakdown")
    col_left, col_right = st.columns(2)
    
    with col_left:
        st.subheader("Accumulated Profit by Main Category")
        category_profit = df.groupby('Category')['Profit'].sum().reset_index()
        fig1, ax1 = plt.subplots(figsize=(6, 4))
        sns.barplot(x="Category", y="Profit", data=category_profit, palette="viridis", ax=ax1)
        ax1.set_ylabel("Total Profit ($)")
        st.pyplot(fig1)
        
    with col_right:
        st.subheader("Product Sub-Categories Driving Financial Losses")
        losses = df[df['Profit'] < 0]
        sub_cat_losses = losses.groupby('Sub-Category')['Profit'].sum().reset_index().sort_values(by='Profit')
        fig2, ax2 = plt.subplots(figsize=(6, 4))
        sns.barplot(x="Profit", y="Sub-Category", data=sub_cat_losses, palette="Reds_r", ax=ax2)
        ax2.set_xlabel("Total Loss ($)")
        st.pyplot(fig2)
        st.caption("Insight: Deep negative values pinpoint items damaged by extreme promotional markdowns or freight return losses.")

# --- TAB 3: MONTHLY TIME-SERIES REVENUE TRENDS ---
with tab3:
    st.header("Historical Sales & Profit Timeline Trends")
    
    df['Year_Month'] = df['Order Date'].dt.to_period('M')
    monthly_trends = df.groupby('Year_Month')[['Sales', 'Profit']].sum().reset_index()
    monthly_trends['Year_Month'] = monthly_trends['Year_Month'].astype(str)
    
    fig3, ax3 = plt.subplots(figsize=(12, 4.5))
    ax3.plot(monthly_trends['Year_Month'], monthly_trends['Sales'], marker='o', label='Gross Sales', color='#1f77b4', linewidth=2)
    ax3.plot(monthly_trends['Year_Month'], monthly_trends['Profit'], marker='s', label='Net Profit', color='#2ca02c', linewidth=2)
    ax3.set_ylabel("Value ($)")
    ax3.set_title("Store Monthly Revenue Trajectory")
    plt.xticks(rotation=45)
    ax3.legend()
    st.pyplot(fig3)

# --- TAB 4: PRICING & DISCOUNT AUDITS ---
with tab4:
    st.header("The Operational Impact of Discounts on Profit Margins")
    
    fig4, ax4 = plt.subplots(figsize=(10, 5))
    sns.scatterplot(x='Discount', y='Profit', data=df, alpha=0.5, hue='Category', palette='Set1', s=40, ax=ax4)
    ax4.axhline(0, color='black', linestyle='--', alpha=0.6)
    ax4.set_xlabel("Discount Percentage Applied (0.2 = 20%, 0.8 = 80%)")
    ax4.set_ylabel("Net Profit/Loss per Transaction ($)")
    
    st.pyplot(fig4)
    st.info("💡 Strategic Analytical Takeaway: Notice how nearly all transactions aggressively dip straight below the red $0 break-even baseline into severe financial losses once promotional markdowns slip past the 20% limit.")