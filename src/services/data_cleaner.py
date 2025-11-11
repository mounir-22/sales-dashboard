import pandas as pd
import numpy as np
import re
from typing import Dict, List, Optional, Tuple
from datetime import datetime

class DataCleaner:
    """
    Clean merged data to make it analysis-ready.
    Handles common data quality issues like duplicates, date formats, numeric formatting.
    """
    
    def __init__(self):
        self.cleaning_stats = {
            'original_rows': 0,
            'final_rows': 0,
            'empty_rows_removed': 0,
            'duplicates_removed': 0,
            'dates_normalized': 0,
            'numeric_fields_cleaned': 0,
            'errors': []
        }
    
    def clean_data(self, df: pd.DataFrame, 
                   remove_empty: bool = True,
                   remove_duplicates: bool = True, 
                   clean_dates: bool = True,
                   clean_numbers: bool = True,
                   date_columns: Optional[List[str]] = None,
                   numeric_columns: Optional[List[str]] = None) -> Tuple[pd.DataFrame, Dict]:
        """
        Clean the DataFrame with configurable options.
        
        Args:
            df: Input DataFrame
            remove_empty: Remove rows that are completely empty
            remove_duplicates: Remove exact duplicate rows
            clean_dates: Parse and normalize date columns
            clean_numbers: Clean numeric formatting (remove commas, currency symbols)
            date_columns: List of columns to treat as dates (auto-detect if None)
            numeric_columns: List of columns to clean as numbers (auto-detect if None)
            
        Returns:
            Tuple of (cleaned_df, cleaning_stats)
        """
        
        # Reset stats
        self.cleaning_stats = {
            'original_rows': len(df),
            'final_rows': 0,
            'empty_rows_removed': 0,
            'duplicates_removed': 0,
            'dates_normalized': 0,
            'numeric_fields_cleaned': 0,
            'errors': []
        }
        
        if df.empty:
            self.cleaning_stats['final_rows'] = 0
            return df, self.cleaning_stats
            
        # Work on a copy
        cleaned_df = df.copy()
        
        # Step 1: Remove empty rows
        if remove_empty:
            cleaned_df = self._remove_empty_rows(cleaned_df)
        
        # Step 2: Remove duplicates
        if remove_duplicates:
            cleaned_df = self._remove_duplicates(cleaned_df)
        
        # Step 3: Clean dates
        if clean_dates:
            cleaned_df = self._clean_dates(cleaned_df, date_columns)
        
        # Step 4: Clean numeric columns
        if clean_numbers:
            cleaned_df = self._clean_numeric_columns(cleaned_df, numeric_columns)
        
        self.cleaning_stats['final_rows'] = len(cleaned_df)
        
        return cleaned_df, self.cleaning_stats
    
    def _remove_empty_rows(self, df: pd.DataFrame) -> pd.DataFrame:
        """Remove rows that are completely empty or only contain whitespace/NaN."""
        initial_count = len(df)
        
        # Check for rows that are all NaN or empty strings
        # First convert empty strings to NaN
        df_check = df.replace('', np.nan)
        
        # Remove rows where all values are NaN (excluding metadata columns)
        metadata_cols = ['__source_file', '__sheet']
        data_cols = [col for col in df.columns if col not in metadata_cols]
        
        if data_cols:
            # Keep rows that have at least one non-NaN value in data columns
            mask = df_check[data_cols].notna().any(axis=1)
            cleaned_df = df[mask].copy()
        else:
            cleaned_df = df.copy()
        
        self.cleaning_stats['empty_rows_removed'] = initial_count - len(cleaned_df)
        return cleaned_df
    
    def _remove_duplicates(self, df: pd.DataFrame) -> pd.DataFrame:
        """Remove exact duplicate rows."""
        initial_count = len(df)
        
        # Keep only the first occurrence of duplicates
        # Exclude metadata columns from duplicate detection
        metadata_cols = ['__source_file', '__sheet'] 
        data_cols = [col for col in df.columns if col not in metadata_cols]
        
        if data_cols:
            # Remove duplicates based on data columns only
            cleaned_df = df.drop_duplicates(subset=data_cols, keep='first').copy()
        else:
            cleaned_df = df.drop_duplicates(keep='first').copy()
        
        self.cleaning_stats['duplicates_removed'] = initial_count - len(cleaned_df)
        return cleaned_df
    
    def _clean_dates(self, df: pd.DataFrame, date_columns: Optional[List[str]] = None) -> pd.DataFrame:
        """Parse and normalize date columns."""
        cleaned_df = df.copy()
        
        # Auto-detect date columns if not specified
        if date_columns is None:
            date_columns = []
            for col in df.columns:
                col_lower = col.lower()
                if any(date_word in col_lower for date_word in ['date', 'time', 'day', 'month', 'year']):
                    date_columns.append(col)
        
        dates_cleaned = 0
        
        for col in date_columns:
            if col not in df.columns:
                continue
                
            try:
                # Convert to string first, handle NaN
                col_data = df[col].astype(str).replace('nan', '').replace('', np.nan)
                
                # Parse dates with multiple format support
                parsed_dates = pd.to_datetime(col_data, 
                                            errors='coerce',
                                            infer_datetime_format=True,
                                            dayfirst=False)  # Assume US format by default
                
                # Count how many dates were successfully parsed
                valid_dates = parsed_dates.notna().sum()
                original_valid = col_data.notna().sum()
                
                if valid_dates > 0:
                    cleaned_df[col] = parsed_dates
                    dates_cleaned += valid_dates
                    
                    # Log parsing success rate
                    if valid_dates < original_valid:
                        failed_parses = original_valid - valid_dates
                        self.cleaning_stats['errors'].append(
                            f"Date column '{col}': {failed_parses} values couldn't be parsed"
                        )
                        
            except Exception as e:
                self.cleaning_stats['errors'].append(f"Error cleaning date column '{col}': {str(e)}")
        
        self.cleaning_stats['dates_normalized'] = dates_cleaned
        return cleaned_df
    
    def _clean_numeric_columns(self, df: pd.DataFrame, numeric_columns: Optional[List[str]] = None) -> pd.DataFrame:
        """Clean numeric formatting and convert to appropriate types."""
        cleaned_df = df.copy()
        
        # Auto-detect numeric columns if not specified
        if numeric_columns is None:
            numeric_columns = []
            for col in df.columns:
                col_lower = col.lower()
                if any(num_word in col_lower for num_word in 
                      ['price', 'cost', 'amount', 'total', 'revenue', 'quantity', 'qty', 'units', 'count']):
                    numeric_columns.append(col)
        
        fields_cleaned = 0
        
        for col in numeric_columns:
            if col not in df.columns:
                continue
                
            try:
                # Convert to string for cleaning
                col_data = df[col].astype(str)
                
                # Clean numeric formatting
                cleaned_values = self._clean_numeric_series(col_data)
                
                # Attempt to convert to numeric
                if 'quantity' in col.lower() or 'qty' in col.lower() or 'units' in col.lower() or 'count' in col.lower():
                    # Integer columns
                    numeric_values = pd.to_numeric(cleaned_values, errors='coerce')
                    # Convert to int where possible (no decimals)
                    int_mask = numeric_values.notna() & (numeric_values % 1 == 0)
                    if int_mask.any():
                        numeric_values = numeric_values.astype('Int64')  # Nullable integer
                else:
                    # Float columns  
                    numeric_values = pd.to_numeric(cleaned_values, errors='coerce')
                
                # Count successful conversions
                valid_numbers = numeric_values.notna().sum()
                original_valid = (cleaned_values != '').sum()
                
                if valid_numbers > 0:
                    cleaned_df[col] = numeric_values
                    fields_cleaned += 1
                    
                    # Log conversion success rate
                    if valid_numbers < original_valid:
                        failed_conversions = original_valid - valid_numbers
                        self.cleaning_stats['errors'].append(
                            f"Numeric column '{col}': {failed_conversions} values couldn't be converted"
                        )
                        
            except Exception as e:
                self.cleaning_stats['errors'].append(f"Error cleaning numeric column '{col}': {str(e)}")
        
        self.cleaning_stats['numeric_fields_cleaned'] = fields_cleaned
        return cleaned_df
    
    def _clean_numeric_series(self, series: pd.Series) -> pd.Series:
        """Clean a series of numeric values in string format."""
        # Handle common numeric formatting issues
        cleaned = series.copy()
        
        # Replace 'nan', 'NaN', empty strings with actual NaN
        cleaned = cleaned.replace(['nan', 'NaN', ''], np.nan)
        
        # For non-NaN values, clean formatting
        mask = cleaned.notna()
        if mask.any():
            # Remove currency symbols, spaces, and other non-numeric characters except digits, dots, commas, minus
            cleaned.loc[mask] = cleaned.loc[mask].str.replace(r'[^\d.,\-]', '', regex=True)
            
            # Handle comma as thousand separator (e.g., "1,234.56" -> "1234.56")
            # Be careful with European format (e.g., "1.234,56")
            cleaned.loc[mask] = cleaned.loc[mask].str.replace(r'(\d),(\d{3})', r'\1\2', regex=True)
            
            # Handle word numbers (basic cases)
            word_to_num = {
                'zero': '0', 'one': '1', 'two': '2', 'three': '3', 'four': '4', 'five': '5',
                'six': '6', 'seven': '7', 'eight': '8', 'nine': '9', 'ten': '10'
            }
            
            for word, num in word_to_num.items():
                cleaned = cleaned.str.replace(word, num, case=False)
        
        return cleaned
    
    def get_cleaning_summary(self) -> str:
        """Generate a human-readable summary of cleaning operations."""
        stats = self.cleaning_stats
        
        summary = []
        summary.append(f"Rows: {stats['original_rows']} → {stats['final_rows']}")
        
        if stats['empty_rows_removed'] > 0:
            summary.append(f"Removed {stats['empty_rows_removed']} empty rows")
            
        if stats['duplicates_removed'] > 0:
            summary.append(f"Removed {stats['duplicates_removed']} duplicate rows")
            
        if stats['dates_normalized'] > 0:
            summary.append(f"Normalized {stats['dates_normalized']} date values")
            
        if stats['numeric_fields_cleaned'] > 0:
            summary.append(f"Cleaned {stats['numeric_fields_cleaned']} numeric columns")
            
        if stats['errors']:
            summary.append(f"⚠️ {len(stats['errors'])} warnings")
        
        return " | ".join(summary) if summary else "No cleaning needed"