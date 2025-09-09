#!/usr/bin/env python3
"""
interactive er wait time dashboard
streamlit dashboard for visualizing and analyzing er wait times across ontario hospitals
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import sqlite3
from datetime import datetime, timedelta
import os

# page config
st.set_page_config(
    page_title="ER Wait Time Analysis - Ontario Hospitals",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# custom css
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 5px solid #1f77b4;
    }
    .stSelectbox > div > div {
        background-color: white;
    }
</style>
""", unsafe_allow_html=True)

class ERWaitTimeDashboard:
    def __init__(self):
        self.db_path = "../database/er_wait_times.db"
        self.load_data()
    
    def load_data(self):
        """load data from sqlite database"""
        try:
            conn = sqlite3.connect(self.db_path)
            
            # load main data
            query = """
            SELECT 
                h.hospital_name,
                h.region,
                h.hospital_type,
                w.date,
                w.wait_time_minutes,
                w.patient_volume,
                w.year,
                w.month,
                w.day_of_week,
                w.is_weekend,
                w.wait_time_category
            FROM wait_times w
            JOIN hospitals h ON w.hospital_id = h.hospital_id
            ORDER BY w.date, h.hospital_name
            """
            
            self.df = pd.read_sql_query(query, conn)
            self.df['date'] = pd.to_datetime(self.df['date'])
            
            # calc summary stats
            self.hospital_stats = self.df.groupby('hospital_name').agg({
                'wait_time_minutes': ['mean', 'median', 'std', 'count'],
                'region': 'first',
                'hospital_type': 'first'
            }).round(1)
            
            self.hospital_stats.columns = ['avg_wait_time', 'median_wait_time', 'std_wait_time', 'record_count', 'region', 'hospital_type']
            self.hospital_stats = self.hospital_stats.sort_values('avg_wait_time', ascending=False)
            
            conn.close()
            
        except Exception as e:
            st.error(f"error loading data: {str(e)}")
            st.info("run data acquisition and database setup scripts first")
            st.stop()
    
    def render_header(self):
        """Render the main header"""
        st.markdown('<h1 class="main-header">🏥 ER Wait Time Analysis - Ontario Hospitals</h1>', unsafe_allow_html=True)
        st.markdown("---")
    
    def render_sidebar(self):
        """render sidebar with filters"""
        st.sidebar.header("🔍 Filters & Controls")
        
        # date range filter
        st.sidebar.subheader("📅 Date Range")
        min_date = self.df['date'].min().date()
        max_date = self.df['date'].max().date()
        
        date_range = st.sidebar.date_input(
            "Select date range",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date
        )
        
        if len(date_range) == 2:
            start_date, end_date = date_range
            self.filtered_df = self.df[
                (self.df['date'].dt.date >= start_date) & 
                (self.df['date'].dt.date <= end_date)
            ]
        else:
            self.filtered_df = self.df
        
        # region filter
        st.sidebar.subheader("🌍 Region")
        regions = ['All'] + sorted(self.df['region'].unique().tolist())
        selected_region = st.sidebar.selectbox("Select region", regions)
        
        if selected_region != 'All':
            self.filtered_df = self.filtered_df[self.filtered_df['region'] == selected_region]
        
        # hospital type filter
        st.sidebar.subheader("🏥 Hospital Type")
        hospital_types = ['All'] + sorted(self.df['hospital_type'].unique().tolist())
        selected_type = st.sidebar.selectbox("Select hospital type", hospital_types)
        
        if selected_type != 'All':
            self.filtered_df = self.filtered_df[self.filtered_df['hospital_type'] == selected_type]
        
        # wait time threshold
        st.sidebar.subheader("⏱️ Wait Time Threshold")
        max_wait_time = st.sidebar.slider(
            "Maximum wait time (minutes)",
            min_value=30,
            max_value=480,
            value=480,
            step=30
        )
        
        self.filtered_df = self.filtered_df[self.filtered_df['wait_time_minutes'] <= max_wait_time]
    
    def render_overview_metrics(self):
        """Render overview metrics"""
        st.header("📊 Overview Metrics")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            avg_wait = self.filtered_df['wait_time_minutes'].mean()
            st.metric(
                label="Average Wait Time",
                value=f"{avg_wait:.1f} min",
                delta=f"{avg_wait - self.df['wait_time_minutes'].mean():.1f} vs overall"
            )
        
        with col2:
            median_wait = self.filtered_df['wait_time_minutes'].median()
            st.metric(
                label="Median Wait Time",
                value=f"{median_wait:.1f} min",
                delta=f"{median_wait - self.df['wait_time_minutes'].median():.1f} vs overall"
            )
        
        with col3:
            hospital_count = self.filtered_df['hospital_name'].nunique()
            st.metric(
                label="Hospitals Analyzed",
                value=hospital_count,
                delta=f"{hospital_count - self.df['hospital_name'].nunique()}" if hospital_count != self.df['hospital_name'].nunique() else None
            )
        
        with col4:
            total_records = len(self.filtered_df)
            st.metric(
                label="Total Records",
                value=f"{total_records:,}",
                delta=f"{total_records - len(self.df)}" if total_records != len(self.df) else None
            )
    
    def render_hospital_ranking(self):
        """render hospital performance ranking"""
        st.header("🏆 Hospital Performance Ranking")
        
        # calc filtered hospital stats
        filtered_hospital_stats = self.filtered_df.groupby('hospital_name').agg({
            'wait_time_minutes': ['mean', 'median', 'std', 'count'],
            'region': 'first',
            'hospital_type': 'first'
        }).round(1)
        
        filtered_hospital_stats.columns = ['avg_wait_time', 'median_wait_time', 'std_wait_time', 'record_count', 'region', 'hospital_type']
        filtered_hospital_stats = filtered_hospital_stats.sort_values('avg_wait_time', ascending=False)
        
        # show top 10
        st.subheader("Top 10 Hospitals (Highest Wait Times)")
        top_10 = filtered_hospital_stats.head(10)
        
        # create detailed table
        display_df = top_10[['avg_wait_time', 'median_wait_time', 'std_wait_time', 'region', 'hospital_type']].copy()
        display_df.columns = ['Avg Wait (min)', 'Median Wait (min)', 'Std Dev (min)', 'Region', 'Type']
        
        st.dataframe(display_df, use_container_width=True)
        
        # viz
        fig = px.bar(
            top_10.reset_index(),
            x='avg_wait_time',
            y='hospital_name',
            orientation='h',
            color='avg_wait_time',
            color_continuous_scale='Reds',
            title="Average Wait Times by Hospital",
            labels={'avg_wait_time': 'Average Wait Time (minutes)', 'hospital_name': 'Hospital'}
        )
        fig.update_layout(height=500, yaxis={'categoryorder': 'total ascending'})
        st.plotly_chart(fig, use_container_width=True)
    
    def render_regional_analysis(self):
        """render regional analysis"""
        st.header("🌍 Regional Analysis")
        
        # regional stats
        regional_stats = self.filtered_df.groupby('region').agg({
            'wait_time_minutes': ['mean', 'median', 'std', 'count'],
            'hospital_name': 'nunique'
        }).round(1)
        
        regional_stats.columns = ['avg_wait_time', 'median_wait_time', 'std_wait_time', 'record_count', 'hospital_count']
        regional_stats = regional_stats.sort_values('avg_wait_time', ascending=False)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Regional Performance Table")
            st.dataframe(regional_stats, use_container_width=True)
        
        with col2:
            st.subheader("Regional Comparison Chart")
            fig = px.bar(
                regional_stats.reset_index(),
                x='region',
                y='avg_wait_time',
                color='avg_wait_time',
                color_continuous_scale='Blues',
                title="Average Wait Times by Region"
            )
            fig.update_layout(xaxis_tickangle=-45)
            st.plotly_chart(fig, use_container_width=True)
    
    def render_temporal_analysis(self):
        """render temporal analysis"""
        st.header("📅 Temporal Analysis")
        
        # monthly trends
        monthly_stats = self.filtered_df.groupby('month').agg({
            'wait_time_minutes': ['mean', 'median', 'std', 'count']
        }).round(1)
        
        monthly_stats.columns = ['avg_wait_time', 'median_wait_time', 'std_wait_time', 'record_count']
        month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                      'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        monthly_stats.index = [month_names[i-1] for i in monthly_stats.index]
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Monthly Trends")
            monthly_df = monthly_stats.reset_index()
            monthly_df.columns = ['month', 'avg_wait_time', 'median_wait_time', 'std_wait_time', 'record_count']
            fig = px.line(
                monthly_df,
                x='month',
                y='avg_wait_time',
                title="Average Wait Times by Month",
                markers=True
            )
            fig.update_layout(xaxis_title="Month", yaxis_title="Average Wait Time (minutes)")
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("Weekend vs Weekday")
            weekend_stats = self.filtered_df.groupby('is_weekend')['wait_time_minutes'].agg(['mean', 'median']).round(1)
            weekend_stats.index = ['Weekday', 'Weekend']
            
            weekend_df = weekend_stats.reset_index()
            weekend_df.columns = ['is_weekend', 'mean', 'median']
            
            fig = px.bar(
                weekend_df,
                x='is_weekend',
                y='mean',
                color='is_weekend',
                title="Average Wait Times: Weekend vs Weekday",
                color_discrete_map={'Weekday': '#FF6B6B', 'Weekend': '#4ECDC4'}
            )
            fig.update_layout(xaxis_title="Day Type", yaxis_title="Average Wait Time (minutes)")
            st.plotly_chart(fig, use_container_width=True)
    
    def render_distribution_analysis(self):
        """render distribution analysis"""
        st.header("📊 Distribution Analysis")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Wait Time Distribution")
            fig = px.histogram(
                self.filtered_df,
                x='wait_time_minutes',
                nbins=50,
                title="Distribution of Wait Times",
                labels={'wait_time_minutes': 'Wait Time (minutes)', 'count': 'Frequency'}
            )
            fig.add_vline(x=self.filtered_df['wait_time_minutes'].mean(), 
                         line_dash="dash", line_color="red",
                         annotation_text=f"Mean: {self.filtered_df['wait_time_minutes'].mean():.1f} min")
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("Wait Time Categories")
            category_counts = self.filtered_df['wait_time_category'].value_counts()
            
            fig = px.pie(
                values=category_counts.values,
                names=category_counts.index,
                title="Distribution by Wait Time Category"
            )
            st.plotly_chart(fig, use_container_width=True)
    
    def render_hospital_type_analysis(self):
        """render hospital type analysis"""
        st.header("🏥 Hospital Type Analysis")
        
        hospital_type_stats = self.filtered_df.groupby('hospital_type').agg({
            'wait_time_minutes': ['mean', 'median', 'std', 'count'],
            'hospital_name': 'nunique'
        }).round(1)
        
        hospital_type_stats.columns = ['avg_wait_time', 'median_wait_time', 'std_wait_time', 'record_count', 'hospital_count']
        hospital_type_stats = hospital_type_stats.sort_values('avg_wait_time', ascending=False)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Hospital Type Performance")
            st.dataframe(hospital_type_stats, use_container_width=True)
        
        with col2:
            st.subheader("Hospital Type Comparison")
            fig = px.box(
                self.filtered_df,
                x='hospital_type',
                y='wait_time_minutes',
                title="Wait Time Distribution by Hospital Type",
                labels={'wait_time_minutes': 'Wait Time (minutes)', 'hospital_type': 'Hospital Type'}
            )
            st.plotly_chart(fig, use_container_width=True)
    
    def render_insights(self):
        """render key insights and recommendations"""
        st.header("🎯 Key Insights & Recommendations")
        
        # calc key metrics
        avg_wait = self.filtered_df['wait_time_minutes'].mean()
        median_wait = self.filtered_df['wait_time_minutes'].median()
        
        best_hospital = self.filtered_df.groupby('hospital_name')['wait_time_minutes'].mean().idxmin()
        worst_hospital = self.filtered_df.groupby('hospital_name')['wait_time_minutes'].mean().idxmax()
        best_wait = self.filtered_df.groupby('hospital_name')['wait_time_minutes'].mean().min()
        worst_wait = self.filtered_df.groupby('hospital_name')['wait_time_minutes'].mean().max()
        
        best_region = self.filtered_df.groupby('region')['wait_time_minutes'].mean().idxmin()
        worst_region = self.filtered_df.groupby('region')['wait_time_minutes'].mean().idxmax()
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Performance Summary")
            st.markdown(f"""
            - **Average Wait Time**: {avg_wait:.1f} minutes
            - **Median Wait Time**: {median_wait:.1f} minutes
            - **Best Performing Hospital**: {best_hospital} ({best_wait:.1f} min)
            - **Worst Performing Hospital**: {worst_hospital} ({worst_wait:.1f} min)
            - **Performance Gap**: {worst_wait - best_wait:.1f} minutes ({(worst_wait - best_wait)/best_wait*100:.1f}% higher)
            """)
        
        with col2:
            st.subheader("Regional Insights")
            st.markdown(f"""
            - **Best Region**: {best_region}
            - **Worst Region**: {worst_region}
            - **Total Regions Analyzed**: {self.filtered_df['region'].nunique()}
            - **Total Hospitals**: {self.filtered_df['hospital_name'].nunique()}
            - **Date Range**: {self.filtered_df['date'].min().strftime('%Y-%m-%d')} to {self.filtered_df['date'].max().strftime('%Y-%m-%d')}
            """)
        
        st.subheader("Recommendations")
        st.markdown("""
        1. **Focus on Worst Performers**: Target improvement efforts on hospitals with highest wait times
        2. **Regional Analysis**: Investigate factors contributing to regional disparities
        3. **Best Practice Sharing**: Study and replicate successful strategies from top-performing hospitals
        4. **Resource Allocation**: Consider patient volume patterns when allocating resources
        5. **Continuous Monitoring**: Implement regular monitoring and reporting systems
        """)
    
    def run(self):
        """run the dashboard"""
        self.render_header()
        self.render_sidebar()
        self.render_overview_metrics()
        
        # create tabs for different analyses
        tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
            "🏆 Hospital Ranking", "🌍 Regional Analysis", "📅 Temporal Analysis",
            "📊 Distribution", "🏥 Hospital Types", "🎯 Insights"
        ])
        
        with tab1:
            self.render_hospital_ranking()
        
        with tab2:
            self.render_regional_analysis()
        
        with tab3:
            self.render_temporal_analysis()
        
        with tab4:
            self.render_distribution_analysis()
        
        with tab5:
            self.render_hospital_type_analysis()
        
        with tab6:
            self.render_insights()

def main():
    """main function to run the dashboard"""
    try:
        dashboard = ERWaitTimeDashboard()
        dashboard.run()
    except Exception as e:
        st.error(f"error occurred: {str(e)}")
        st.info("ensure database is properly set up by running setup scripts first")

if __name__ == "__main__":
    main()
