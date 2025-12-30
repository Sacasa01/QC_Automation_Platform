"""
Configuration file for QC Automation Platform
Contains all regulatory limits and system settings
"""

# ISO Compliance Limits
COMPLIANCE_LIMITS = {
    'Pressure_Max': 10.0,
    'Temp_Max': 60.0,
    'pH_Min': 6.0,
    'pH_Max': 8.0
}

# System Settings
OUTPUT_DIR = "reports"
DATA_DIR = "data"
MAX_WORKERS = 20
TIMEOUT = 30
MAX_RETRIES = 3

# Data Generation Settings
NUM_SAMPLES = 500
DEFECT_PROBABILITY = 0.10  # 10% de muestras defectuosas

# Report Settings
REPORT_TITLE = "Automated Quality Control Report"
CHART_DPI = 150