import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))

from services.data_cleaner import DataCleaner
import pandas as pd
import numpy as np

def test_data_cleaner():
    """Test the DataCleaner class with various data quality issues."""
    
    print("=== Testing DataCleaner ===\n")
    
    # Create test data with various issues
    test_data = {
        'date': ['2025-01-01', '01/02/2025', 'Jan 3, 2025', '', np.nan],
        'region': ['North', 'South', 'North', '', 'East'],
        'salesperson': ['Alice', 'Bob', 'Alice', 'Charlie', 'Diana'],
        'quantity': ['10', 'five', '8', '', '12'],
        'price': ['$1,250.50', '€200.25', '750', '$3,200.75', '950.00'],
        'total': ['$12,505.00', '1,001.25', '6000', '', '11,400']
    }
    
    # Add duplicate row
    df = pd.DataFrame(test_data)
    df = pd.concat([df, df.iloc[[0]]], ignore_index=True)  # Duplicate first row
    
    # Add completely empty row
    empty_row = pd.DataFrame({col: [''] for col in df.columns}, index=[len(df)])
    df = pd.concat([df, empty_row], ignore_index=True)
    
    print("Original Data:")
    print(df)
    print(f"\nOriginal shape: {df.shape}")
    print(f"Data types:\n{df.dtypes}")
    
    # Test cleaning
    cleaner = DataCleaner()
    
    cleaned_df, stats = cleaner.clean_data(
        df,
        remove_empty=True,
        remove_duplicates=True, 
        clean_dates=True,
        clean_numbers=True
    )
    
    print(f"\n=== Cleaning Results ===")
    print(f"Summary: {cleaner.get_cleaning_summary()}")
    print(f"\nDetailed stats:")
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    print(f"\nCleaned Data:")
    print(cleaned_df)
    print(f"\nCleaned shape: {cleaned_df.shape}")
    print(f"Cleaned data types:\n{cleaned_df.dtypes}")
    
    # Test specific functionality
    print(f"\n=== Specific Tests ===")
    
    # Test date parsing
    if 'date' in cleaned_df.columns:
        date_col = cleaned_df['date']
        print(f"Date column after cleaning:")
        print(f"  Type: {date_col.dtype}")
        print(f"  Sample values: {date_col.dropna().head().tolist()}")
    
    # Test numeric cleaning
    for col in ['quantity', 'price', 'total']:
        if col in cleaned_df.columns:
            numeric_col = cleaned_df[col]
            print(f"{col} column after cleaning:")
            print(f"  Type: {numeric_col.dtype}")
            print(f"  Sample values: {numeric_col.dropna().head().tolist()}")
    
    print(f"\n✅ DataCleaner test completed!")
    return cleaned_df

if __name__ == "__main__":
    test_data_cleaner()