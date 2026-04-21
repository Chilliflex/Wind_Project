"""
frontend/components/export_module.py
Data export and file handling - FIXED for no confidence intervals
"""

import streamlit as st
import pandas as pd
from typing import List, Dict, Any
from datetime import datetime
from utils.file_handlers import CSVExporter
from utils.logger import logger

class ExportModule:
    """Handles data export functionality"""
    
    @staticmethod
    def export_csv_forecast(df: pd.DataFrame, metadata: Dict[str, Any]) -> bytes:
        """
        Export forecast to CSV format
        Fixed: Only exports columns that exist in dataframe
        
        Args:
            df: DataFrame with forecast data
            metadata: Metadata dictionary
            
        Returns:
            CSV content as bytes
        """
        try:
            # Only select columns that actually exist
            available_cols = [col for col in [
                'timestamp',
                'wind_speed_10m',
                'wind_speed_hub',
                'wind_direction_10m',
                'wind_direction_hub',
                'wind_direction',
                'temperature_c',
                'humidity_percent',
                'pressure_pa',
                'air_density_kg_m3',
                'wind_shear_exponent',
                'turbulence_intensity',
                'predicted_power_mw',
                'capacity_factor'
            ] if col in df.columns]
            
            export_df = df[available_cols].copy()
            
            # Round numeric columns
            numeric_cols = export_df.select_dtypes(include=['float64']).columns
            for col in numeric_cols:
                export_df[col] = export_df[col].round(4)
            
            # Convert to CSV
            csv_string = export_df.to_csv(index=False)
            
            logger.info(f"Exported forecast with {len(export_df)} rows")
            return csv_string.encode()
            
        except Exception as e:
            logger.error(f"Error exporting CSV: {str(e)}")
            return b""
    
    @staticmethod
    def export_with_metadata(df: pd.DataFrame, metadata: Dict[str, Any], 
                            summary: Dict[str, Any]) -> bytes:
        """
        Export forecast with metadata header
        Fixed: Only exports columns that exist
        
        Args:
            df: DataFrame with forecast data
            metadata: Metadata dictionary
            summary: Summary statistics
            
        Returns:
            CSV content with metadata as bytes
        """
        try:
            lines = []
            
            # Add metadata header
            lines.append("# WIND ENERGY FORECAST REPORT")
            lines.append(f"# Generated: {datetime.now().isoformat()}")
            lines.append(f"# Location: {metadata.get('latitude', 0)}, {metadata.get('longitude', 0)}")
            lines.append(f"# Turbine: {metadata.get('turbine_name', 'Custom')}")
            lines.append(f"# Rated Power: {metadata.get('rated_power', 0)} MW")
            lines.append(f"# Rotor Diameter: {metadata.get('rotor_diameter', 0)} m")
            lines.append(f"# Hub Height: {metadata.get('hub_height', 0)} m")
            lines.append(f"# Forecast Days: {metadata.get('forecast_days', 7)}")
            lines.append(f"# Wind Direction (Dominant): {summary.get('wind_direction_dominant_deg', 0):.0f}°")
            lines.append("")
            
            # Add energy summary
            lines.append("# ENERGY SUMMARY")
            lines.append(f"# Total Energy Generated (MWh): {summary.get('total_energy_mwh', 0):.2f}")
            lines.append(f"# Average Hourly Power (MW): {summary.get('average_hourly_power_mw', 0):.3f}")
            lines.append(f"# Mean Power (MW): {summary.get('power_mean_mw', 0):.3f}")
            lines.append(f"# Max Power (MW): {summary.get('power_max_mw', 0):.3f}")
            lines.append(f"# Min Power (MW): {summary.get('power_min_mw', 0):.3f}")
            lines.append(f"# Mean Wind Speed (m/s): {summary.get('wind_speed_mean_ms', 0):.2f}")
            lines.append(f"# Dominant Wind Direction: {summary.get('wind_direction_dominant_deg', 0):.0f}°")
            lines.append(f"# Forecast Period: {summary.get('forecast_hours', 0)} hours ({summary.get('forecast_days', 0):.1f} days)")
            lines.append("")
            
            # Only select columns that actually exist
            available_cols = [col for col in [
                'timestamp',
                'wind_speed_10m',
                'wind_speed_hub',
                'wind_direction_10m',
                'wind_direction_hub',
                'wind_direction',
                'temperature_c',
                'humidity_percent',
                'air_density_kg_m3',
                'predicted_power_mw',
                'capacity_factor'
            ] if col in df.columns]
            
            export_df = df[available_cols].copy()
            csv_string = export_df.to_csv(index=False)
            lines.append(csv_string)
            
            content = "\n".join(lines)
            
            logger.info("Exported forecast with metadata")
            return content.encode()
            
        except Exception as e:
            logger.error(f"Error exporting with metadata: {str(e)}")
            return b""
    
    @staticmethod
    def export_summary_report(summary: Dict[str, Any], metadata: Dict[str, Any]) -> bytes:
        """
        Export comprehensive summary report
        
        Args:
            summary: Summary statistics
            metadata: Metadata dictionary
            
        Returns:
            Report content as bytes
        """
        try:
            lines = []
            
            lines.append("=" * 70)
            lines.append("WIND ENERGY FORECAST SUMMARY REPORT")
            lines.append("=" * 70)
            lines.append("")
            
            # Location
            lines.append("LOCATION:")
            lines.append(f"  Latitude:  {metadata.get('latitude', 0):.4f}°")
            lines.append(f"  Longitude: {metadata.get('longitude', 0):.4f}°")
            lines.append("")
            
            # Turbine
            lines.append("TURBINE SPECIFICATIONS:")
            lines.append(f"  Model:          {metadata.get('turbine_name', 'Custom')}")
            lines.append(f"  Rated Power:    {metadata.get('rated_power', 0)} MW")
            lines.append(f"  Rotor Diameter: {metadata.get('rotor_diameter', 0)} m")
            lines.append(f"  Hub Height:     {metadata.get('hub_height', 0)} m")
            lines.append("")
            
            # Forecast
            lines.append("FORECAST CONFIGURATION:")
            lines.append(f"  Period:           {summary.get('forecast_days', 7):.1f} days")
            lines.append(f"  Data Points:      {summary.get('forecast_hours', 168)} hours")
            lines.append(f"  Generated:        {datetime.now().isoformat()}")
            lines.append("")
            
            # ENERGY STATISTICS
            lines.append("ENERGY STATISTICS:")
            lines.append(f"  Total Energy Generated:     {summary.get('total_energy_mwh', 0):.2f} MWh")
            lines.append(f"  Average Hourly Power:       {summary.get('average_hourly_power_mw', 0):.3f} MW")
            lines.append("")
            
            # Power
            lines.append("POWER OUTPUT STATISTICS:")
            lines.append(f"  Mean Power:       {summary.get('power_mean_mw', 0):.3f} MW")
            lines.append(f"  Max Power:        {summary.get('power_max_mw', 0):.3f} MW")
            lines.append(f"  Min Power:        {summary.get('power_min_mw', 0):.3f} MW")
            lines.append(f"  Std Dev:          {summary.get('power_stdev_mw', 0):.3f} MW")
            lines.append("")
            
            # Wind
            lines.append("WIND STATISTICS:")
            lines.append(f"  Mean Wind Speed:      {summary.get('wind_speed_mean_ms', 0):.2f} m/s")
            lines.append(f"  Max Wind Speed:       {summary.get('wind_speed_max_ms', 0):.2f} m/s")
            lines.append(f"  Min Wind Speed:       {summary.get('wind_speed_min_ms', 0):.2f} m/s")
            lines.append(f"  Mean Wind Direction:  {summary.get('wind_direction_mean_deg', 0):.0f}°")
            lines.append(f"  Dominant Direction:   {summary.get('wind_direction_dominant_deg', 0):.0f}°")
            lines.append("")
            
            lines.append("=" * 70)
            
            content = "\n".join(lines)
            
            logger.info("Exported summary report")
            return content.encode()
            
        except Exception as e:
            logger.error(f"Error exporting summary: {str(e)}")
            return b""
    
    @staticmethod
    def render_export_buttons(df: pd.DataFrame, summary: Dict[str, Any], 
                             metadata: Dict[str, Any]) -> None:
        """
        Render download buttons
        
        Args:
            df: DataFrame with forecast data
            summary: Summary statistics
            metadata: Metadata dictionary
        """
        try:
            st.subheader("💾 Export Results")
            
            # Display total energy prominently
            col1, col2 = st.columns(2)
            
            with col1:
                st.info(f"""
                ### ⚡ Energy Generated
                **Total: {summary.get('total_energy_mwh', 0):.2f} MWh**
                
                - Average Power: {summary.get('average_hourly_power_mw', 0):.3f} MW
                - Period: {summary.get('forecast_hours', 168)} hours
                """)
            
            with col2:
                st.info(f"""
                ### 🌪️ Wind Statistics
                - Mean Wind Speed: {summary.get('wind_speed_mean_ms', 0):.2f} m/s
                - Dominant Direction: {summary.get('wind_direction_dominant_deg', 0):.0f}°
                - Forecast Days: {summary.get('forecast_days', 7):.1f}
                """)
            
            st.markdown("---")
            
            col1, col2, col3 = st.columns(3)
            
            # CSV export
            csv_data = ExportModule.export_csv_forecast(df, metadata)
            with col1:
                st.download_button(
                    label="📥 Download CSV",
                    data=csv_data,
                    file_name=f"wind_forecast_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv",
                    use_container_width=True
                )
            
            # CSV with metadata
            csv_metadata = ExportModule.export_with_metadata(df, metadata, summary)
            with col2:
                st.download_button(
                    label="📋 CSV with Metadata",
                    data=csv_metadata,
                    file_name=f"wind_forecast_detailed_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv",
                    use_container_width=True
                )
            
            # Summary report
            summary_report = ExportModule.export_summary_report(summary, metadata)
            with col3:
                st.download_button(
                    label="📄 Summary Report",
                    data=summary_report,
                    file_name=f"wind_forecast_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                    mime="text/plain",
                    use_container_width=True
                )
            
        except Exception as e:
            logger.error(f"Error rendering export buttons: {str(e)}")
            st.error("Error displaying export options")
