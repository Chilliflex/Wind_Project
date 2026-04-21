
"""
utils/india_energy_pricing.py
India electricity pricing and tariff calculations
Based on renewable energy rates as of 2025
"""

from typing import Dict, Any, Optional
from utils.logger import logger

class IndiaEnergyPricing:
    """Calculate electricity revenue for India wind energy projects"""
    
    # Wind Energy Tariff Rates (₹/kWh) - as of 2025
    # Source: CERC (Central Electricity Regulatory Commission)
    TARIFF_RATES = {
        'wind_competitive_bid': 3.50,      # Competitive bidding rate
        'wind_standard': 4.50,              # Standard tariff
        'grid_average': 4.00,               # Average grid rate
        'solar_wind_blended': 4.25,        # Blended rate
        'renewable_energy_min': 3.00,      # Minimum renewable rate
        'renewable_energy_max': 6.50,      # Maximum renewable rate
    }
    
    # Regional variations in tariff (multiplier to base rate)
    REGIONAL_MULTIPLIERS = {
        'maharashtra': 1.00,
        'tamil_nadu': 0.95,
        'rajasthan': 0.90,
        'karnataka': 1.05,
        'andhra_pradesh': 0.92,
        'telangana': 0.98,
        'punjab': 1.02,
        'himachal_pradesh': 1.10,
        'uttarakhand': 1.08,
        'gujarat': 0.95,
        'default': 1.00
    }
    
    # GST and other taxes
    GST_RATE = 0.05  # 5% GST on electricity
    
    @staticmethod
    def get_default_tariff(tariff_type: str = 'wind_standard') -> float:
        """
        Get wind energy tariff rate for India
        
        Args:
            tariff_type: Type of tariff
            ('wind_competitive_bid', 'wind_standard', 'grid_average', etc.)
            
        Returns:
            Tariff rate in ₹/kWh
        """
        try:
            rate = IndiaEnergyPricing.TARIFF_RATES.get(tariff_type, 4.50)
            logger.info(f"Using tariff rate: {rate} ₹/kWh ({tariff_type})")
            return rate
        except Exception as e:
            logger.warning(f"Error getting tariff: {str(e)}, using default 4.50 ₹/kWh")
            return 4.50
    
    @staticmethod
    def get_regional_rate(tariff_rate: float, region: str = 'maharashtra') -> float:
        """
        Adjust tariff rate for specific region
        
        Args:
            tariff_rate: Base tariff rate (₹/kWh)
            region: Indian state/region name
            
        Returns:
            Adjusted tariff rate (₹/kWh)
        """
        try:
            region_lower = region.lower().replace(' ', '_')
            multiplier = IndiaEnergyPricing.REGIONAL_MULTIPLIERS.get(region_lower, 1.00)
            adjusted_rate = tariff_rate * multiplier
            
            logger.info(f"Regional adjustment ({region}): {multiplier}x = {adjusted_rate} ₹/kWh")
            return adjusted_rate
        except Exception as e:
            logger.warning(f"Error adjusting regional rate: {str(e)}")
            return tariff_rate
    
    @staticmethod
    def calculate_energy_revenue(energy_mwh: float, tariff_rate: float, 
                                 include_tax: bool = True) -> Dict[str, float]:
        """
        Calculate revenue from energy generation
        
        Args:
            energy_mwh: Total energy generated (MWh)
            tariff_rate: Electricity tariff (₹/kWh)
            include_tax: Include GST in calculation
            
        Returns:
            Dictionary with revenue breakdown
        """
        try:
            # Convert MWh to kWh
            energy_kwh = energy_mwh * 1000
            
            # Base revenue
            base_revenue = energy_kwh * tariff_rate
            
            # Tax
            tax_amount = base_revenue * IndiaEnergyPricing.GST_RATE
            
            # Total revenue
            total_revenue = base_revenue + tax_amount if include_tax else base_revenue
            
            result = {
                'energy_mwh': energy_mwh,
                'energy_kwh': energy_kwh,
                'tariff_rate_per_kwh': tariff_rate,
                'base_revenue_inr': base_revenue,
                'gst_5_percent': tax_amount,
                'total_revenue_inr': total_revenue,
                'revenue_per_day': total_revenue / (energy_mwh / 24) if energy_mwh > 0 else 0,
                'revenue_per_mwh': total_revenue / energy_mwh if energy_mwh > 0 else 0
            }
            
            logger.info(f"Revenue calculated: ₹{total_revenue:,.2f}")
            return result
            
        except Exception as e:
            logger.error(f"Error calculating revenue: {str(e)}")
            return {}
    
    @staticmethod
    def calculate_annual_revenue(daily_energy_mwh: float, tariff_rate: float,
                                plant_capacity_mw: float = 0) -> Dict[str, Any]:
        """
        Project annual revenue
        
        Args:
            daily_energy_mwh: Average daily energy (MWh)
            tariff_rate: Electricity tariff (₹/kWh)
            plant_capacity_mw: Wind turbine rated capacity (MW)
            
        Returns:
            Dictionary with annual projections
        """
        try:
            # Annual calculations
            annual_energy_mwh = daily_energy_mwh * 365
            
            revenue = IndiaEnergyPricing.calculate_energy_revenue(
                annual_energy_mwh, tariff_rate, include_tax=True
            )
            
            # Capacity factor
            capacity_factor = 0
            if plant_capacity_mw > 0:
                # CF = (Actual energy / Max possible) × 100
                max_possible = plant_capacity_mw * 24 * 365 / 1000  # in MWh
                capacity_factor = (annual_energy_mwh / max_possible) * 100
            
            result = {
                'daily_energy_mwh': daily_energy_mwh,
                'annual_energy_mwh': annual_energy_mwh,
                'plant_capacity_mw': plant_capacity_mw,
                'capacity_factor_percent': capacity_factor,
                'tariff_rate_per_kwh': tariff_rate,
                'annual_revenue_inr': revenue.get('total_revenue_inr', 0),
                'monthly_revenue_inr': revenue.get('total_revenue_inr', 0) / 12,
                'daily_revenue_inr': revenue.get('total_revenue_inr', 0) / 365,
            }
            
            logger.info(f"Annual revenue: ₹{result['annual_revenue_inr']:,.2f}")
            return result
            
        except Exception as e:
            logger.error(f"Error calculating annual revenue: {str(e)}")
            return {}
    
    @staticmethod
    def calculate_roi_payback(project_cost_cr: float, annual_revenue_inr: float,
                             operation_cost_annual_inr: float = 0) -> Dict[str, Any]:
        """
        Calculate ROI and payback period
        
        Args:
            project_cost_cr: Project cost in Crores (₹ Cr)
            annual_revenue_inr: Annual revenue in rupees
            operation_cost_annual_inr: Annual operation & maintenance cost
            
        Returns:
            ROI and payback period analysis
        """
        try:
            project_cost_inr = project_cost_cr * 10_000_000  # Convert Cr to rupees
            
            # Net annual revenue
            net_annual_revenue = annual_revenue_inr - operation_cost_annual_inr
            
            # Payback period (years)
            payback_years = project_cost_inr / net_annual_revenue if net_annual_revenue > 0 else float('inf')
            
            # ROI
            roi_percent = (net_annual_revenue / project_cost_inr) * 100
            
            result = {
                'project_cost_crores': project_cost_cr,
                'project_cost_inr': project_cost_inr,
                'annual_revenue_inr': annual_revenue_inr,
                'annual_opex_inr': operation_cost_annual_inr,
                'net_annual_revenue_inr': net_annual_revenue,
                'roi_percent': roi_percent,
                'payback_period_years': payback_years,
                '10_year_revenue_inr': net_annual_revenue * 10 - project_cost_inr,
                '25_year_revenue_inr': net_annual_revenue * 25 - project_cost_inr,
            }
            
            logger.info(f"ROI: {roi_percent:.2f}%, Payback: {payback_years:.1f} years")
            return result
            
        except Exception as e:
            logger.error(f"Error calculating ROI: {str(e)}")
            return {}
    
    @staticmethod
    def get_pricing_summary(energy_mwh: float, 
                           tariff_type: str = 'wind_standard',
                           region: str = 'maharashtra') -> Dict[str, Any]:
        """
        Get complete pricing summary for forecast period
        
        Args:
            energy_mwh: Total energy generated (MWh)
            tariff_type: Type of tariff to use
            region: Region for rate adjustment
            
        Returns:
            Complete pricing breakdown
        """
        try:
            # Get tariff
            base_rate = IndiaEnergyPricing.get_default_tariff(tariff_type)
            adjusted_rate = IndiaEnergyPricing.get_regional_rate(base_rate, region)
            
            # Calculate revenue
            revenue = IndiaEnergyPricing.calculate_energy_revenue(
                energy_mwh, adjusted_rate, include_tax=True
            )
            
            summary = {
                'energy_generated_mwh': energy_mwh,
                'tariff_type': tariff_type,
                'base_tariff_per_kwh': base_rate,
                'region': region,
                'regional_adjusted_tariff': adjusted_rate,
                'base_revenue_inr': revenue.get('base_revenue_inr', 0),
                'gst_inr': revenue.get('gst_5_percent', 0),
                'total_revenue_inr': revenue.get('total_revenue_inr', 0),
                'revenue_per_mwh': revenue.get('revenue_per_mwh', 0),
            }
            
            return summary
            
        except Exception as e:
            logger.error(f"Error getting pricing summary: {str(e)}")
            return {}
    
    @staticmethod
    def list_tariff_options() -> Dict[str, float]:
        """Get all available tariff options"""
        return IndiaEnergyPricing.TARIFF_RATES
    
    @staticmethod
    def list_regions() -> list:
        """Get list of supported regions"""
        return list(IndiaEnergyPricing.REGIONAL_MULTIPLIERS.keys())
