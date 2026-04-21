
"""
frontend/components/visualization.py
Chart and visualization creation - Simplified without confidence intervals
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from typing import List, Dict, Any
from utils.logger import logger

class Visualization:
    """Creates visualization charts and plots"""
    
    @staticmethod
    def plot_power_forecast(df: pd.DataFrame) -> None:
        """
        Plot power forecast
        
        Args:
            df: Dataframe with forecast data
        """
        try:
            fig = go.Figure()
            
            # Power forecast line
            fig.add_trace(go.Scatter(
                x=df['timestamp'],
                y=df['predicted_power_mw'],
                name='Predicted Power',
                mode='lines',
                line=dict(color='#667eea', width=3),
                fill='tozeroy',
                fillcolor='rgba(102, 126, 234, 0.2)',
                hovertemplate='<b>Power</b>: %{y:.3f} MW<extra></extra>'
            ))
            
            fig.update_layout(
                title="Power Generation Forecast",
                xaxis_title="Time (UTC)",
                yaxis_title="Power Output (MW)",
                hovermode="x unified",
                height=400,
                template="plotly_white",
                font=dict(size=11)
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
        except Exception as e:
            logger.error(f"Error plotting power forecast: {str(e)}")
            st.error("Error creating power forecast chart")
    
    @staticmethod
    def plot_wind_speed(df: pd.DataFrame) -> None:
        """
        Plot wind speed at different heights
        
        Args:
            df: Dataframe with forecast data
        """
        try:
            fig = go.Figure()
            
            # Wind speed at 10m
            fig.add_trace(go.Scatter(
                x=df['timestamp'],
                y=df['wind_speed_10m'],
                name='Wind Speed @ 10m',
                mode='lines',
                line=dict(color='#764ba2', width=2),
                hovertemplate='<b>10m</b>: %{y:.2f} m/s<extra></extra>'
            ))
            
            # Wind speed at hub
            fig.add_trace(go.Scatter(
                x=df['timestamp'],
                y=df['wind_speed_hub'],
                name='Wind Speed @ Hub',
                mode='lines+markers',
                line=dict(color='#f093fb', width=2, dash='dash'),
                marker=dict(size=4),
                hovertemplate='<b>Hub</b>: %{y:.2f} m/s<extra></extra>'
            ))
            
            fig.update_layout(
                title="Wind Speed Forecast",
                xaxis_title="Time (UTC)",
                yaxis_title="Wind Speed (m/s)",
                hovermode="x unified",
                height=350,
                template="plotly_white"
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
        except Exception as e:
            logger.error(f"Error plotting wind speed: {str(e)}")
            st.error("Error creating wind speed chart")
    
    @staticmethod
    def plot_air_density(df: pd.DataFrame) -> None:
        """
        Plot air density variation
        
        Args:
            df: Dataframe with forecast data
        """
        try:
            fig = px.line(
                df,
                x='timestamp',
                y='air_density_kg_m3',
                title="Air Density Forecast",
                labels={
                    'air_density_kg_m3': 'Air Density (kg/m³)',
                    'timestamp': 'Time (UTC)'
                }
            )
            
            fig.update_traces(line_color='#4a90e2', line_width=2)
            fig.update_layout(height=350, template="plotly_white")
            
            st.plotly_chart(fig, use_container_width=True)
            
        except Exception as e:
            logger.error(f"Error plotting air density: {str(e)}")
            st.error("Error creating air density chart")
    
    @staticmethod
    def plot_temperature(df: pd.DataFrame) -> None:
        """
        Plot temperature forecast
        
        Args:
            df: Dataframe with forecast data
        """
        try:
            fig = px.area(
                df,
                x='timestamp',
                y='temperature_c',
                title="Temperature Forecast",
                labels={
                    'temperature_c': 'Temperature (°C)',
                    'timestamp': 'Time (UTC)'
                }
            )
            
            fig.update_traces(fillcolor='rgba(255, 127, 14, 0.3)', line_color='#ff7f0e', line_width=2)
            fig.update_layout(height=350, template="plotly_white")
            
            st.plotly_chart(fig, use_container_width=True)
            
        except Exception as e:
            logger.error(f"Error plotting temperature: {str(e)}")
            st.error("Error creating temperature chart")
    
    @staticmethod
    def plot_capacity_factor(df: pd.DataFrame) -> None:
        """
        Plot capacity factor over time
        
        Args:
            df: Dataframe with forecast data
        """
        try:
            fig = px.bar(
                df,
                x='timestamp',
                y='capacity_factor',
                title="Capacity Factor Forecast",
                labels={
                    'capacity_factor': 'Capacity Factor',
                    'timestamp': 'Time (UTC)'
                }
            )
            
            fig.update_traces(marker_color='#50c878')
            fig.update_layout(height=350, template="plotly_white")
            
            st.plotly_chart(fig, use_container_width=True)
            
        except Exception as e:
            logger.error(f"Error plotting capacity factor: {str(e)}")
            st.error("Error creating capacity factor chart")
    
    @staticmethod
    def display_summary_metrics(summary: Dict[str, float]) -> None:
        """
        Display key metrics in columns
        
        Args:
            summary: Dictionary with summary statistics
        """
        try:
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric(
                    "⚡ Total Energy",
                    f"{summary.get('total_energy_mwh', 0):.2f} MWh"
                )
            
            with col2:
                st.metric(
                    "💨 Mean Wind",
                    f"{summary.get('wind_speed_mean_ms', 0):.2f} m/s"
                )
            
            with col3:
                st.metric(
                    "📊 Mean Power",
                    f"{summary.get('power_mean_mw', 0):.3f} MW"
                )
            
            with col4:
                st.metric(
                    "🧭 Dominant Dir",
                    f"{summary.get('wind_direction_dominant_deg', 0):.0f}°"
                )
            
        except Exception as e:
            logger.error(f"Error displaying metrics: {str(e)}")
            st.error("Error displaying summary metrics")
