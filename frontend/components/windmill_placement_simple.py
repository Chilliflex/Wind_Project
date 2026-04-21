
"""
frontend/components/windmill_placement_simple.py
Simple windmill placement guide with wind direction graph
No video generation, no animations, just simple recommendations
"""

import streamlit as st
import matplotlib.pyplot as plt
import numpy as np
from typing import Dict, Any, List
from utils.logger import logger

class WindmillPlacementSimple:
    """Simple windmill placement guide with graphs"""
    
    @staticmethod
    def display_placement_guide(metadata: Dict[str, Any], 
                               summary: Dict[str, Any],
                               forecast_data: List[Dict[str, Any]]) -> None:
        """
        Display simple placement guide with wind direction graph
        
        Args:
            metadata: Location and turbine metadata
            summary: Forecast summary statistics
            forecast_data: Hourly forecast data
        """
        try:
            # Extract wind data
            wind_speeds = [d.get('wind_speed_hub', 0) for d in forecast_data]
            wind_directions = [d.get('wind_direction', 0) for d in forecast_data]
            
            avg_wind_speed = np.mean(wind_speeds) if wind_speeds else 0
            dominant_direction = WindmillPlacementSimple._get_dominant_direction(wind_directions)
            max_wind_speed = np.max(wind_speeds) if wind_speeds else 0
            
            # Display key metrics
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric(
                    "Average Wind Speed",
                    f"{avg_wind_speed:.1f} m/s"
                )
            
            with col2:
                st.metric(
                    "Dominant Wind Direction",
                    f"{dominant_direction:.0f}°"
                )
            
            with col3:
                st.metric(
                    "Max Wind Speed",
                    f"{max_wind_speed:.1f} m/s"
                )
            
            st.markdown("---")
            
            # Wind direction graph
            st.write("**Wind Direction Distribution Over Forecast Period:**")
            
            fig, ax = plt.subplots(figsize=(12, 6))
            
            hours = list(range(len(wind_directions)))
            
            ax.plot(hours, wind_directions, 'b-', linewidth=2, label='Wind Direction')
            ax.axhline(y=dominant_direction, color='r', linestyle='--', linewidth=2, label=f'Dominant Direction ({dominant_direction:.0f}°)')
            
            ax.set_xlabel('Hours', fontsize=12)
            ax.set_ylabel('Wind Direction (degrees)', fontsize=12)
            ax.set_title('Wind Direction Over Forecast Period', fontsize=14, fontweight='bold')
            ax.grid(True, alpha=0.3)
            ax.legend(fontsize=11)
            ax.set_ylim(0, 360)
            ax.set_yticks([0, 45, 90, 135, 180, 225, 270, 315, 360])
            ax.set_yticklabels(['N (0°)', 'NE (45°)', 'E (90°)', 'SE (135°)', 'S (180°)', 'SW (225°)', 'W (270°)', 'NW (315°)', 'N (360°)'])
            
            st.pyplot(fig)
            
            st.markdown("---")
            
            # Wind speed graph
            st.write("**Wind Speed Over Forecast Period:**")
            
            fig2, ax2 = plt.subplots(figsize=(12, 6))
            
            ax2.plot(hours, wind_speeds, 'g-', linewidth=2, label='Wind Speed (Hub Height)')
            ax2.axhline(y=avg_wind_speed, color='orange', linestyle='--', linewidth=2, label=f'Average Speed ({avg_wind_speed:.1f} m/s)')
            ax2.fill_between(hours, wind_speeds, alpha=0.3, color='green')
            
            ax2.set_xlabel('Hours', fontsize=12)
            ax2.set_ylabel('Wind Speed (m/s)', fontsize=12)
            ax2.set_title('Wind Speed Over Forecast Period', fontsize=14, fontweight='bold')
            ax2.grid(True, alpha=0.3)
            ax2.legend(fontsize=11)
            
            st.pyplot(fig2)
            
            st.markdown("---")
            
            
            # Wind rose visualization
            st.write("**Wind Direction Reference (Compass):**")
            
            wind_rose = """
                  N (0°)
                    ↑
                    |
        W (270°) ← ⊕ → E (90°)
                    |
                    ↓
                  S (180°)

Wind Direction Ranges:
N  (North):     0° - 22.5° | 337.5° - 360°
NE (Northeast): 22.5° - 67.5°
E  (East):      67.5° - 112.5°
SE (Southeast): 112.5° - 157.5°
S  (South):     157.5° - 202.5°
SW (Southwest): 202.5° - 247.5°
W  (West):      247.5° - 292.5°
NW (Northwest): 292.5° - 337.5°
            """
            
            st.code(wind_rose, language="text")
            
            st.markdown("---")
            
            # Simple placement strategy
            st.write("**Simple Placement Strategy:**")
            
            strategy = f"""
STEP 1: Identify Wind Direction
        Your dominant wind is from {compass} ({dominant_direction:.0f}°)
        
STEP 2: Place Windmill Upwind
        • If wind is from {compass}, place windmill to the {compass}
        • This ensures windmill catches wind first
        • Windmill blades will rotate maximally
        
STEP 3: Use Coordinates
        PRIMARY: Latitude {latitude - 0.015:.4f}°, Longitude {longitude:.4f}°
        (Approximately {WindmillPlacementSimple._get_distance_text()} toward {compass})
        
STEP 4: Verify Placement
        ✓ Check higher elevation (for stronger winds)
        ✓ Clear of obstructions
        ✓ Access for maintenance vehicles
        ✓ Safe distance from other turbines
        
RESULT: Windmill will:
        • Face into wind from {compass}
        • Rotate continuously with {avg_wind_speed:.1f} m/s average wind
        • Generate {metadata.get('rated_power', 2.5)} MW at rated conditions
        • Produce maximum energy based on this location
            """
            
            st.write(strategy)
            
        except Exception as e:
            logger.error(f"Error displaying placement guide: {str(e)}")
            st.error("Error displaying placement guide")
    
    @staticmethod
    def _get_dominant_direction(directions: List[float]) -> float:
        """Get dominant wind direction from list"""
        try:
            if not directions:
                return 0
            
            import math
            # Convert to radians
            directions_rad = [math.radians(d) for d in directions]
            
            # Calculate circular mean
            sin_sum = sum(math.sin(d) for d in directions_rad) / len(directions_rad)
            cos_sum = sum(math.cos(d) for d in directions_rad) / len(directions_rad)
            
            mean_rad = math.atan2(sin_sum, cos_sum)
            mean_deg = math.degrees(mean_rad)
            
            if mean_deg < 0:
                mean_deg += 360
            
            return mean_deg
        except:
            return 0
    
    @staticmethod
    def _degree_to_compass(degrees: float) -> str:
        """Convert degree to compass direction"""
        dirs = ['N', 'NNE', 'NE', 'ENE', 'E', 'ESE', 'SE', 'SSE',
               'S', 'SSW', 'SW', 'WSW', 'W', 'WNW', 'NW', 'NNW']
        try:
            ix = round(degrees / 22.5) % 16
            return dirs[ix]
        except:
            return 'Unknown'
    
    @staticmethod
    def _get_distance_text() -> str:
        """Get distance text for placement"""
        return "1-2 km"
