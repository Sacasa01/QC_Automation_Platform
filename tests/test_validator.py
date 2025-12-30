"""
Unit tests for QC Automation Platform
Tests validation logic and data processing
"""

import unittest
import pandas as pd
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.validator import QualityValidator
from src.config import COMPLIANCE_LIMITS


class TestQualityValidator(unittest.TestCase):
    """Test cases for QualityValidator class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.validator = QualityValidator()
        
        # Create sample test data
        self.test_data = pd.DataFrame({
            'Sample_ID': ['TEST-001', 'TEST-002', 'TEST-003', 'TEST-004'],
            'Date_Time': pd.date_range('2025-01-01', periods=4, freq='h'),
            'Pressure_Bar': [7.5, 15.0, 8.0, 9.0],  # TEST-002 is over limit
            'Temperature_C': [50.0, 55.0, 80.0, 45.0],  # TEST-003 is over limit
            'pH_Level': [7.2, 7.5, 7.0, 3.0],  # TEST-004 is out of range
            'Inspector_Ref': ['Ana R.', 'Carlos G.', 'Santiago C.', 'Robot_X1']
        })
    
    
    def test_validator_initialization(self):
        """Test that validator initializes with correct limits"""
        self.assertEqual(self.validator.limits['Pressure_Max'], 10.0)
        self.assertEqual(self.validator.limits['Temp_Max'], 60.0)
        self.assertEqual(self.validator.limits['pH_Min'], 6.0)
        self.assertEqual(self.validator.limits['pH_Max'], 8.0)
    
    
    def test_validate_compliant_sample(self):
        """Test validation of a compliant sample"""
        compliant_sample = self.test_data.iloc[0]  # TEST-001 (all values OK)
        is_compliant, issues = self.validator.validate_sample(compliant_sample)
        
        self.assertTrue(is_compliant)
        self.assertEqual(len(issues), 0)
    
    
    def test_validate_high_pressure(self):
        """Test detection of high pressure"""
        high_pressure_sample = self.test_data.iloc[1]  # TEST-002 (pressure 15.0)
        is_compliant, issues = self.validator.validate_sample(high_pressure_sample)
        
        self.assertFalse(is_compliant)
        self.assertEqual(len(issues), 1)
        self.assertIn("HIGH PRESSURE", issues[0])
    
    
    def test_validate_high_temperature(self):
        """Test detection of high temperature"""
        high_temp_sample = self.test_data.iloc[2]  # TEST-003 (temp 80.0)
        is_compliant, issues = self.validator.validate_sample(high_temp_sample)
        
        self.assertFalse(is_compliant)
        self.assertEqual(len(issues), 1)
        self.assertIn("OVERHEAT", issues[0])
    
    
    def test_validate_out_of_range_ph(self):
        """Test detection of pH out of range"""
        bad_ph_sample = self.test_data.iloc[3]  # TEST-004 (pH 3.0)
        is_compliant, issues = self.validator.validate_sample(bad_ph_sample)
        
        self.assertFalse(is_compliant)
        self.assertEqual(len(issues), 1)
        self.assertIn("pH OUT OF RANGE", issues[0])
    
    
    def test_analyze_dataset(self):
        """Test analysis of complete dataset"""
        df_nc = self.validator.analyze_dataset(self.test_data)
        
        # Should find 3 non-conformities (samples 2, 3, 4)
        self.assertEqual(len(df_nc), 3)
        
        # Check that correct samples are flagged
        flagged_ids = df_nc['Sample_ID'].tolist()
        self.assertIn('TEST-002', flagged_ids)
        self.assertIn('TEST-003', flagged_ids)
        self.assertIn('TEST-004', flagged_ids)
        self.assertNotIn('TEST-001', flagged_ids)
    
    
    def test_severity_calculation(self):
        """Test severity level calculation"""
        df_nc = self.validator.analyze_dataset(self.test_data)
        
        # Check that severity is assigned
        self.assertIn('Severity', df_nc.columns)
        
        # High pressure should be CRITICAL
        high_pressure_row = df_nc[df_nc['Sample_ID'] == 'TEST-002'].iloc[0]
        self.assertEqual(high_pressure_row['Severity'], 'CRITICAL')
    
    
    def test_statistics_calculation(self):
        """Test statistics generation"""
        df_nc = self.validator.analyze_dataset(self.test_data)
        stats = self.validator.get_statistics(self.test_data, df_nc)
        
        # Check basic statistics
        self.assertEqual(stats['total_samples'], 4)
        self.assertEqual(stats['non_conformities'], 3)
        self.assertEqual(stats['compliance_rate'], 25.0)  # 1/4 = 25%
        
        # Check averages are calculated
        self.assertIn('avg_pressure', stats)
        self.assertIn('avg_temperature', stats)
        self.assertIn('avg_ph', stats)


class TestDataValidation(unittest.TestCase):
    """Test cases for data validation and edge cases"""
    
    def setUp(self):
        self.validator = QualityValidator()
    
    
    def test_custom_limits(self):
        """Test validator with custom compliance limits"""
        custom_limits = {
            'Pressure_Max': 8.0,
            'Temp_Max': 50.0,
            'pH_Min': 6.5,
            'pH_Max': 7.5
        }
        custom_validator = QualityValidator(limits=custom_limits)
        
        self.assertEqual(custom_validator.limits['Pressure_Max'], 8.0)
        self.assertEqual(custom_validator.limits['Temp_Max'], 50.0)
    
    
def test_boundary_values(self):
    """Test validation at boundary values"""
    # Test 1: Sample exactly at limits (should PASS because we use > not >=)
    at_limit_data = pd.DataFrame({
        'Sample_ID': ['BOUNDARY-001'],
        'Date_Time': [pd.Timestamp('2025-01-01')],
        'Pressure_Bar': [10.0],  # Exactly at max (passes with >)
        'Temperature_C': [60.0],  # Exactly at max (passes with >)
        'pH_Level': [6.0],  # Exactly at min (passes)
        'Inspector_Ref': ['Test']
    })
    
    is_compliant, issues = self.validator.validate_sample(at_limit_data.iloc[0])
    self.assertTrue(is_compliant)  # Should pass because we're AT limit, not OVER
    
    # Test 2: Sample slightly OVER limit (should FAIL)
    over_limit_data = pd.DataFrame({
        'Sample_ID': ['BOUNDARY-002'],
        'Date_Time': [pd.Timestamp('2025-01-01')],
        'Pressure_Bar': [10.1],  # Over max
        'Temperature_C': [60.1],  # Over max
        'pH_Level': [7.0],
        'Inspector_Ref': ['Test']
    })
    
    is_compliant, issues = self.validator.validate_sample(over_limit_data.iloc[0])
    self.assertFalse(is_compliant)  # Should fail
    self.assertEqual(len(issues), 2)  # Both pressure and temp are over


def run_tests():
    """Run all tests and print results"""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test cases
    suite.addTests(loader.loadTestsFromTestCase(TestQualityValidator))
    suite.addTests(loader.loadTestsFromTestCase(TestDataValidation))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    print(f"Tests run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print("="*60)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)