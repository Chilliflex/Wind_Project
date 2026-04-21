
# Wind Energy Prediction System

A comprehensive physics-based wind energy forecasting system using real-time meteorological data from Open-Meteo API and Streamlit frontend.

## Features

- **Physics-Based Forecasting**: Derives accurate wind power predictions using theoretical power curves and aerodynamic principles
- **Real-Time Data Integration**: Fetches meteorological data from Open-Meteo API (no authentication required)
- **Multi-Scale Feature Engineering**: Calculates air density, wind shear, turbulence intensity, and other physics-based features
- **Uncertainty Quantification**: Provides 95% confidence intervals for all predictions
- **Interactive Dashboard**: User-friendly Streamlit interface with comprehensive visualizations
- **CSV Export**: Full data export with metadata for research purposes
- **Turbine Library**: Pre-configured specifications for major turbine manufacturers
- **Custom Turbine Support**: Supports user-defined turbine parameters

## Project Structure

```
wind-energy-prediction-system/
├── requirements.txt              # Python dependencies
├── config.yaml                   # Configuration file
├── README.md                     # This file
├── .env                          # Environment variables (optional)
│
├── data_layer/
│   ├── __init__.py
│   ├── open_meteo_api.py        # API integration
│   ├── feature_engineering.py   # Physics-based features
│   ├── power_curve_calculator.py # Power curve models
│   └── turbine_specifications.py # Turbine database
│
├── models/
│   ├── __init__.py
│   ├── physics_models.py        # Main forecast engine
│   ├── base_predictor.py        # Base classes
│   └── ensemble_forecaster.py   # Ensemble methods
│
├── preprocessing/
│   ├── __init__.py
│   ├── data_transformer.py      # Normalization & transformation
│   ├── feature_selector.py      # Feature selection
│   ├── temporal_decomposer.py   # Wavelet decomposition
│   └── validator.py             # Data validation
│
├── utils/
│   ├── __init__.py
│   ├── constants.py             # Constants & parameters
│   ├── logger.py                # Logging setup
│   ├── validators.py            # Input validation
│   └── file_handlers.py         # File I/O operations
│
├── frontend/
│   ├── app.py                   # Main Streamlit app
│   ├── components/
│   │   ├── input_panel.py
│   │   ├── visualization.py
│   │   └── export_module.py
│   └── pages/
│       ├── dashboard.py
│       └── forecast_view.py
│
└── tests/
    ├── __init__.py
    ├── test_api_integration.py
    └── test_power_curve.py
```

## Installation

### 1. Create Virtual Environment (Python 3.10+)

```bash
# Using venv
py -3.10 -m venv wind_energy_env

# Activate environment
# On Windows:
wind_energy_env\Scripts\activate

# On macOS/Linux:
source wind_energy_env/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

## Usage

### Running the Application

```bash
streamlit run frontend/app.py
```

The application will open in your default browser at `http://localhost:8501`

### Using the API Programmatically

```python
from models.physics_models import PhysicsBasedForecast

# Initialize
forecast_engine = PhysicsBasedForecast(
    latitude=51.5074,
    longitude=-0.1278,
    turbine_specs={
        'cut_in': 3.0,
        'rated_speed': 12.0,
        'cutout': 25.0,
        'rated_power': 2.5,
        'rotor_diameter': 96.0,
        'hub_height': 80.0
    }
)

# Generate forecast
predictions = forecast_engine.get_forecast(days=7, confidence_level=0.95)

# Export to CSV
from utils.file_handlers import CSVExporter
csv_path = CSVExporter.export_with_metadata(predictions, metadata)
```

## Technical Specifications

### Physics-Based Features

The system calculates the following derived features:

1. **Air Density**: Using ideal gas law with humidity correction
   - Formula: \(\rho = \frac{P_{dry}}{R \cdot T} + \frac{P_{vapor}}{R_v \cdot T}\)

2. **Wind Shear Exponent**: From logarithmic wind profile
   - Formula: \(\alpha = \frac{\ln(v_{hub}/v_{10m})}{\ln(h_{hub}/10)}\)

3. **Turbulence Intensity**: Estimated from cloud cover and wind speed
   - Typical range: 0.05 - 0.25

4. **Power Density**: Total wind energy potential
   - Formula: \(P = 0.5 \times \rho \times A \times v^3\)

### Power Curve Model

Piecewise power law with air density correction:

- **Region 1** (v < cut-in): P = 0
- **Region 2** (cut-in ≤ v < rated): \(P = P_{rated} \times \left(\frac{v - v_{ci}}{v_r - v_{ci}}\right)^3\)
- **Region 3** (rated ≤ v < cut-out): P = P_rated
- **Region 4** (v ≥ cut-out): P = 0

Air density correction applied in partial-load region:
\(P_{corrected} = P_{base} \times \frac{\rho}{\rho_0}\)

### Turbine Library

Pre-configured turbines:
- Siemens SG 2.5-70
- GE 2.75-103
- Vestas V117 3.5 MW
- Enercon E82/2.5
- Nordex N117/3.0
- MHI Vestas 10 MW

## Input Parameters

### Location
- **Latitude**: -90 to 90 degrees
- **Longitude**: -180 to 180 degrees
- **Timezone**: UTC (default) or local timezone

### Turbine Specifications
- **Cut-in Speed**: Wind speed at which turbine starts generating (typically 2-3.5 m/s)
- **Rated Speed**: Wind speed at which turbine reaches rated power (typically 11-13 m/s)
- **Cut-out Speed**: Wind speed at which turbine shuts down (typically 24-25 m/s)
- **Rated Power**: Maximum power output (MW)
- **Rotor Diameter**: Blade span (meters)
- **Hub Height**: Height above ground (meters)

### Forecast Parameters
- **Forecast Days**: 1-7 days ahead
- **Confidence Level**: 0.80-0.99 (typically 0.95)

## Output Format

CSV export includes:

| Field | Description | Unit |
|-------|-------------|------|
| timestamp | ISO 8601 timestamp | - |
| wind_speed_10m | Wind speed at 10m height | m/s |
| wind_speed_hub | Wind speed at turbine hub | m/s |
| wind_direction | Wind direction | degrees (0-360) |
| temperature_c | Air temperature | °C |
| pressure_pa | Atmospheric pressure | Pa |
| air_density_kg_m3 | Calculated air density | kg/m³ |
| wind_shear_exponent | Vertical wind profile exponent | - |
| turbulence_intensity | Atmospheric turbulence | - |
| predicted_power_mw | Power generation forecast | MW |
| power_lower_bound_mw | 95% lower confidence bound | MW |
| power_upper_bound_mw | 95% upper confidence bound | MW |
| capacity_factor | Power as fraction of rated | 0-1 |
| confidence_level_percent | Confidence level used | % |

## Research Applications

This system is designed for:

1. **Wind Resource Assessment**: Evaluate site potential before installation
2. **Grid Planning**: Forecast generation for grid integration studies
3. **Operational Optimization**: Predict 7-day generation for maintenance scheduling
4. **Model Validation**: Compare predictions against actual generation data
5. **Feature Engineering Research**: Test new atmospheric parameters
6. **Physics-Based ML**: Foundation for hybrid ML-physics models

## Configuration

Edit `config.yaml` to customize:

- API endpoints and timeouts
- Forecast parameters (days, hours, variables)
- Default turbine specifications
- Data processing options
- Uncertainty quantification settings
- Output formatting

## Data Sources

- **Meteorological Data**: Open-Meteo API (https://open-meteo.com)
  - Variables: Wind speed (10m, 80m, 120m, 180m), direction, temperature, humidity, pressure, cloud cover
  - Resolution: Hourly
  - No authentication required

## Performance Considerations

- **API Calls**: ~1 request per forecast generation (~2-3 seconds)
- **Computation**: Typical forecast (7 days) processes in <5 seconds
- **Memory**: ~50-100 MB for full forecast data
- **Storage**: ~500 KB per 7-day forecast CSV

## Requirements

- Python 3.10+
- 2 GB RAM minimum
- Internet connection (for Open-Meteo API)
- Modern web browser (for Streamlit)

## Error Handling

The system includes comprehensive error handling for:

- Invalid location coordinates
- Unreachable API endpoints
- Missing or invalid turbine parameters
- Data quality issues
- Processing failures

All errors are logged with detailed messages for debugging.

## Citation

If you use this system in research, please cite:

```bibtex
@software{wind_energy_prediction_2025,
  title={Wind Energy Prediction System: Physics-Based Forecasting with Real-Time Data Integration},
  author={Your Name},
  year={2025},
  url={https://github.com/yourusername/wind-energy-prediction}
}
```

## License

This project is provided as-is for research and educational purposes.

## Support

For issues, questions, or contributions, please refer to the project documentation or contact the development team.

## Changelog

### Version 1.0.0 (2025-11-05)
- Initial release
- Physics-based power curve modeling
- Real-time Open-Meteo API integration
- Streamlit dashboard
- CSV export functionality
- Uncertainty quantification
- Turbine library with 6 presets
