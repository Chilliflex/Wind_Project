
"""
frontend/components/input_panel.py
User input form and parameter configuration
"""

import streamlit as st
from typing import Dict, Tuple, Any
from data_layer.turbine_specifications import TurbineSpecifications
from utils.validators import InputValidator
from utils.logger import logger

class InputPanel:
    """Handles user input form"""
    
    @staticmethod
    def render_location_inputs() -> Tuple[float, float]:
        """
        Render location input controls
        
        Returns:
            Tuple of (latitude, longitude)
        """
        st.subheader("📍 Location")
        col1, col2 = st.columns(2)
        
        with col1:
            latitude = st.number_input(
                "Latitude",
                value=51.5074,
                min_value=-90.0,
                max_value=90.0,
                step=0.01,
                help="Geographic latitude (-90 to 90)"
            )
        
        with col2:
            longitude = st.number_input(
                "Longitude",
                value=-0.1278,
                min_value=-180.0,
                max_value=180.0,
                step=0.01,
                help="Geographic longitude (-180 to 180)"
            )
        
        # Validate
        is_valid, msg = InputValidator.validate_coordinates(latitude, longitude)
        if not is_valid:
            st.error(f"❌ {msg}")
        
        return latitude, longitude
    
    @staticmethod
    def render_turbine_inputs() -> Dict[str, Any]:
        """
        Render turbine configuration inputs
        
        Returns:
            Dictionary with turbine specifications
        """
        st.subheader("🔨 Turbine Configuration")
        
        # Preset or custom
        turbine_choice = st.radio(
            "Configuration Type",
            ["Use Preset", "Custom Specification"],
            horizontal=True
        )
        
        if turbine_choice == "Use Preset":
            presets = TurbineSpecifications.list_presets()
            selected_preset = st.selectbox(
                "Select Turbine Model",
                list(presets.keys()),
                format_func=lambda x: presets[x]
            )
            
            turbine_specs = TurbineSpecifications.get_preset(selected_preset)
            
            # Display specs
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Rated Power", f"{turbine_specs['rated_power']} MW")
            with col2:
                st.metric("Rotor Diameter", f"{turbine_specs['rotor_diameter']} m")
            with col3:
                st.metric("Hub Height", f"{turbine_specs['hub_height']} m")
        
        else:
            st.write("**Define Custom Turbine Specifications**")
            
            col1, col2 = st.columns(2)
            
            with col1:
                cut_in = st.number_input(
                    "Cut-in Speed (m/s)",
                    value=3.0,
                    min_value=0.0,
                    max_value=10.0,
                    step=0.1
                )
                rotor_diameter = st.number_input(
                    "Rotor Diameter (m)",
                    value=96.0,
                    min_value=20.0,
                    max_value=300.0,
                    step=1.0
                )
                hub_height = st.number_input(
                    "Hub Height (m)",
                    value=80.0,
                    min_value=20.0,
                    max_value=200.0,
                    step=1.0
                )
            
            with col2:
                rated_speed = st.number_input(
                    "Rated Speed (m/s)",
                    value=12.0,
                    min_value=3.0,
                    max_value=20.0,
                    step=0.1
                )
                cutout = st.number_input(
                    "Cut-out Speed (m/s)",
                    value=25.0,
                    min_value=15.0,
                    max_value=50.0,
                    step=0.5
                )
                rated_power = st.number_input(
                    "Rated Power (MW)",
                    value=2.5,
                    min_value=0.1,
                    max_value=15.0,
                    step=0.1
                )
            
            turbine_specs = {
                'cut_in': cut_in,
                'rated_speed': rated_speed,
                'cutout': cutout,
                'rated_power': rated_power,
                'rotor_diameter': rotor_diameter,
                'hub_height': hub_height
            }
        
        # Validate
        is_valid, msg = InputValidator.validate_turbine_specs(turbine_specs)
        if not is_valid:
            st.error(f"❌ {msg}")
        
        return turbine_specs
    
    @staticmethod
    def render_forecast_inputs() -> Dict[str, Any]:
        """
        Render forecast parameter inputs
        
        Returns:
            Dictionary with forecast parameters
        """
        st.subheader("📅 Forecast Parameters")
        
        col1, col2 = st.columns(2)
        
        with col1:
            forecast_days = st.slider(
                "Forecast Horizon (days)",
                min_value=1,
                max_value=7,
                value=7,
                step=1,
                help="1-7 days ahead"
            )
        
        with col2:
            wind_direction = st.slider(
                "Primary Wind Direction (°)",
                min_value=0,
                max_value=360,
                value=0,
                step=15,
                help="0=N, 90=E, 180=S, 270=W"
            )
        
        confidence_level = st.slider(
            "Confidence Level",
            min_value=0.80,
            max_value=0.99,
            value=0.95,
            step=0.01,
            format="%.2f",
            help="95% confidence = ±1.96σ"
        )
        
        # Validate
        is_valid, msg = InputValidator.validate_forecast_days(forecast_days)
        if not is_valid:
            st.warning(f"⚠️ {msg}")
        
        is_valid, msg = InputValidator.validate_wind_direction(wind_direction)
        if not is_valid:
            st.warning(f"⚠️ {msg}")
        
        return {
            'forecast_days': forecast_days,
            'wind_direction': wind_direction,
            'confidence_level': confidence_level
        }
    
    @staticmethod
    def render_advanced_options() -> Dict[str, Any]:
        """
        Render advanced configuration options
        
        Returns:
            Dictionary with advanced options
        """
        with st.expander("⚙️ Advanced Options"):
            col1, col2 = st.columns(2)
            
            with col1:
                surface_type = st.selectbox(
                    "Surface Type",
                    ["grass", "shrub", "forest", "urban", "water", "complex"],
                    help="Affects wind shear calculation"
                )
                
                missing_value_method = st.selectbox(
                    "Missing Value Handling",
                    ["interpolation", "forward_fill", "mean"],
                    help="How to fill missing data"
                )
            
            with col2:
                outlier_method = st.selectbox(
                    "Outlier Detection",
                    ["zscore", "iqr", "none"],
                    help="Method for detecting anomalies"
                )
                
                enable_logging = st.checkbox(
                    "Enable Detailed Logging",
                    value=False
                )
            
            return {
                'surface_type': surface_type,
                'missing_value_method': missing_value_method,
                'outlier_method': outlier_method,
                'enable_logging': enable_logging
            }
        
        # Return defaults if not expanded
        return {
            'surface_type': 'grass',
            'missing_value_method': 'interpolation',
            'outlier_method': 'zscore',
            'enable_logging': False
        }
