# File Import & Header Unification Tester

## 🎯 What This App Tests

This Streamlit interface lets you test the file import functionality we built:

- **File Import**: Upload CSV/XLSX files and see automatic detection
- **Sheet Discovery**: View all sheets in Excel files  
- **Header Mapping**: See how column headers get unified using fuzzy matching
- **Manual Overrides**: Test exact header mappings
- **Column Filtering**: Include/exclude specific columns
- **Data Merging**: Combine all files into one clean dataset
- **Export**: Download results as CSV or Excel

## 🚀 How to Run

### Prerequisites
```powershell
# Make sure you're in the right environment
cd c:\myenv\exapp\my-python-app
conda activate myenv  # or .\.venv\Scripts\Activate.ps1 if using venv
```

### Install Dependencies
```powershell
pip install streamlit pandas openpyxl rapidfuzz
```

### Start the App
```powershell
# From project root
streamlit run src\ui\streamlit_app.py

# Or from ui directory  
cd src\ui
streamlit run streamlit_app.py
```

The app will open automatically in your browser at `http://localhost:8501`

## 📋 How to Test

1. **Upload Files**: Use the file uploader to select CSV/XLSX files
   - You can use the sample files from `data/` folder
   - Or upload your own test files

2. **Configure Settings** (sidebar):
   - **Canonical Columns**: Set your target column names
   - **Manual Mappings**: Add exact header mappings in JSON format
   - **Column Filtering**: Include/exclude specific columns

3. **Preview Mappings**: See how headers will be mapped before merging

4. **Merge**: Click "Merge All Files" to combine everything

5. **Download**: Export results as CSV or Excel

## 🧪 Test Scenarios

### Scenario 1: Basic Header Unification
Upload files with similar but different headers:
- `Sale Date` vs `Date` vs `date`
- `Territory` vs `Region` vs `area`
- `Sales Person` vs `salesperson` vs `Rep Name`

### Scenario 2: Manual Override
Use manual mappings to force specific header matches:
```json
{
  "Territory": "region",
  "Item": "product_name", 
  "Amount": "total"
}
```

### Scenario 3: Column Filtering
Test include/exclude functionality:
- Include only: `date,region,total`
- Exclude: `Employee ID,Department,Internal Notes`

### Scenario 4: Mixed File Types
Upload both CSV and Excel files with multiple sheets to test:
- Sheet detection
- Cross-format merging
- Source tracking

## 📊 Sample Data

The app includes sample data in `data/`:
- `sales_week1.csv` - Standard column names
- `sales_week2.csv` - Different column names 
- `sales_data.xlsx` - Excel with 2 sheets (Sales + Employees)

## 🔧 Features Tested

✅ **FileImporter Class**
- Multi-file support (CSV/XLSX)
- Sheet detection
- Error handling

✅ **HeaderMapper Class**  
- Fuzzy matching (rapidfuzz)
- Manual overrides
- Configurable threshold

✅ **ColumnSelector Class**
- Include filtering
- Exclude filtering  
- Both combined

✅ **load_and_unify Function**
- End-to-end pipeline
- Metadata tracking
- Data concatenation

## 🎁 Next Steps

After testing this interface, you can:

1. **Build Data Cleaning Module** - Handle duplicates, missing values, date parsing
2. **Add Chart Generation** - Automatic visualizations  
3. **Create Template Engine** - Fill Excel/Word templates
4. **Package as EXE** - Use PyInstaller for distribution

The input foundation is solid and ready for the next phase!

## 📝 Notes

- **Memory Usage**: Large files load entirely into memory
- **Error Handling**: Import errors are displayed in the UI
- **File Cleanup**: Uploaded files are stored temporarily in `data/uploads/`
- **Performance**: Fuzzy matching may be slower on files with many columns