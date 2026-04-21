
"""
frontend/components/pricing_panel.py
India energy pricing display and calculations
Fixed: Added missing typing imports
"""

import streamlit as st
import pandas as pd
from typing import Dict, List, Any, Optional
from utils.india_energy_pricing import IndiaEnergyPricing
from utils.logger import logger

class PricingPanel:
    """Handle energy pricing calculations and display"""
    
    @staticmethod
    def render_pricing_inputs() -> Dict[str, Any]:
        """
        Render pricing input panel in sidebar
        
        Returns:
            Dictionary with pricing parameters
        """
        try:
            st.sidebar.markdown("---")
            st.sidebar.subheader("💰 India Energy Pricing")
            
            # Tariff type selection
            tariff_options = list(IndiaEnergyPricing.list_tariff_options().keys())
            selected_tariff = st.sidebar.selectbox(
                "Tariff Type",
                tariff_options,
                help="Select electricity tariff rate"
            )
            
            # Region selection
            regions = IndiaEnergyPricing.list_regions()
            selected_region = st.sidebar.selectbox(
                "Region (State)",
                regions,
                help="Select state for rate adjustment"
            )
            
            # Enable pricing checkbox
            enable_pricing = st.sidebar.checkbox(
                "Calculate Revenue",
                value=True,
                help="Enable revenue calculation"
            )
            
            pricing_config = {
                'tariff_type': selected_tariff,
                'region': selected_region,
                'enabled': enable_pricing
            }
            
            return pricing_config
            
        except Exception as e:
            logger.error(f"Error rendering pricing inputs: {str(e)}")
            return {'enabled': False}
    
    @staticmethod
    def display_pricing_summary(energy_mwh: float, metadata: Dict[str, Any],
                               pricing_config: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Display pricing summary for forecast
        
        Args:
            energy_mwh: Total energy generated (MWh)
            metadata: Forecast metadata
            pricing_config: Pricing configuration
            
        Returns:
            Pricing summary dictionary
        """
        try:
            if not pricing_config.get('enabled', False):
                return None
            
            st.subheader("💰 Energy Revenue (India)")
            
            # Get pricing summary
            pricing = IndiaEnergyPricing.get_pricing_summary(
                energy_mwh,
                pricing_config.get('tariff_type', 'wind_standard'),
                pricing_config.get('region', 'maharashtra')
            )
            
            # Display pricing info
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric(
                    "Energy Generated",
                    f"{pricing.get('energy_generated_mwh', 0):.2f} MWh"
                )
            
            with col2:
                st.metric(
                    "Tariff Rate",
                    f"₹{pricing.get('regional_adjusted_tariff', 0):.2f}/kWh"
                )
            
            with col3:
                st.metric(
                    "Base Revenue",
                    f"₹{pricing.get('base_revenue_inr', 0):,.0f}"
                )
            
            with col4:
                st.metric(
                    "💵 Total Revenue",
                    f"₹{pricing.get('total_revenue_inr', 0):,.0f}",
                    delta=f"GST: ₹{pricing.get('gst_inr', 0):,.0f}"
                )
            
            st.markdown("---")
            
            # Display pricing breakdown
            st.write("**Pricing Details:**")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"""
                **Tariff Configuration:**
                - Type: {pricing_config.get('tariff_type', 'wind_standard')}
                - Region: {pricing_config.get('region', 'maharashtra')}
                - Base Rate: ₹{pricing.get('base_tariff_per_kwh', 0):.2f}/kWh
                - Adjusted Rate: ₹{pricing.get('regional_adjusted_tariff', 0):.2f}/kWh
                """)
            
            with col2:
                st.write(f"""
                **Revenue Breakdown:**
                - Base Revenue: ₹{pricing.get('base_revenue_inr', 0):,.0f}
                - GST (5%): ₹{pricing.get('gst_inr', 0):,.0f}
                - Total Revenue: ₹{pricing.get('total_revenue_inr', 0):,.0f}
                - Per MWh: ₹{pricing.get('revenue_per_mwh', 0):,.0f}
                """)
            
            return pricing
            
        except Exception as e:
            logger.error(f"Error displaying pricing: {str(e)}")
            st.warning("Error calculating revenue")
            return None
    
    @staticmethod
    def display_annual_projections(daily_energy_mwh: float, 
                                  turbine_rated_mw: float,
                                  pricing_config: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Display annual revenue projections
        
        Args:
            daily_energy_mwh: Average daily energy
            turbine_rated_mw: Turbine rated power
            pricing_config: Pricing configuration
            
        Returns:
            Annual projection dictionary
        """
        try:
            if not pricing_config.get('enabled', False):
                return None
            
            st.subheader("📈 Annual Revenue Projections")
            
            # Get tariff
            base_rate = IndiaEnergyPricing.get_default_tariff(
                pricing_config.get('tariff_type', 'wind_standard')
            )
            tariff_rate = IndiaEnergyPricing.get_regional_rate(
                base_rate,
                pricing_config.get('region', 'maharashtra')
            )
            
            # Calculate annual projection
            annual = IndiaEnergyPricing.calculate_annual_revenue(
                daily_energy_mwh,
                tariff_rate,
                turbine_rated_mw
            )
            
            # Display metrics
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric(
                    "Annual Energy",
                    f"{annual.get('annual_energy_mwh', 0):,.0f} MWh"
                )
            
            with col2:
                st.metric(
                    "Capacity Factor",
                    f"{annual.get('capacity_factor_percent', 0):.1f}%"
                )
            
            with col3:
                st.metric(
                    "Monthly Revenue",
                    f"₹{annual.get('monthly_revenue_inr', 0):,.0f}"
                )
            
            with col4:
                st.metric(
                    "💰 Annual Revenue",
                    f"₹{annual.get('annual_revenue_inr', 0):,.0f}",
                    delta=f"Daily: ₹{annual.get('daily_revenue_inr', 0):,.0f}"
                )
            
            return annual
            
        except Exception as e:
            logger.error(f"Error calculating annual projections: {str(e)}")
            return None
    
    @staticmethod
    def export_pricing_report(forecast_data: List[Dict[str, Any]], 
                             summary: Dict[str, Any],
                             pricing: Dict[str, Any],
                             annual: Dict[str, Any]) -> bytes:
        """
        Export comprehensive pricing report
        
        Args:
            forecast_data: Forecast data
            summary: Summary statistics
            pricing: Pricing for forecast period
            annual: Annual projections
            
        Returns:
            Report as bytes
        """
        try:
            lines = []
            
            lines.append("=" * 70)
            lines.append("WIND ENERGY REVENUE ANALYSIS - INDIA")
            lines.append("=" * 70)
            lines.append("")
            
            # Forecast period revenue
            lines.append("FORECAST PERIOD REVENUE")
            lines.append(f"  Energy Generated: {pricing.get('energy_generated_mwh', 0):.2f} MWh")
            lines.append(f"  Tariff Rate: ₹{pricing.get('regional_adjusted_tariff', 0):.2f}/kWh")
            lines.append(f"  Base Revenue: ₹{pricing.get('base_revenue_inr', 0):,.0f}")
            lines.append(f"  GST (5%): ₹{pricing.get('gst_inr', 0):,.0f}")
            lines.append(f"  Total Revenue: ₹{pricing.get('total_revenue_inr', 0):,.0f}")
            lines.append("")
            
            # Annual projections
            lines.append("ANNUAL PROJECTIONS")
            lines.append(f"  Annual Energy: {annual.get('annual_energy_mwh', 0):,.0f} MWh")
            lines.append(f"  Capacity Factor: {annual.get('capacity_factor_percent', 0):.1f}%")
            lines.append(f"  Daily Revenue: ₹{annual.get('daily_revenue_inr', 0):,.0f}")
            lines.append(f"  Monthly Revenue: ₹{annual.get('monthly_revenue_inr', 0):,.0f}")
            lines.append(f"  Annual Revenue: ₹{annual.get('annual_revenue_inr', 0):,.0f}")
            lines.append("")
            
            lines.append("=" * 70)
            
            content = "\n".join(lines)
            return content.encode()
            
        except Exception as e:
            logger.error(f"Error exporting pricing report: {str(e)}")
            return b""
