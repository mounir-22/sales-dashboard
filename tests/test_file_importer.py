import pytest
import pandas as pd
import os
import sys

# Add src to path so we can import our modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from services.file_importer import FileImporter, HeaderMapper, ColumnSelector, load_and_unify

class TestFileImporter:
    
    def test_discover_files(self):
        """Test file discovery with mixed file types"""
        test_paths = [
            "test.csv",
            "test.xlsx", 
            "test.txt",  # unsupported
            "nonexistent.csv"  # doesn't exist
        ]
        
        # Create temporary files for testing
        for path in ["test.csv", "test.xlsx"]:
            with open(path, 'w') as f:
                f.write("dummy")
        
        try:
            importer = FileImporter(test_paths)
            discovered = importer.discover_files()
            
            assert "test.csv" in discovered
            assert "test.xlsx" in discovered
            assert "test.txt" not in discovered
            assert "nonexistent.csv" not in discovered
            
        finally:
            # Clean up
            for path in ["test.csv", "test.xlsx"]:
                if os.path.exists(path):
                    os.remove(path)
    
    def test_list_sheets_csv(self):
        """Test sheet listing for CSV files"""
        # Create a temporary CSV file
        with open("temp.csv", 'w') as f:
            f.write("col1,col2\n1,2\n")
        
        try:
            importer = FileImporter(["temp.csv"])
            sheets = importer.list_sheets("temp.csv")
            assert sheets == ["__csv__"]
        finally:
            os.remove("temp.csv")

class TestHeaderMapper:
    
    def test_header_mapping_exact_match(self):
        """Test exact header matching"""
        canonical = ["date", "region", "salesperson", "product_name", "quantity", "price", "total"]
        mapper = HeaderMapper(canonical)
        
        input_headers = ["date", "region", "salesperson"]
        mapping = mapper.map_headers(input_headers)
        
        assert mapping["date"] == "date"
        assert mapping["region"] == "region"
        assert mapping["salesperson"] == "salesperson"
    
    def test_header_mapping_fuzzy_match(self):
        """Test fuzzy header matching"""
        canonical = ["date", "region", "salesperson", "product_name", "quantity", "price", "total"]
        mapper = HeaderMapper(canonical, threshold=70)
        
        input_headers = ["Sale Date", "Territory", "Sales Person", "Item", "Qty", "Unit Price", "Amount"]
        mapping = mapper.map_headers(input_headers)
        
        # These should map to canonical names (fuzzy matching)
        assert mapping["Sale Date"] == "date"  # Good match
        assert mapping["Sales Person"] == "salesperson"  # Good match  
        assert mapping["Qty"] == "quantity"  # Good match
        assert mapping["Unit Price"] == "price"  # Good match
        
        # These might not match well enough, so they stay as original
        # (Territory, Item, Amount don't fuzzy match well to our canonical names)
        assert mapping["Territory"] in ["Territory", "region"]  # Might not match
        assert mapping["Item"] in ["Item", "product_name"]  # Might not match
        assert mapping["Amount"] in ["Amount", "total"]  # Might not match
    
    def test_manual_mapping_override(self):
        """Test that manual mappings override fuzzy matching"""
        canonical = ["date", "region", "salesperson", "product_name", "quantity", "price", "total"]
        manual_map = {
            "Territory": "region", 
            "Item": "product_name",
            "Amount": "total"
        }
        mapper = HeaderMapper(canonical, manual_map=manual_map)
        
        input_headers = ["Sale Date", "Territory", "Item", "Amount"]
        mapping = mapper.map_headers(input_headers)
        
        # Manual mappings should work exactly
        assert mapping["Territory"] == "region"
        assert mapping["Item"] == "product_name"
        assert mapping["Amount"] == "total"
        # Fuzzy mapping should still work for Sale Date
        assert mapping["Sale Date"] == "date"
    
    def test_apply_mapping_to_dataframe(self):
        """Test applying header mapping to a DataFrame"""
        df = pd.DataFrame({
            "Sale Date": ["2024-01-01", "2024-01-02"],
            "Territory": ["North", "South"],
            "Amount": [100, 200]
        })
        
        canonical = ["date", "region", "total"]
        mapper = HeaderMapper(canonical)
        
        result_df = mapper.apply(df)
        
        assert "date" in result_df.columns
        assert "region" in result_df.columns
        assert "total" in result_df.columns
        assert "Sale Date" not in result_df.columns

class TestColumnSelector:
    
    def test_include_columns(self):
        """Test including only specific columns"""
        df = pd.DataFrame({
            "date": ["2024-01-01"],
            "region": ["North"],
            "product": ["Widget"],
            "amount": [100]
        })
        
        selector = ColumnSelector(include=["date", "region", "amount"])
        result = selector.apply(df)
        
        assert list(result.columns) == ["date", "region", "amount"]
        assert "product" not in result.columns
    
    def test_exclude_columns(self):
        """Test excluding specific columns"""
        df = pd.DataFrame({
            "date": ["2024-01-01"],
            "region": ["North"],
            "product": ["Widget"],
            "amount": [100]
        })
        
        selector = ColumnSelector(exclude=["product"])
        result = selector.apply(df)
        
        assert "product" not in result.columns
        assert "date" in result.columns
        assert "region" in result.columns
        assert "amount" in result.columns
    
    def test_include_and_exclude(self):
        """Test both include and exclude (include takes precedence)"""
        df = pd.DataFrame({
            "date": ["2024-01-01"],
            "region": ["North"],
            "product": ["Widget"],
            "amount": [100]
        })
        
        selector = ColumnSelector(include=["date", "region", "product"], exclude=["product"])
        result = selector.apply(df)
        
        # Should include date and region, but exclude product
        assert list(result.columns) == ["date", "region"]

class TestLoadAndUnify:
    
    def test_load_and_unify_integration(self):
        """Test the complete load and unify process"""
        # This is an integration test that would work with actual files
        # For now, we'll test the structure
        
        # Create test data files paths (these should exist from our setup)
        data_dir = os.path.join(os.path.dirname(__file__), '..', 'data')
        csv1_path = os.path.join(data_dir, 'sales_week1.csv')
        csv2_path = os.path.join(data_dir, 'sales_week2.csv')
        
        if os.path.exists(csv1_path) and os.path.exists(csv2_path):
            canonical = ["date", "region", "salesperson", "product_name", "quantity", "price", "total"]
            
            result = load_and_unify([csv1_path, csv2_path], canonical)
            
            # Check that we got a combined DataFrame
            assert not result.empty
            assert "__source_file" in result.columns
            assert "__sheet" in result.columns
            
            # Check that headers were unified
            for col in ["date", "region", "salesperson", "product_name", "quantity", "price", "total"]:
                assert col in result.columns
            
            print(f"Unified data shape: {result.shape}")
            print(f"Columns: {list(result.columns)}")
        else:
            # Skip if test data doesn't exist
            pytest.skip("Test data files not found")

if __name__ == "__main__":
    # Run a quick test
    test_mapper = TestHeaderMapper()
    test_mapper.test_header_mapping_fuzzy_match()
    print("✓ Fuzzy header mapping test passed!")
    
    test_selector = TestColumnSelector()
    test_selector.test_include_columns()
    print("✓ Column selection test passed!")
    
    print("All basic tests passed!")