#!/usr/bin/env python3
"""
QC Automation Platform - Main Entry Point
Automated Quality Control Analysis System

Usage:
    python main.py                    # Generate data and run full analysis
    python main.py --data-only        # Only generate sample data
    python main.py --analyze-only     # Only analyze existing data
"""

import sys
import argparse
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.data_generator import generate_sample_data, save_dataset
from src.validator import QualityValidator
from src.report_generator import ReportGenerator
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """Main execution function"""
    
    # Parse command line arguments
    parser = argparse.ArgumentParser(
        description='QC Automation Platform - Automated Quality Control System'
    )
    parser.add_argument(
        '--data-only', 
        action='store_true',
        help='Only generate sample data without analysis'
    )
    parser.add_argument(
        '--analyze-only',
        action='store_true',
        help='Only analyze existing data without generating new data'
    )
    parser.add_argument(
        '--samples',
        type=int,
        default=500,
        help='Number of samples to generate (default: 500)'
    )
    
    args = parser.parse_args()
    
    print("="*70)
    print("  QC AUTOMATION PLATFORM")
    print("  Automated Quality Control Analysis System")
    print("="*70)
    print()
    
    data_file = Path("data/inspection_data.xlsx")
    
    # Step 1: Generate data (unless analyze-only mode)
    if not args.analyze_only:
        logger.info("STEP 1: Generating sample data...")
        df = generate_sample_data(num_samples=args.samples)
        data_file = save_dataset(df)
        logger.info(f"Generated {len(df)} samples")
        
        if args.data_only:
            logger.info("Data generation complete. Exiting (--data-only mode)")
            return
    
    # Step 2: Validate data
    logger.info("STEP 2: Validating quality control data...")
    validator = QualityValidator()
    
    if not data_file.exists():
        logger.error(f"Data file not found: {data_file}")
        logger.error("Run without --analyze-only first to generate data")
        sys.exit(1)
    
    df = validator.load_data(str(data_file))
    df_nc = validator.analyze_dataset(df)
    stats = validator.get_statistics(df, df_nc)
    
    # Step 3: Generate report
    logger.info("STEP 3: Generating PDF report...")
    reporter = ReportGenerator()
    chart_path = reporter.create_visualization(df, df_nc)
    pdf_path = reporter.generate_pdf(stats, df_nc, chart_path)
    
    # Print results
    print()
    print("="*70)
    print("  ANALYSIS COMPLETE")
    print("="*70)
    print(f"  Total Samples:        {stats['total_samples']}")
    print(f"  Non-Conformities:     {stats['non_conformities']}")
    print(f"  Compliance Rate:      {stats['compliance_rate']:.1f}%")
    print(f"  Critical Issues:      {stats['critical_issues']}")
    print("="*70)
    print(f"  Report saved to:      {pdf_path}")
    print(f"  Chart saved to:       {chart_path}")
    print("="*70)
    print()
    logger.info("All operations completed successfully!")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nOperation cancelled by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Error: {e}")
        sys.exit(1)