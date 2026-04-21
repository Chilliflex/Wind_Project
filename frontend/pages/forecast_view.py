
"""
frontend/pages/forecast_view.py
Detailed forecast view page
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from typing import Dict, Any, Optional
from frontend.components.visualization import Visualization
from utils.logger import logger

class ForecastViewPage:
    """Detailed forecast view page"""
    
    @staticmethod
    def render(df: pd.DataFrame, summary: Dict[str, Any], 
              metadata: Dict[str, Any]) -> None:
        """
        Render detailed forecast view
        
        Args:
            df: DataFrame with forecast data
            summary: Summary statistics
            metadata: Metadata dictionary
        """
        try:
            # Display summary metrics
            st.subheader("📊 Forecast Summary")
            ForecastViewPage.display_summary_metrics(summary)
            
            st.markdown("---")
            
            # Display charts in tabs
            st.subheader("📈 Detailed Visualizations")
            
            tab1, tab2, tab3, tab4, tab5 = st.tabs(
                ["Power Output", "Wind Speed", "Wind Direction", "Temperature", "Air Density"]
            )
            
            with tab1:
                st.write("**Power Generation Forecast with Confidence Intervals**")
                Visualization.plot_power_forecast(df)
            
            with tab2:
                st.write("**Wind Speed at Different Heights**")
                Visualization.plot_wind_speed(df)
            
            with tab3:
                st.write("**Wind Direction Analysis**")
                ForecastViewPage.plot_wind_direction_timeseries(df)
            
            with tab4:
                st.write("**Temperature Forecast**")
                Visualization.plot_temperature(df)
            
            with tab5:
                st.write("**Air Density Variation**")
                Visualization.plot_air_density(df)
            
            st.markdown("---")
            
            # Display detailed data table
            st.subheader("📋 Detailed Forecast Data")
            ForecastViewPage.display_detailed_table(df)
            
            st.markdown("---")
            
            # Display statistics
            st.subheader("📊 Detailed Statistics")
            ForecastViewPage.display_detailed_statistics(summary)
            
        except Exception as e:
            logger.error(f"Error rendering forecast view: {str(e)}")
            st.error(f"❌ Error displaying forecast: {str(e)}")
    
    @staticmethod
    def display_summary_metrics(summary: Dict[str, float]) -> None:
        """
        Display key summary metrics
        
        Args:
            summary: Dictionary with summary statistics
        """
        try:
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric(
                    "⚡ Total Energy",
                    f"{summary.get('total_energy_mwh', 0):.2f} MWh",
                    help="Total energy generated over forecast period"
                )
            
            with col2:
                st.metric(
                    "📊 Mean Power",
                    f"{summary.get('power_mean_mw', 0):.3f} MW",
                    help="Average power output"
                )
            
            with col3:
                st.metric(
                    "💨 Mean Wind",
                    f"{summary.get('wind_speed_mean_ms', 0):.2f} m/s",
                    help="Average wind speed at hub height"
                )
            
            with col4:
                st.metric(
                    "🧭 Dominant Dir",
                    f"{summary.get('wind_direction_dominant_deg', 0):.0f}°",
                    help="Most common wind direction"
                )
        
        except Exception as e:
            logger.error(f"Error displaying summary metrics: {str(e)}")
    
    @staticmethod
    def display_detailed_table(df: pd.DataFrame) -> None:
        """
        Display detailed forecast data table
        
        Args:
            df: DataFrame with forecast data
        """
        try:
            # Format dataframe for display
            display_df = df[[
                'timestamp',
                'wind_speed_10m',
                'wind_speed_hub',
                'wind_direction_10m',
                'wind_direction_hub',
                'temperature_c',
                'humidity_percent',
                'air_density_kg_m3',
                'predicted_power_mw',
                'capacity_factor',
                'power_lower_bound_mw',
                'power_upper_bound_mw'
            ]].copy()
            
            display_df.columns = [
                'Timestamp',
                'Wind 10m (m/s)',
                'Wind Hub (m/s)',
                'Dir 10m (°)',
                'Dir Hub (°)',
                'Temp (°C)',
                'Humidity (%)',
                'Air Density',
                'Power (MW)',
                'Capacity Factor',
                'Lower Bound (MW)',
                'Upper Bound (MW)'
            ]
            
            # Round values
            for col in display_df.columns[1:]:
                if display_df[col].dtype in ['float64', 'float32']:
                    display_df[col] = display_df[col].round(4)
            
            # Display with pagination
            st.dataframe(display_df, use_container_width=True, height=500)
            
            # Option to download
            csv = display_df.to_csv(index=False)
            st.download_button(
                label="📥 Download Data as CSV",
                data=csv,
                file_name="detailed_forecast.csv",
                mime="text/csv"
            )
        
        except Exception as e:
            logger.error(f"Error displaying table: {str(e)}")
    
    @staticmethod
    def display_detailed_statistics(summary: Dict[str, Any]) -> None:
        """
        Display detailed statistics
        
        Args:
            summary: Summary statistics dictionary
        """
        try:
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.write("**Power Statistics**")
                st.write(f"• Mean: {summary.get('power_mean_mw', 0):.3f} MW")
                st.write(f"• Max: {summary.get('power_max_mw', 0):.3f} MW")
                st.write(f"• Min: {summary.get('power_min_mw', 0):.3f} MW")
                st.write(f"• Std Dev: {summary.get('power_stdev_mw', 0):.3f} MW")
            
            with col2:
                st.write("**Wind Statistics**")
                st.write(f"• Mean Speed: {summary.get('wind_speed_mean_ms', 0):.2f} m/s")
                st.write(f"• Max Speed: {summary.get('wind_speed_max_ms', 0):.2f} m/s")
                st.write(f"• Min Speed: {summary.get('wind_speed_min_ms', 0):.2f} m/s")
                st.write(f"• Mean Dir: {summary.get('wind_direction_mean_deg', 0):.0f}°")
            
            with col3:
                st.write("**Forecast Information**")
                st.write(f"• Total Energy: {summary.get('total_energy_mwh', 0):.2f} MWh")
                st.write(f"• Avg Hourly: {summary.get('average_hourly_power_mw', 0):.3f} MW")
                st.write(f"• Forecast Hours: {summary.get('forecast_hours', 0)}")
                st.write(f"• Forecast Days: {summary.get('forecast_days', 0):.1f}")
        
        except Exception as e:
            logger.error(f"Error displaying statistics: {str(e)}")
    
    @staticmethod
    def plot_wind_direction_timeseries(df: pd.DataFrame) -> None:
        """
        Plot wind direction as time series
        
        Args:
            df: DataFrame with forecast data
        """
        try:
            fig = go.Figure()
            
            # Wind direction at 10m
            fig.add_trace(go.Scatter(
                x=df['timestamp'],
                y=df['wind_direction_10m'],
                name='Direction @ 10m',
                mode='lines',
                line=dict(color='#667eea', width=2),
                hovertemplate='<b>10m</b>: %{y:.0f}°<extra></extra>'
            ))
            
            # Wind direction at hub
            fig.add_trace(go.Scatter(
                x=df['timestamp'],
                y=df['wind_direction_hub'],
                name='Direction @ Hub',
                mode='lines+markers',
                line=dict(color='#f093fb', width=2, dash='dash'),
                marker=dict(size=4),
                hovertemplate='<b>Hub</b>: %{y:.0f}°<extra></extra>'
            ))
            
            fig.update_layout(
                title="Wind Direction Forecast",
                xaxis_title="Time (UTC)",
                yaxis_title="Direction (degrees)",
                hovermode="x unified",
                height=400,
                template="plotly_white",
                yaxis=dict(range=[0, 360])
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        except Exception as e:
            logger.error(f"Error plotting wind direction: {str(e)}")
            st.error("Error creating wind direction chart")
