
"""
frontend/app.py - SIMPLIFIED VERSION (NO VIDEOS/ANIMATIONS)
Main Streamlit application for Wind Energy Prediction System

Features (7 Simple Sections):
✓ Wind energy forecasting (physics-based)
✓ Real-time wind direction from Open-Meteo API
✓ Total energy calculation (MWh)
✓ India energy pricing (CERC tariff)
✓ CSV export (fixed)
✓ 4 interactive visualizations
✓ Simple windmill placement guide with graphs
✓ NO video generation
✓ NO animations
✓ NO page resets
"""

import sys
import os
from pathlib import Path

# Add parent directory to path so imports work
current_dir = Path(__file__).parent
project_root = current_dir.parent
sys.path.insert(0, str(project_root))

import streamlit as st
import pandas as pd
from typing import Dict, Any, Optional
import traceback

# Now import project modules
try:
    from models.physics_models import PhysicsBasedForecast
    from data_layer.turbine_specifications import TurbineSpecifications
    from utils.validators import InputValidator
    from utils.logger import logger
    from frontend.components.visualization import Visualization
    from frontend.components.export_module import ExportModule
    from frontend.components.pricing_panel import PricingPanel
    from frontend.components.windmill_placement_simple import WindmillPlacementSimple
except ImportError as e:
    st.error(f"❌ Import Error: {str(e)}")
    st.info("Make sure you're running from project root: `streamlit run frontend/app.py`")
    st.stop()

# ============================================================================
# PAGE CONFIGURATION
# ============================================================================

st.set_page_config(
    page_title="Wind Energy Prediction System",
    page_icon="🌪️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# SIDEBAR - INPUT CONTROLS
# ============================================================================

st.sidebar.title("⚙️ Configuration")
st.sidebar.markdown("---")

# Location Inputs
st.sidebar.subheader("📍 Location")
latitude = st.sidebar.number_input(
    "Latitude",
    value=51.5074,
    min_value=-90.0,
    max_value=90.0,
    step=0.01,
    help="Geographic latitude (-90 to 90)"
)

longitude = st.sidebar.number_input(
    "Longitude",
    value=-0.1278,
    min_value=-180.0,
    max_value=180.0,
    step=0.01,
    help="Geographic longitude (-180 to 180)"
)

# Validate coordinates
is_valid, msg = InputValidator.validate_coordinates(latitude, longitude)
if not is_valid:
    st.sidebar.error(f"❌ {msg}")

st.sidebar.markdown("---")

# Turbine Configuration
st.sidebar.subheader("🔨 Turbine Configuration")

turbine_choice = st.sidebar.radio(
    "Configuration Type",
    ["Use Preset", "Custom Specification"],
    horizontal=False
)

if turbine_choice == "Use Preset":
    presets = TurbineSpecifications.list_presets()
    selected_preset = st.sidebar.selectbox(
        "Select Turbine Model",
        list(presets.keys()),
        format_func=lambda x: presets[x]
    )
    
    turbine_specs = TurbineSpecifications.get_preset(selected_preset)
    
    # Display specs
    col1, col2, col3 = st.sidebar.columns(3)
    with col1:
        st.metric("Rated Power", f"{turbine_specs['rated_power']} MW", label_visibility="collapsed")
    with col2:
        st.metric("Rotor Ø", f"{turbine_specs['rotor_diameter']} m", label_visibility="collapsed")
    with col3:
        st.metric("Hub Height", f"{turbine_specs['hub_height']} m", label_visibility="collapsed")

else:
    st.sidebar.write("**Define Custom Turbine**")
    
    col1, col2 = st.sidebar.columns(2)
    
    with col1:
        cut_in = st.number_input(
            "Cut-in Speed (m/s)",
            value=3.0,
            min_value=0.0,
            max_value=10.0,
            step=0.1,
            key="cut_in"
        )
        rotor_diameter = st.number_input(
            "Rotor Diameter (m)",
            value=96.0,
            min_value=20.0,
            max_value=300.0,
            step=1.0,
            key="rotor_diameter"
        )
        hub_height = st.number_input(
            "Hub Height (m)",
            value=80.0,
            min_value=20.0,
            max_value=200.0,
            step=1.0,
            key="hub_height"
        )
    
    with col2:
        rated_speed = st.number_input(
            "Rated Speed (m/s)",
            value=12.0,
            min_value=3.0,
            max_value=20.0,
            step=0.1,
            key="rated_speed"
        )
        cutout = st.number_input(
            "Cut-out Speed (m/s)",
            value=25.0,
            min_value=15.0,
            max_value=50.0,
            step=0.5,
            key="cutout"
        )
        rated_power = st.number_input(
            "Rated Power (MW)",
            value=2.5,
            min_value=0.1,
            max_value=15.0,
            step=0.1,
            key="rated_power"
        )
    
    turbine_specs = {
        'cut_in': cut_in,
        'rated_speed': rated_speed,
        'cutout': cutout,
        'rated_power': rated_power,
        'rotor_diameter': rotor_diameter,
        'hub_height': hub_height,
        'name': 'Custom'
    }

# Validate turbine specs
is_valid, msg = InputValidator.validate_turbine_specs(turbine_specs)
if not is_valid:
    st.sidebar.error(f"❌ {msg}")

st.sidebar.markdown("---")

# Forecast Parameters
st.sidebar.subheader("📅 Forecast Parameters")

forecast_days = st.sidebar.slider(
    "Forecast Horizon (days)",
    min_value=1,
    max_value=7,
    value=7,
    step=1,
    help="1-7 days ahead"
)

st.sidebar.markdown("---")

# India Energy Pricing Configuration
pricing_config = PricingPanel.render_pricing_inputs()

st.sidebar.markdown("---")

# Generate Button
generate_button = st.sidebar.button(
    "🚀 Generate Forecast",
    use_container_width=True,
    type="primary"
)

# ============================================================================
# MAIN CONTENT
# ============================================================================

st.title("🌪️ Wind Energy Prediction System")
st.markdown("Real-time wind power forecasting with India energy pricing and windmill placement guide using physics-based models and Open-Meteo API")

if not generate_button:
    # Show welcome message
    col1, col2 = st.columns(2)
    
    with col1:
        st.info("""
        ### 🎯 How to Use
        
        1. **Configure** your location and turbine in the sidebar
        2. **Set forecast** parameters (days)
        3. **Select** India energy tariff (optional)
        4. **Click** "Generate Forecast" button
        5. **View** results and placement guide
        """)
    
    with col2:
        st.success("""
        ### ✨ Features
        
        - 📊 Physics-based wind power calculation
        - 🌍 Real-time data from Open-Meteo API
        - 🧭 Wind direction analysis
        - ⚡ Total energy calculation
        - 💰 India energy revenue calculation
        - 📈 Interactive visualizations
        - 🗺️ Windmill placement guide
        - 💾 CSV export with full metadata
        """)
    
    st.markdown("---")
    st.info("👈 Use the sidebar to configure and generate a forecast")

else:
    # Generate forecast
    with st.spinner("🔄 Generating forecast..."):
        try:
            # Validate all inputs
            is_valid, msg = InputValidator.validate_coordinates(latitude, longitude)
            if not is_valid:
                st.error(f"❌ Invalid coordinates: {msg}")
                st.stop()
            
            is_valid, msg = InputValidator.validate_turbine_specs(turbine_specs)
            if not is_valid:
                st.error(f"❌ Invalid turbine specs: {msg}")
                st.stop()
            
            # Create forecast engine
            with st.spinner("🔧 Initializing forecast engine..."):
                forecast_engine = PhysicsBasedForecast(
                    latitude, longitude, turbine_specs
                )
            
            # Generate forecast
            with st.spinner("🌪️ Fetching weather data..."):
                forecast_data = forecast_engine.get_forecast(forecast_days)
            
            if forecast_data is None:
                st.error("❌ Failed to generate forecast. Please check your location and internet connection.")
                st.stop()
            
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
                'forecast_days': forecast_days
            }
            
            logger.info(f"Forecast generated successfully")
            
            # ====================================================================
            # SECTION 1: LOCATION & CONFIGURATION
            # ====================================================================
            
            st.subheader("📍 Location & Configuration")
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Latitude", f"{latitude:.4f}°")
            with col2:
                st.metric("Longitude", f"{longitude:.4f}°")
            with col3:
                st.metric("Turbine", turbine_specs.get('name', 'Custom'))
            with col4:
                st.metric("Forecast Days", forecast_days)
            
            st.markdown("---")
            
            # ====================================================================
            # SECTION 2: FORECAST SUMMARY
            # ====================================================================
            
            st.subheader("📊 Forecast Summary")
            Visualization.display_summary_metrics(summary)
            
            st.markdown("---")
            
            # ====================================================================
            # SECTION 3: INDIA ENERGY PRICING
            # ====================================================================
            
            if pricing_config.get('enabled', False):
                st.subheader("💰 Energy Revenue - India")
                
                # Get total energy
                total_energy_mwh = summary.get('total_energy_mwh', 0)
                daily_energy_mwh = total_energy_mwh / forecast_days if forecast_days > 0 else 0
                
                # Display pricing summary
                pricing_summary = PricingPanel.display_pricing_summary(
                    total_energy_mwh, metadata, pricing_config
                )
                
                st.markdown("---")
                
                # Display annual projections
                if pricing_config.get('enabled', False) and pricing_summary:
                    annual_projections = PricingPanel.display_annual_projections(
                        daily_energy_mwh,
                        turbine_specs.get('rated_power', 0),
                        pricing_config
                    )
                    
                    st.markdown("---")
            
            # ====================================================================
            # SECTION 4: VISUALIZATIONS
            # ====================================================================
            
            st.subheader("📈 Visualizations")
            
            tab1, tab2, tab3, tab4 = st.tabs(
                ["Power Forecast", "Wind Speed", "Air Density", "Temperature"]
            )
            
            with tab1:
                st.write("**Power Generation Forecast**")
                Visualization.plot_power_forecast(df)
            
            with tab2:
                st.write("**Wind Speed Comparison (10m vs Hub Height)**")
                Visualization.plot_wind_speed(df)
            
            with tab3:
                st.write("**Air Density Variation**")
                Visualization.plot_air_density(df)
            
            with tab4:
                st.write("**Temperature Forecast**")
                Visualization.plot_temperature(df)
            
            st.markdown("---")
            
            # ====================================================================
            # SECTION 5: DETAILED DATA TABLE
            # ====================================================================
            
            st.subheader("📋 Detailed Forecast Data")
            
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
                'capacity_factor'
            ]].copy()
            
            display_df.columns = [
                'Timestamp',
                'Wind 10m (m/s)',
                'Wind Hub (m/s)',
                'Direction 10m (°)',
                'Direction Hub (°)',
                'Temp (°C)',
                'Humidity (%)',
                'Air Density',
                'Power (MW)',
                'Capacity Factor'
            ]
            
            # Round values
            for col in display_df.columns[1:]:
                if display_df[col].dtype in ['float64', 'float32']:
                    display_df[col] = display_df[col].round(3)
            
            st.dataframe(display_df, use_container_width=True, height=400)
            
            st.markdown("---")
            
            # ====================================================================
            # SECTION 6: EXPORT RESULTS
            # ====================================================================
            
            st.subheader("💾 Export Results")
            ExportModule.render_export_buttons(df, summary, metadata)
            
            
            # ====================================================================
            # SECTION 7: WINDMILL PLACEMENT GUIDE
            # ====================================================================
            
        #     st.subheader("🗺️ Windmill Placement Guide")
            
        #     st.write("""
        #     Based on your location and wind forecast, here's where to place your windmill:
        #     - Wind direction graph showing patterns over forecast period
        #     - Simple placement recommendations
        #     - Geographic coordinates for optimal placement
        #     """)
            
        #     # Display placement guide with graphs
        #     WindmillPlacementSimple.display_placement_guide(metadata, summary, forecast_data)
            
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")
            logger.error(f"Application error: {str(e)}")
            logger.error(traceback.format_exc())

# ============================================================================
# FOOTER
# ============================================================================

st.markdown("---")
st.markdown("""
<div style='text-align: center'>
    <small>
    Wind Energy Prediction System | Physics-Based Forecasting | Open-Meteo API | India Energy Pricing | Windmill Placement Guide
    
    Built with Streamlit • Powered by physics-based models • CERC Tariff Integration
    </small>
</div>
""", unsafe_allow_html=True)
