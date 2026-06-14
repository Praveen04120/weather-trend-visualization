import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as plt_sns
import datetime

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Weather Trend Dashboard",
    page_icon="🌤️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- STYLING (Seaborn for dark theme consistency) ---
plt_sns.set_theme(style="darkgrid", rc={
    "axes.facecolor": "#0e1117",
    "figure.facecolor": "#0e1117",
    "text.color": "#fafafa",
    "axes.labelcolor": "#fafafa",
    "xtick.color": "#fafafa",
    "ytick.color": "#fafafa",
    "grid.color": "#333333"
})

# --- HELPER FUNCTIONS ---
@st.cache_data
def generate_sample_data():
    """Generates 1 year of realistic sample daily weather data."""
    np.random.seed(42)
    dates = pd.date_range(start="2025-01-01", end="2025-12-31", freq='D')
    
    # Simulate seasonal temperature variations
    base_temps = 15 + 15 * np.sin(2 * np.pi * dates.dayofyear / 365.25 - np.pi/2)
    
    high_temps = base_temps + np.random.normal(5, 3, size=len(dates))
    low_temps = base_temps - np.random.normal(5, 3, size=len(dates))
    
    df = pd.DataFrame({
        'Date': dates,
        'High Temperature': high_temps.round(1),
        'Low Temperature': low_temps.round(1)
    })
    
    df['Average Temperature'] = ((df['High Temperature'] + df['Low Temperature']) / 2).round(1)
    return df

@st.cache_data
def process_data(df):
    """Process the dataset according to requirements."""
    # Handle missing values
    missing_report = df.isnull().sum()
    df = df.dropna()
    
    # 1. Convert Date to datetime format
    df['Date'] = pd.to_datetime(df['Date'])
    
    # 2. Extract month information
    df['Month Name'] = df['Date'].dt.strftime('%B')
    df['Month Number'] = df['Date'].dt.month
    
    # 3. Calculate Monthly Average of High and Low Temperature
    monthly_stats = df.groupby(['Month Number', 'Month Name'])[['High Temperature', 'Low Temperature', 'Average Temperature']].mean().round(2).reset_index()
    monthly_max = df.groupby(['Month Number', 'Month Name'])['High Temperature'].max().round(2).reset_index()
    
    return df, monthly_stats, monthly_max, missing_report

# --- UI & LOGIC ---
st.title("🌤️ Historical Weather Trend Visualization")
st.markdown("Analyze historical weather data and visualize temperature trends over time.")

# Sidebar Data Input
st.sidebar.header("📁 Data Input")
uploaded_file = st.sidebar.file_uploader("Upload Weather CSV", type=['csv'])

if uploaded_file is not None:
    try:
        raw_data = pd.read_csv(uploaded_file)
        # Check required columns
        req_cols = ['Date', 'High Temperature', 'Low Temperature']
        if not all(col in raw_data.columns for col in req_cols):
            st.error(f"Uploaded CSV must contain columns: {', '.join(req_cols)}")
            st.stop()
        if 'Average Temperature' not in raw_data.columns:
             raw_data['Average Temperature'] = ((raw_data['High Temperature'] + raw_data['Low Temperature']) / 2).round(1)
    except Exception as e:
        st.error(f"Error reading file: {e}")
        st.stop()
else:
    raw_data = generate_sample_data()
    st.sidebar.info("Using auto-generated sample data for 1 year.")

# Process Data
df, monthly_avg, monthly_max, missing_report = process_data(raw_data)

# Sidebar Filters
st.sidebar.header("🔍 Filters")

# Month Selection
all_months = df['Month Name'].unique().tolist()
selected_months = st.sidebar.multiselect("Select Month(s)", all_months, default=all_months)

# Temperature Range Selection
min_temp = float(df['Low Temperature'].min())
max_temp = float(df['High Temperature'].max())
temp_range = st.sidebar.slider(
    "Filter by Temperature Range (°C)", 
    min_temp, max_temp, 
    (min_temp, max_temp)
)

# Apply filters
filtered_df = df[
    (df['Month Name'].isin(selected_months)) & 
    (df['High Temperature'] <= temp_range[1]) & 
    (df['Low Temperature'] >= temp_range[0])
]

filtered_monthly_avg = filtered_df.groupby(['Month Number', 'Month Name'])[['High Temperature', 'Low Temperature', 'Average Temperature']].mean().round(2).reset_index()

# --- DASHBOARD METRICS ---
st.markdown("### 📊 Key Performance Indicators")
if not filtered_df.empty:
    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    
    highest_temp = filtered_df['High Temperature'].max()
    lowest_temp = filtered_df['Low Temperature'].min()
    avg_annual_temp = filtered_df['Average Temperature'].mean()
    
    # Hottest month calculation
    hottest_month_data = filtered_df.groupby('Month Name')['Average Temperature'].mean().idxmax()
    
    kpi1.metric("Highest Recorded Temp", f"{highest_temp:.1f} °C")
    kpi2.metric("Lowest Recorded Temp", f"{lowest_temp:.1f} °C")
    kpi3.metric("Avg Annual Temp", f"{avg_annual_temp:.1f} °C")
    kpi4.metric("Hottest Month", hottest_month_data)
else:
    st.warning("No data available for the selected filters.")
    st.stop()

st.markdown("---")

# --- VISUALIZATIONS ---
st.markdown("### 📈 Visualizations")
col1, col2 = st.columns(2)

# Chart 1: Monthly High Temperature Trend
with col1:
    st.markdown("#### 1. Monthly Maximum Temperature Trend")
    fig1, ax1 = plt.subplots(figsize=(8, 4))
    # We use monthly_max which has the absolute max per month
    filtered_max = filtered_df.groupby('Month Name')['High Temperature'].max().reindex(selected_months).reset_index()
    plt_sns.lineplot(data=filtered_max, x='Month Name', y='High Temperature', marker='o', color='#f63366', ax=ax1)
    ax1.set_ylabel("Max Temp (°C)")
    ax1.set_xlabel("Month")
    ax1.tick_params(axis='x', rotation=45)
    st.pyplot(fig1)
    st.info("**Insight:** This chart displays the peak 'High Temperature' reached within each selected month, highlighting the hottest single days.")

# Chart 2: Monthly Low Temperature Trend
with col2:
    st.markdown("#### 2. Monthly Average Low Temperature Trend")
    fig2, ax2 = plt.subplots(figsize=(8, 4))
    plt_sns.lineplot(data=filtered_monthly_avg, x='Month Name', y='Low Temperature', marker='o', color='#00b4d8', ax=ax2)
    ax2.set_ylabel("Avg Low Temp (°C)")
    ax2.set_xlabel("Month")
    ax2.tick_params(axis='x', rotation=45)
    st.pyplot(fig2)
    st.info("**Insight:** Tracking the average low temperatures reveals how cold the nights get during the selected period.")

st.markdown("<br>", unsafe_allow_html=True)
col3, col4 = st.columns(2)

# Chart 3: Combined High vs Low Temperature Comparison Chart
with col3:
    st.markdown("#### 3. High vs Low Temperature Comparison")
    fig3, ax3 = plt.subplots(figsize=(8, 4))
    plt_sns.lineplot(data=filtered_monthly_avg, x='Month Name', y='High Temperature', marker='o', label='Avg High', color='#ff9f1c', ax=ax3)
    plt_sns.lineplot(data=filtered_monthly_avg, x='Month Name', y='Low Temperature', marker='o', label='Avg Low', color='#00b4d8', ax=ax3)
    ax3.set_ylabel("Temperature (°C)")
    ax3.set_xlabel("Month")
    ax3.tick_params(axis='x', rotation=45)
    ax3.legend()
    st.pyplot(fig3)
    st.info("**Insight:** This dual-line chart illustrates the temperature delta (gap) between daily highs and lows across the months.")

# Chart 4: Monthly Average Temperature Chart
with col4:
    st.markdown("#### 4. Monthly Average Temperature")
    fig4, ax4 = plt.subplots(figsize=(8, 4))
    plt_sns.barplot(data=filtered_monthly_avg, x='Month Name', y='Average Temperature', color='#4361ee', ax=ax4)
    ax4.set_ylabel("Avg Temp (°C)")
    ax4.set_xlabel("Month")
    ax4.tick_params(axis='x', rotation=45)
    st.pyplot(fig4)
    st.info("**Insight:** Bar chart representation of the overall average temperature for each month, showing broader seasonal shifts.")

st.markdown("---")

# --- DATA TABLES & SUMMARIES ---
st.markdown("### 📋 Data Exploration")

tab1, tab2, tab3, tab4 = st.tabs(["Monthly Stats Table", "Data Summary (Describe)", "Dataset Overview", "Missing Values Report"])

with tab1:
    st.markdown("**Monthly Weather Statistics Table**")
    st.dataframe(filtered_monthly_avg.style.format({"High Temperature": "{:.1f}", "Low Temperature": "{:.1f}", "Average Temperature": "{:.1f}"}), use_container_width=True)

with tab2:
    st.markdown("**Statistical Summary of Filtered Data**")
    st.dataframe(filtered_df.describe(), use_container_width=True)

with tab3:
    st.markdown("**Raw Data Overview**")
    st.dataframe(filtered_df, use_container_width=True)

with tab4:
    st.markdown("**Missing Value Handling Report**")
    if missing_report.sum() == 0:
        st.success("No missing values found in the dataset.")
    else:
        st.warning("Missing values were found and removed.")
        st.write(missing_report)

# --- EXPORT FEATURE ---
st.markdown("### 💾 Export Data")
@st.cache_data
def convert_df(df):
    return df.to_csv(index=False).encode('utf-8')

csv_data = convert_df(filtered_df)
st.download_button(
    label="Download Filtered Data as CSV",
    data=csv_data,
    file_name='weather_data_filtered.csv',
    mime='text/csv',
)
