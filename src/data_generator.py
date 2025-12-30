"""
Data Generator Module
Simulates laboratory inspection data for testing purposes
"""

import pandas as pd
import random
from datetime import datetime, timedelta
from pathlib import Path
import logging
from .config import NUM_SAMPLES, DEFECT_PROBABILITY, DATA_DIR, COMPLIANCE_LIMITS

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def generate_sample_data(num_samples: int = NUM_SAMPLES, 
                         defect_prob: float = DEFECT_PROBABILITY) -> pd.DataFrame:
    """
    Generate simulated laboratory inspection data.
    
    Args:
        num_samples: Number of samples to generate
        defect_prob: Probability of generating a defective sample (0.0 to 1.0)
        
    Returns:
        DataFrame with columns: Sample_ID, Date_Time, Pressure_Bar, 
                                Temperature_C, pH_Level, Inspector_Ref
    """
    logger.info(f"🏭 Generating {num_samples} simulated lab samples...")
    
    data = []
    start_date = datetime(2025, 1, 1)
    
    for i in range(num_samples):
        sample_id = f"SGS-2025-{i+1:04d}"
        timestamp = start_date + timedelta(hours=i)
        
        # Decide if this sample should be defective
        is_defective = random.random() < defect_prob
        
        if is_defective:
            # Generate out-of-range values
            pressure, temp, ph = _generate_defective_sample()
        else:
            # Generate normal values within compliance limits
            pressure, temp, ph = _generate_normal_sample()
        
        inspector = random.choice(['Carlos G.', 'Ana R.', 'Santiago C.', 'Robot_X1'])
        
        data.append([sample_id, timestamp, pressure, temp, ph, inspector])
    
    df = pd.DataFrame(
        data, 
        columns=['Sample_ID', 'Date_Time', 'Pressure_Bar', 
                'Temperature_C', 'pH_Level', 'Inspector_Ref']
    )
    
    logger.info(f"✅ Generated {len(df)} samples ({int(defect_prob*100)}% defect rate)")
    return df


def _generate_defective_sample() -> tuple:
    """Generate a sample with at least one out-of-range parameter."""
    fault_type = random.choice(['pressure', 'temp', 'ph'])
    
    if fault_type == 'pressure':
        pressure = round(random.uniform(15.0, 20.0), 2)  # Over limit
        temp = round(random.uniform(40, 60), 1)
        ph = round(random.uniform(6.5, 7.5), 1)
    elif fault_type == 'temp':
        pressure = round(random.uniform(5.0, 9.0), 2)
        temp = round(random.uniform(90.0, 120.0), 1)  # Over limit
        ph = round(random.uniform(6.5, 7.5), 1)
    else:  # ph
        pressure = round(random.uniform(5.0, 9.0), 2)
        temp = round(random.uniform(40, 60), 1)
        ph = round(random.uniform(0.0, 3.0), 1)  # Under limit
    
    return pressure, temp, ph


def _generate_normal_sample() -> tuple:
    """Generate a sample within all compliance limits."""
    pressure = round(random.uniform(5.5, 9.5), 2)
    temp = round(random.uniform(45.0, 58.0), 1)
    ph = round(random.uniform(6.8, 7.8), 1)
    return pressure, temp, ph


def save_dataset(df: pd.DataFrame, filename: str = "inspection_data.xlsx") -> Path:
    """
    Save generated data to Excel file.
    
    Args:
        df: DataFrame with inspection data
        filename: Output filename
        
    Returns:
        Path to saved file
    """
    output_path = Path(DATA_DIR) / filename
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    df.to_excel(output_path, index=False)
    logger.info(f"💾 Dataset saved to: {output_path}")
    
    return output_path


# Script entry point (para ejecutar directamente)
if __name__ == "__main__":
    df = generate_sample_data()
    save_dataset(df)
    print(f"\n✅ Generated {len(df)} samples successfully!")