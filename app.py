"""
Smart Railway Resource Planning System - Main Application
A comprehensive dashboard for railway resource optimization using data-driven insights.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import sys
import os

# Add modules to path
sys.path.append(os.path.dirname(__file__))

from modules.data_loader import load_data, get_data_summary
from modules.demand_predictor import DemandPredictor
from modules.resource_recommender import ResourceRecommender
from config import *
from data.generate_sample_data import generate_railway_data

# ============================================================================
# PAGE CONFIGURATION
# ============================================================================

st.set_page_config(
    page_title=APP_TITLE,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS
st.markdown("""
    <style>
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .metric-value {
        font-size: 32px;
        font-weight: bold;
    }
    .metric-label {
        font-size: 14px;
        opacity: 0.8;
    }
    </style>
""", unsafe_allow_html=True)

# ============================================================================
# SESSION STATE INITIALIZATION
# ============================================================================

if 'data' not in st.session_state:
    st.session_state.data = None
if 'predictor' not in st.session_state:
    st.session_state.predictor = None
if 'recommender' not in st.session_state:
    st.session_state.recommender = None

# ============================================================================
# SIDEBAR - DATA MANAGEMENT
# ============================================================================

st.sidebar.title("📊 Data Management")

data_source = st.sidebar.radio(
    "Select Data Source:",
    ["Upload CSV/Excel", "Generate Sample Data", "Use Demo Data"]
)

if data_source == "Upload CSV/Excel":
    uploaded_file = st.sidebar.file_uploader(
        "Upload your railway data (CSV or Excel)",
        type=['csv', 'xlsx', 'xls']
    )
    
    if uploaded_file:
        try:
            file_extension = uploaded_file.name.split('.')[-1].lower()
            if file_extension == 'csv':
                st.session_state.data = pd.read_csv(uploaded_file)
            else:
                st.session_state.data = pd.read_excel(uploaded_file)
            
            st.session_state.data = load_data(uploaded_file.name)
            st.sidebar.success("✅ Data loaded successfully!")
        except Exception as e:
            st.sidebar.error(f"Error loading file: {e}")

elif data_source == "Generate Sample Data":
    st.sidebar.write("Configure sample data generation:")
    
    num_records = st.sidebar.slider("Number of Records", 500, 10000, 5000, 500)
    months = st.sidebar.slider("Number of Months", 1, 12, 6)
    
    if st.sidebar.button("Generate Data"):
        with st.spinner("Generating sample data..."):
            start_date = datetime.now().replace(day=1) - timedelta(days=30*months)
            end_date = datetime.now()
            
            st.session_state.data = generate_railway_data(
                num_records=num_records,
                start_date=start_date.strftime('%Y-%m-%d'),
                end_date=end_date.strftime('%Y-%m-%d')
            )
            st.sidebar.success(f"✅ Generated {num_records} records")

else:  # Use Demo Data
    if st.sidebar.button("Load Demo Data"):
        with st.spinner("Loading demo data..."):
            st.session_state.data = generate_railway_data(num_records=3000)
            st.sidebar.success("✅ Demo data loaded")

# ============================================================================
# DATA VALIDATION AND PROCESSING
# ============================================================================

if st.session_state.data is not None:
    # Ensure datetime columns are in correct format
    if 'departure_time' in st.session_state.data.columns:
        st.session_state.data['departure_time'] = pd.to_datetime(
            st.session_state.data['departure_time']
        )
    if 'arrival_time' in st.session_state.data.columns:
        st.session_state.data['arrival_time'] = pd.to_datetime(
            st.session_state.data['arrival_time']
        )
    
    # Train predictor and recommender
    if st.session_state.predictor is None:
        st.session_state.predictor = DemandPredictor(model_type='random_forest')
        st.session_state.recommender = ResourceRecommender()
        
        with st.spinner("Training models..."):
            metrics = st.session_state.predictor.train(st.session_state.data)

# ============================================================================
# MAIN HEADER
# ============================================================================

col1, col2 = st.columns([0.7, 0.3])

with col1:
    st.title(f"{APP_ICON} {APP_TITLE}")
    st.markdown("*Optimize railway resources with data-driven insights*")

with col2:
    if st.session_state.data is not None:
        st.metric(
            label="📈 Records Loaded",
            value=f"{len(st.session_state.data):,}"
        )

st.divider()

# ============================================================================
# CHECK IF DATA IS LOADED
# ============================================================================

if st.session_state.data is None:
    st.info(
        "👋 Welcome! Please load data using the sidebar to get started. "
        "You can upload your own data, generate sample data, or use demo data."
    )
else:
    df = st.session_state.data
    
    # ========================================================================
    # TAB NAVIGATION
    # ========================================================================
    
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Dashboard",
        "📈 Demand Analysis",
        "🚂 Resource Recommendations",
        "🔮 Prediction Engine",
        "ℹ️ Data Overview"
    ])
    
    # ====================================================================
    # TAB 1: DASHBOARD
    # ====================================================================
    
    with tab1:
        st.header("Executive Dashboard")
        
        # Key Metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            avg_occupancy = df['occupancy_rate'].mean()
            st.metric(
                "Avg Occupancy Rate",
                f"{avg_occupancy:.1%}",
                delta=f"{avg_occupancy - 0.75:.1%}" if avg_occupancy > 0.75 else None,
                delta_color="inverse"
            )
        
        with col2:
            total_passengers = df['passenger_count'].sum()
            st.metric(
                "Total Passengers",
                f"{total_passengers:,.0f}",
                delta=f"{len(df)} journeys"
            )
        
        with col3:
            avg_delay = df['delay_minutes'].mean()
            st.metric(
                "Avg Delay",
                f"{avg_delay:.1f} min",
                delta="On time" if avg_delay < 5 else "Delayed",
                delta_color="inverse"
            )
        
        with col4:
            overcrowded = len(df[df['occupancy_rate'] > 0.85])
            st.metric(
                "Overcrowded Trips",
                f"{overcrowded}",
                delta=f"{overcrowded/len(df):.1%}",
                delta_color="inverse"
            )
        
        st.divider()
        
        # Occupancy Trend Over Time
        col1, col2 = st.columns([0.6, 0.4])
        
        with col1:
            df_time = df.set_index('departure_time').resample('D')['occupancy_rate'].mean()
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=df_time.index,
                y=df_time.values,
                mode='lines+markers',
                name='Daily Occupancy',
                line=dict(color='#667eea', width=2),
                fill='tozeroy'
            ))
            fig.add_hline(
                y=TARGET_OCCUPANCY_RATE,
                line_dash="dash",
                line_color="green",
                annotation_text="Target Occupancy",
                annotation_position="right"
            )
            fig.add_hline(
                y=OCCUPANCY_ALERT_THRESHOLD,
                line_dash="dash",
                line_color="red",
                annotation_text="Alert Threshold",
                annotation_position="right"
            )
            
            fig.update_layout(
                title="Occupancy Rate Trend",
                xaxis_title="Date",
                yaxis_title="Occupancy Rate",
                height=400,
                hovermode='x unified'
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Occupancy distribution
            fig = go.Figure(data=[go.Histogram(
                x=df['occupancy_rate'],
                nbinsx=30,
                marker_color='#667eea'
            )])
            fig.update_layout(
                title="Occupancy Distribution",
                xaxis_title="Occupancy Rate",
                yaxis_title="Frequency",
                height=400,
                showlegend=False
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Route Performance
        st.subheader("Route Performance Summary")
        
        route_perf = df.groupby('route').agg({
            'passenger_count': ['mean', 'max'],
            'occupancy_rate': 'mean',
            'train_id': 'count',
            'delay_minutes': 'mean'
        }).round(2)
        
        route_perf.columns = [
            'Avg Passengers', 'Peak Passengers', 'Avg Occupancy',
            'Total Trains', 'Avg Delay (min)'
        ]
        
        route_perf = route_perf.sort_values('Avg Occupancy', ascending=False)
        
        # Color code the dataframe
        def color_occupancy(val):
            if val > OCCUPANCY_ALERT_THRESHOLD:
                return 'background-color: #ffcccc'
            elif val > TARGET_OCCUPANCY_RATE:
                return 'background-color: #ffffcc'
            else:
                return 'background-color: #ccffcc'
        
        st.dataframe(
            route_perf.style.applymap(
                color_occupancy,
                subset=['Avg Occupancy']
            ),
            use_container_width=True
        )
    
    # ====================================================================
    # TAB 2: DEMAND ANALYSIS
    # ====================================================================
    
    with tab2:
        st.header("Demand Analysis & Patterns")
        
        col1, col2 = st.columns(2)
        
        with col1:
            selected_route = st.selectbox(
                "Select Route for Analysis",
                df['route'].unique(),
                key="demand_route"
            )
        
        with col2:
            time_period = st.select_slider(
                "Select Time Period (Hours)",
                options=list(range(0, 24)),
                value=(6, 22),
                key="demand_period"
            )
        
        # Filter data
        route_data = df[df['route'] == selected_route]
        
        # Hourly demand pattern
        st.subheader(f"Hourly Demand Pattern - {selected_route}")
        
        hourly_demand = route_data.groupby(
            route_data['departure_time'].dt.hour
        ).agg({
            'passenger_count': ['mean', 'max', 'min'],
            'occupancy_rate': 'mean'
        }).round(1)
        
        hourly_demand.columns = ['Avg', 'Peak', 'Min', 'Occupancy']
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=hourly_demand.index,
                y=hourly_demand['Avg'],
                name='Avg Passengers',
                marker_color='#667eea'
            ))
            fig.add_trace(go.Scatter(
                x=hourly_demand.index,
                y=hourly_demand['Peak'],
                name='Peak Passengers',
                mode='lines',
                line=dict(color='red', width=2, dash='dash')
            ))
            
            fig.update_layout(
                title="Passenger Demand by Hour",
                xaxis_title="Hour of Day",
                yaxis_title="Passenger Count",
                height=400,
                hovermode='x unified'
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=hourly_demand.index,
                y=hourly_demand['Occupancy'],
                mode='lines+markers',
                name='Occupancy',
                line=dict(color='#667eea', width=2),
                fill='tozeroy'
            ))
            fig.add_hline(
                y=OCCUPANCY_ALERT_THRESHOLD,
                line_dash="dash",
                line_color="red",
                annotation_text="Alert"
            )
            
            fig.update_layout(
                title="Hourly Occupancy Pattern",
                xaxis_title="Hour of Day",
                yaxis_title="Occupancy Rate",
                height=400,
                hovermode='x unified'
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        # Weekly pattern
        st.subheader("Weekly Pattern Analysis")
        
        day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        
        weekly_demand = route_data.groupby('day_of_week').agg({
            'passenger_count': 'mean',
            'occupancy_rate': 'mean'
        }).reindex(day_order)
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.bar(
                weekly_demand.reset_index(),
                x='day_of_week',
                y='passenger_count',
                title="Avg Passengers by Day",
                color='passenger_count',
                color_continuous_scale='Viridis',
                labels={'day_of_week': 'Day', 'passenger_count': 'Avg Passengers'}
            )
            fig.update_layout(height=400, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = px.bar(
                weekly_demand.reset_index(),
                x='day_of_week',
                y='occupancy_rate',
                title="Avg Occupancy by Day",
                color='occupancy_rate',
                color_continuous_scale='RdYlGn_r',
                labels={'day_of_week': 'Day', 'occupancy_rate': 'Avg Occupancy'}
            )
            fig.update_layout(height=400, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        
        # Peak times summary
        st.subheader("Peak Demand Windows")
        
        peak_hours = st.session_state.predictor.get_peak_hours(route_data, route=selected_route)
        
        col1, col2, col3 = st.columns(3)
        
        for idx, (hour, demand) in enumerate(peak_hours.items()):
            if idx == 0:
                col = col1
            elif idx == 1:
                col = col2
            else:
                col = col3
            
            with col:
                st.metric(
                    f"Peak Hour #{idx+1}",
                    f"{hour:02d}:00",
                    f"{demand:.0f} passengers"
                )
    
    # ====================================================================
    # TAB 3: RESOURCE RECOMMENDATIONS
    # ====================================================================
    
    with tab3:
        st.header("🚂 Resource Allocation Recommendations")
        
        recommendations = st.session_state.recommender.get_recommendations_summary(df)
        
        # Coach Recommendations
        st.subheader("Coach Allocation Optimization")
        
        coach_rec = recommendations['coach_recommendations']
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            add_coaches = coach_rec[coach_rec['Change'] > 0]['Change'].sum()
            st.metric("Coaches to Add", f"{int(add_coaches)}", delta="Capacity increase")
        
        with col2:
            remove_coaches = coach_rec[coach_rec['Change'] < 0]['Change'].abs().sum()
            st.metric("Coaches to Remove", f"{int(remove_coaches)}", delta="Reduce costs")
        
        with col3:
            maintain = len(coach_rec[coach_rec['Change'] == 0])
            st.metric("Routes to Maintain", f"{maintain}", delta="No change needed")
        
        st.dataframe(
            coach_rec.style.applymap(
                lambda x: 'color: green' if x > 0 else 'color: red' if x < 0 else '',
                subset=['Change']
            ),
            use_container_width=True,
            hide_index=True
        )
        
        st.divider()
        
        # Train Recommendations
        st.subheader("Additional Train Requirements")
        
        train_rec = recommendations['train_recommendations']
        high_demand_routes = train_rec[train_rec['Recommend Additional Train']]
        
        if len(high_demand_routes) > 0:
            st.warning(f"⚠️ {len(high_demand_routes)} route(s) need additional trains")
            st.dataframe(high_demand_routes, use_container_width=True)
        else:
            st.success("✅ Current train allocation is adequate")
        
        st.divider()
        
        # Occupancy Issues
        st.subheader("Overcrowding Analysis")
        
        occupancy_issues = recommendations['occupancy_issues']
        
        if len(occupancy_issues) > 0:
            st.error("🔴 Routes with persistent overcrowding:")
            st.dataframe(occupancy_issues, use_container_width=True)
        else:
            st.success("✅ No significant overcrowding detected")
        
        st.divider()
        
        # Platform Optimization
        st.subheader("Platform Utilization Analysis")
        
        platform_opt = recommendations['platform_optimization']
        
        fig = px.bar(
            platform_opt.reset_index(),
            x='platform_number',
            y='Trains Using',
            color='Utilization Status',
            title="Platform Usage Distribution",
            labels={'platform_number': 'Platform', 'Trains Using': 'Number of Trains'},
            color_discrete_map={
                'Underutilized': '#2ecc71',
                'Balanced': '#3498db',
                'Overutilized': '#e74c3c'
            }
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
        
        st.divider()
        
        # Impact Simulation
        st.subheader("Impact Simulation")
        
        st.info("Simulate the impact of resource changes on occupancy rates")
        
        col1, col2 = st.columns(2)
        
        with col1:
            coach_change = st.slider(
                "Coaches per train (change)",
                -5, 5, 0,
                help="Positive: Add coaches, Negative: Remove coaches"
            )
        
        with col2:
            train_addition = st.slider(
                "Additional trains per route",
                0, 5, 0,
                help="Number of new trains to add"
            )
        
        if st.button("Simulate Impact"):
            impact = st.session_state.recommender.calculate_resource_impact(
                df, coach_change, train_addition
            )
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric(
                    "Current Occupancy",
                    f"{impact['current_occupancy']:.1%}"
                )
            
            with col2:
                st.metric(
                    "New Occupancy",
                    f"{impact['new_occupancy']:.1%}",
                    delta=f"{impact['occupancy_reduction']:.1%}",
                    delta_color="inverse"
                )
            
            with col3:
                st.metric(
                    "Additional Capacity",
                    f"{impact['additional_capacity']:.0f} seats"
                )
    
    # ====================================================================
    # TAB 4: PREDICTION ENGINE
    # ====================================================================
    
    with tab4:
        st.header("🔮 Demand Prediction Engine")
        
        st.write("Predict passenger demand based on specific conditions")
        
        # Input parameters for prediction
        col1, col2, col3 = st.columns(3)
        
        with col1:
            pred_hour = st.slider("Hour of Day", 0, 23, 12)
        
        with col2:
            pred_day = st.selectbox(
                "Day of Week",
                ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
            )
        
        with col3:
            pred_season = st.selectbox("Season", ['winter', 'summer', 'monsoon'])
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            pred_route = st.selectbox("Route", df['route'].unique())
        
        with col2:
            pred_is_weekend = st.checkbox("Is Weekend/Holiday")
        
        with col3:
            pred_seats = st.number_input("Seat Capacity", 300, 1000, 600, 50)
        
        if st.button("Predict Demand"):
            # Prepare features for prediction
            route_mapping = {route: idx for idx, route in enumerate(df['route'].unique())}
            season_mapping = {'winter': 0, 'summer': 1, 'monsoon': 2}
            day_mapping = {
                'Monday': 0, 'Tuesday': 1, 'Wednesday': 2, 'Thursday': 3,
                'Friday': 4, 'Saturday': 5, 'Sunday': 6
            }
            
            features = {
                'hour': pred_hour,
                'day_of_month': 15,
                'month': 6,
                'week_of_year': 26,
                'route_encoded': route_mapping[pred_route],
                'season_encoded': season_mapping[pred_season],
                'is_weekend': int(day_mapping[pred_day] >= 5),
                'is_holiday': int(pred_is_weekend),
                'seat_capacity': pred_seats,
                'num_coaches': int(pred_seats / 60),
            }
            
            predicted_passengers = st.session_state.predictor.predict(features)
            predicted_occupancy = min(1.0, predicted_passengers / pred_seats)
            
            st.divider()
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric(
                    "Predicted Passengers",
                    f"{predicted_passengers:.0f}",
                    delta=f"out of {pred_seats} seats"
                )
            
            with col2:
                st.metric(
                    "Predicted Occupancy",
                    f"{predicted_occupancy:.1%}",
                    delta="Normal" if predicted_occupancy < OCCUPANCY_ALERT_THRESHOLD else "Alert",
                    delta_color="inverse" if predicted_occupancy >= OCCUPANCY_ALERT_THRESHOLD else "off"
                )
            
            with col3:
                coaches_needed = int(np.ceil(predicted_passengers / SEAT_PER_COACH))
                st.metric(
                    "Coaches Recommended",
                    f"{coaches_needed}",
                    delta=f"~{coaches_needed * 60} capacity"
                )
            
            # Recommendation
            st.divider()
            st.subheader("Recommendation")
            
            if predicted_occupancy > OCCUPANCY_ALERT_THRESHOLD:
                st.error(
                    f"⚠️ **ALERT**: Predicted occupancy ({predicted_occupancy:.1%}) "
                    f"exceeds threshold ({OCCUPANCY_ALERT_THRESHOLD:.1%}). "
                    f"Consider adding extra coaches or running an additional train."
                )
            elif predicted_occupancy > TARGET_OCCUPANCY_RATE:
                st.warning(
                    f"⚡ **CAUTION**: Predicted occupancy ({predicted_occupancy:.1%}) "
                    f"is above target ({TARGET_OCCUPANCY_RATE:.1%}). "
                    f"Monitor demand and be ready to add resources if needed."
                )
            else:
                st.success(
                    f"✅ **NORMAL**: Predicted occupancy ({predicted_occupancy:.1%}) "
                    f"is within target range. Current resource allocation is sufficient."
                )
    
    # ====================================================================
    # TAB 5: DATA OVERVIEW
    # ====================================================================
    
    with tab5:
        st.header("📋 Data Overview & Statistics")
        
        # Data Summary
        st.subheader("Dataset Summary")
        
        summary = get_data_summary(df)
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Records", f"{summary['total_records']:,}")
        
        with col2:
            st.metric("Unique Routes", summary['total_routes'])
        
        with col3:
            st.metric("Unique Trains", summary['total_trains'])
        
        with col4:
            st.metric("Avg Passengers", f"{summary['avg_passengers']:.0f}")
        
        st.info(f"**Date Range**: {summary['date_range']}")
        
        st.divider()
        
        # Detailed Statistics
        st.subheader("Statistical Summary")
        
        stats_cols = ['passenger_count', 'seat_capacity', 'occupancy_rate', 'delay_minutes']
        
        st.dataframe(
            df[stats_cols].describe().round(2),
            use_container_width=True
        )
        
        st.divider()
        
        # Data Quality Check
        st.subheader("Data Quality Report")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            missing_pct = (df.isna().sum() / len(df) * 100).max()
            st.metric("Missing Data %", f"{missing_pct:.2f}%")
        
        with col2:
            duplicate_pct = (df.duplicated().sum() / len(df) * 100)
            st.metric("Duplicate Records %", f"{duplicate_pct:.2f}%")
        
        with col3:
            date_span = (df['departure_time'].max() - df['departure_time'].min()).days
            st.metric("Date Range (Days)", f"{date_span}")
        
        # Raw Data Preview
        st.subheader("Raw Data Preview")
        
        n_rows = st.slider("Number of rows to display", 5, 100, 10)
        
        st.dataframe(
            df.head(n_rows),
            use_container_width=True,
            height=400
        )
        
        # Download option
        st.subheader("Export Data")
        
        csv = df.to_csv(index=False)
        st.download_button(
            label="Download data as CSV",
            data=csv,
            file_name="railway_analysis.csv",
            mime="text/csv"
        )

# ============================================================================
# FOOTER
# ============================================================================

st.divider()

col1, col2, col3 = st.columns([0.4, 0.2, 0.4])

with col2:
    st.caption("🚂 Smart Railway Resource Planning System v1.0")
