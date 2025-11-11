from flask import Flask
import glob
import os
from services.file_importer import load_and_unify

def create_app():
    app = Flask(__name__)

    # Initialize application components here
    # For example, register blueprints, configure settings, etc.

    return app

def demo_file_importer():
    """Demo the file importer functionality"""
    print("=== File Importer Demo ===")
    
    # Get sample files from data directory
    data_dir = os.path.join(os.path.dirname(__file__), "..", "data")
    sample_paths = glob.glob(os.path.join(data_dir, "*.csv")) + glob.glob(os.path.join(data_dir, "*.xlsx"))
    
    if not sample_paths:
        print("No sample files found in data directory")
        return
    
    print(f"Found files: {[os.path.basename(p) for p in sample_paths]}")
    
    # Define canonical column names for our sales data
    canonical_columns = [
        "date", "region", "salesperson", "product_name", 
        "quantity", "price", "total"
    ]
    
    # Manual mappings for specific cases
    manual_mappings = {
        "Sale Date": "date",
        "Date of Sale": "date",
        "Territory": "region",
        "Area": "region",
        "Sales Person": "salesperson",
        "Rep Name": "salesperson",
        "Item": "product_name",
        "Product": "product_name",
        "Qty": "quantity",
        "Qty Sold": "quantity",
        "Unit Price": "price",
        "Unit Cost": "price",
        "Amount": "total",
        "Total Revenue": "total"
    }
    
    try:
        # Load and unify all files
        merged_df = load_and_unify(
            paths=sample_paths,
            canonical_columns=canonical_columns,
            manual_map=manual_mappings
        )
        
        print(f"\n* Successfully merged {len(sample_paths)} files")
        print(f"* Total rows: {len(merged_df)}")
        print(f"* Columns: {list(merged_df.columns)}")
        
        # Show sample data
        print("\n--- Sample Data ---")
        print(merged_df.head())
        
        # Show file sources
        print("\n--- File Sources ---")
        print(merged_df['__source_file'].value_counts())
        
        return merged_df
        
    except Exception as e:
        print(f"Error during file import: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    # Run the demo first
    demo_result = demo_file_importer()
    
    # Then start Flask app if needed
    print("\n=== Starting Flask App ===")
    app = create_app()
    app.run(debug=True)