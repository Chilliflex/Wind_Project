
"""
frontend/pages/dashboard.py
Main dashboard page component
"""

import streamlit as st
import pandas as pd
from typing import Dict, List, Any, Optional
from models.physics_models import PhysicsBasedForecast
from data_layer.turbine_specifications import TurbineSpecifications
from utils.validators import InputValidator
from utils.logger import logger

class DashboardPage:
    """Main dashboard page"""
    
    @staticmethod
    def render(latitude: float, longitude: float, turbine_specs: Dict[str, Any],
              forecast_days: int, confidence_level: float = 0.95) -> Optional[Dict[str, Any]]:
        """
        Render main dashboard
        
        Args:
            latitude: Location latitude
            longitude: Location longitude
            turbine_specs: Turbine specifications
            forecast_days: Forecast horizon
            confidence_level: Confidence level
            
        Returns:
            Dictionary with forecast results or None
        """
        try:
            # Validate inputs
            is_valid, msg = InputValidator.validate_coordinates(latitude, longitude)
            if not is_valid:
                st.error(f"❌ Invalid coordinates: {msg}")
                return None
            
            is_valid, msg = InputValidator.validate_turbine_specs(turbine_specs)
            if not is_valid:
                st.error(f"❌ Invalid turbine specs: {msg}")
                return None
            
            # Create forecast engine
            with st.spinner("🔧 Initializing forecast engine..."):
                forecast_engine = PhysicsBasedForecast(
                    latitude, longitude, turbine_specs
                )
            
            # Generate forecast
            with st.spinner("🌪️ Fetching weather data and calculating power..."):
                forecast_data = forecast_engine.get_forecast(forecast_days, confidence_level)
            
            if forecast_data is None:
                st.error("❌ Failed to generate forecast")
                return None
            
            # Convert to DataFrame
            df = pd.DataFrame(forecast_data)
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            
            # Get summary
            summary = forecast_engine.get_summary_statistics(forecast_data)
            
            # Prepare metadata
            metadata = {
                'latitude': latitude,
                'longitude': longitude,
                'turbine_name': turbine_specs.get('name', 'Custom'),
                'rated_power': turbine_specs.get('rated_power', 0),
                'rotor_diameter': turbine_specs.get('rotor_diameter', 0),
                'hub_height': turbine_specs.get('hub_height', 0),
                'forecast_days': forecast_days,
                'confidence_level': confidence_level
            }
            
            logger.info(f"Dashboard rendered for ({latitude}, {longitude})")
            
            return {
                'forecast_data': forecast_data,
                'dataframe': df,
                'summary': summary,
                'metadata': metadata
            }
            
        except Exception as e:
            logger.error(f"Error rendering dashboard: {str(e)}")
            st.error(f"❌ Error: {str(e)}")
            return None
    
    @staticmethod
    def display_location_info(metadata: Dict[str, Any]) -> None:
        """
        Display location information
        
        Args:
            metadata: Metadata dictionary
        """
        try:
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Latitude", f"{metadata.get('latitude', 0):.4f}°")
            
            with col2:
                st.metric("Longitude", f"{metadata.get('longitude', 0):.4f}°")
            
            with col3:
                st.metric("Turbine", metadata.get('turbine_name', 'Custom'))
            
            with col4:
                st.metric("Forecast Days", metadata.get('forecast_days', 7))
        
        except Exception as e:
            logger.error(f"Error displaying location info: {str(e)}")
    
    @staticmethod
    def display_key_metrics(summary: Dict[str, Any]) -> None:
        """
        Display key forecast metrics
        
        Args:
            summary: Summary statistics dictionary
        """
        try:
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric(
                    "⚡ Total Energy",
                    f"{summary.get('total_energy_mwh', 0):.2f} MWh",
                    delta=f"Avg: {summary.get('average_hourly_power_mw', 0):.2f} MW/hr"
                )
            
            with col2:
                st.metric(
                    "💨 Mean Wind",
                    f"{summary.get('wind_speed_mean_ms', 0):.2f} m/s",
                    delta=f"Max: {summary.get('wind_speed_max_ms', 0):.2f} m/s"
                )
            
            with col3:
                st.metric(
                    "🧭 Wind Direction",
                    f"{summary.get('wind_direction_dominant_deg', 0):.0f}°",
                    delta=f"Mean: {summary.get('wind_direction_mean_deg', 0):.0f}°"
                )
            
            with col4:
                st.metric(
                    "📊 Avg Power",
                    f"{summary.get('power_mean_mw', 0):.3f} MW",
                    delta=f"Max: {summary.get('power_max_mw', 0):.3f} MW"
                )
        
        except Exception as e:
            logger.error(f"Error displaying metrics: {str(e)}")
    
    @staticmethod
    def display_turbine_specs(turbine_specs: Dict[str, Any]) -> None:
        """
        Display turbine specifications
        
        Args:
            turbine_specs: Turbine specifications dictionary
        """
        try:
            st.subheader("🔨 Turbine Specifications")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Rated Power", f"{turbine_specs.get('rated_power', 0)} MW")
            
            with col2:
                st.metric("Rotor Diameter", f"{turbine_specs.get('rotor_diameter', 0)} m")
            
            with col3:
                st.metric("Hub Height", f"{turbine_specs.get('hub_height', 0)} m")
            
            with col4:
                st.metric("Cut-in Speed", f"{turbine_specs.get('cut_in', 0)} m/s")
        
        except Exception as e:
            logger.error(f"Error displaying turbine specs: {str(e)}")
