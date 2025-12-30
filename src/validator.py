"""
Validation Engine Module
Analyzes laboratory data against ISO compliance limits
"""

import pandas as pd
import logging
from pathlib import Path
from typing import List, Dict, Tuple
from .config import COMPLIANCE_LIMITS, DATA_DIR

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class QualityValidator:
    """
    Main validation engine for quality control automation.
    Checks laboratory data against regulatory compliance limits.
    """
    
    def __init__(self, limits: Dict[str, float] = None):
        """
        Initialize validator with compliance limits.
        
        Args:
            limits: Dictionary with compliance limits (uses config defaults if None)
        """
        self.limits = limits or COMPLIANCE_LIMITS
        logger.info(f"✅ Validator initialized with limits: {self.limits}")
    
    
    def load_data(self, filepath: str) -> pd.DataFrame:
        """
        Load inspection data from Excel or CSV file.
        
        Args:
            filepath: Path to data file
            
        Returns:
            DataFrame with inspection data
            
        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If file format is invalid
        """
        file_path = Path(filepath)
        
        if not file_path.exists():
            raise FileNotFoundError(f"Data file not found: {filepath}")
        
        logger.info(f"📂 Loading data from: {filepath}")
        
        try:
            if file_path.suffix == '.xlsx':
                df = pd.read_excel(filepath)
            elif file_path.suffix == '.csv':
                df = pd.read_csv(filepath)
            else:
                raise ValueError(f"Unsupported file format: {file_path.suffix}")
            
            logger.info(f"✅ Loaded {len(df)} samples")
            return df
            
        except Exception as e:
            logger.error(f"❌ Error loading data: {e}")
            raise
    
    
    def validate_sample(self, row: pd.Series) -> Tuple[bool, List[str]]:
        """
        Validate a single sample against compliance limits.
        
        Args:
            row: DataFrame row with sample data
            
        Returns:
            Tuple of (is_compliant, list_of_issues)
        """
        issues = []
        
        # Check pressure
        if row['Pressure_Bar'] > self.limits['Pressure_Max']:
            issues.append(f"HIGH PRESSURE ({row['Pressure_Bar']} Bar)")
        
        # Check temperature
        if row['Temperature_C'] > self.limits['Temp_Max']:
            issues.append(f"OVERHEAT ({row['Temperature_C']}°C)")
        
        # Check pH
        if not (self.limits['pH_Min'] <= row['pH_Level'] <= self.limits['pH_Max']):
            issues.append(f"pH OUT OF RANGE ({row['pH_Level']})")
        
        is_compliant = len(issues) == 0
        return is_compliant, issues
    
    
    def analyze_dataset(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Analyze complete dataset and identify non-conformities.
        
        Args:
            df: DataFrame with inspection data
            
        Returns:
            DataFrame with only non-compliant samples
        """
        logger.info("🔍 Starting validation process...")
        
        non_conformities = []
        
        for index, row in df.iterrows():
            is_compliant, issues = self.validate_sample(row)
            
            if not is_compliant:
                non_conformities.append({
                    'Sample_ID': row['Sample_ID'],
                    'Date': str(row['Date_Time'])[:16],
                    'Inspector': row['Inspector_Ref'],
                    'Pressure_Bar': row['Pressure_Bar'],
                    'Temperature_C': row['Temperature_C'],
                    'pH_Level': row['pH_Level'],
                    'Issues': ", ".join(issues),
                    'Severity': self._calculate_severity(issues)
                })
        
        df_nc = pd.DataFrame(non_conformities)
        
        logger.info(f"⚠️  Non-conformities detected: {len(df_nc)} ({len(df_nc)/len(df)*100:.1f}%)")
        
        return df_nc
    
    
    def _calculate_severity(self, issues: List[str]) -> str:
        """
        Calculate severity level based on number and type of issues.
        
        Args:
            issues: List of issue descriptions
            
        Returns:
            Severity level: 'LOW', 'MEDIUM', or 'CRITICAL'
        """
        num_issues = len(issues)
        
        # Check for critical keywords
        critical_keywords = ['OVERHEAT', 'HIGH PRESSURE']
        has_critical = any(keyword in issue for issue in issues for keyword in critical_keywords)
        
        if has_critical or num_issues >= 2:
            return 'CRITICAL'
        elif num_issues == 1:
            return 'MEDIUM'
        else:
            return 'LOW'
    
    
    def get_statistics(self, df: pd.DataFrame, df_nc: pd.DataFrame) -> Dict:
        """
        Calculate summary statistics for the analysis.
        
        Args:
            df: Original dataset
            df_nc: Non-conformities dataset
            
        Returns:
            Dictionary with statistics
        """
        stats = {
            'total_samples': len(df),
            'non_conformities': len(df_nc),
            'compliance_rate': ((len(df) - len(df_nc)) / len(df) * 100),
            'avg_pressure': df['Pressure_Bar'].mean(),
            'avg_temperature': df['Temperature_C'].mean(),
            'avg_ph': df['pH_Level'].mean(),
            'critical_issues': len(df_nc[df_nc['Severity'] == 'CRITICAL']) if len(df_nc) > 0 else 0
        }
        
        logger.info(f"📊 Analysis complete: {stats['compliance_rate']:.1f}% compliance rate")
        
        return stats


# Script entry point for testing
if __name__ == "__main__":
    # Test the validator
    validator = QualityValidator()
    
    # Load test data
    df = validator.load_data("data/inspection_data.xlsx")
    
    # Analyze
    df_nc = validator.analyze_dataset(df)
    
    # Get stats
    stats = validator.get_statistics(df, df_nc)
    
    print("\n" + "="*60)
    print("VALIDATION RESULTS")
    print("="*60)
    print(f"Total Samples: {stats['total_samples']}")
    print(f"Non-Conformities: {stats['non_conformities']}")
    print(f"Compliance Rate: {stats['compliance_rate']:.1f}%")
    print(f"Critical Issues: {stats['critical_issues']}")
    print("="*60)
    
    if len(df_nc) > 0:
        print("\nSample of Non-Conformities:")
        print(df_nc.head())