# 🧪 Testing Guide: 5 Excel Files with Real-World Problems

## 📁 Files Created

Your app now has 5 Excel files in the `data/` folder that test different real-world challenges:

### **1. sales_team_north.xlsx**
- **Problem**: Currency symbols, consistent but formal headers
- **Headers**: `Sale Date`, `Territory`, `Rep Name`, `Item`, `Qty`, `Unit Price`, `Amount`
- **Challenges**: Dollar signs in price/amount columns, quantity as text

### **2. sales_team_south.xlsx** 
- **Problem**: Different header names, mixed date formats
- **Headers**: `Date`, `Area`, `Salesperson`, `Product Name`, `Quantity`, `Price`, `Total Revenue`
- **Challenges**: Various date formats (MM/DD/YYYY, MM-DD-YYYY, "Jan 9, 2025", YYYY/MM/DD)

### **3. online_sales.xlsx**
- **Problem**: Multiple sheets, duplicates, empty rows
- **Sheets**: "Transactions" + "Customers"
- **Headers**: `transaction_date`, `region`, `sales_rep`, `product_name`, `quantity`, `price`, `total`
- **Challenges**: Duplicate rows, empty rows, irrelevant customer data sheet

### **4. international_sales.xlsx**
- **Problem**: Different currencies, mixed data types
- **Headers**: `Sale_Date`, `Country`, `Agent`, `SKU`, `Units`, `Unit_Cost`, `Revenue`
- **Challenges**: Word quantities ("eight"), empty values, comma-separated numbers

### **5. partner_sales.xlsx**
- **Problem**: Completely different structure, missing calculations
- **Sheets**: "Partner_Transactions" + "Partner_Info"
- **Headers**: `Date of Transaction`, `Partner Region`, `Partner Rep`, `Product Code`, `Sold Quantity`, `Per Unit Price`, `Total Amount`
- **Challenges**: Missing totals, different naming convention

---

## 🎯 How to Test Each Problem with Your App

### **Step 1: Upload All Files**
```powershell
cd c:\myenv\exapp\my-python-app
streamlit run src\ui\streamlit_app.py
```

Upload all 5 Excel files to see:
- **Sheet detection**: 7 total sheets (some files have multiple sheets)
- **Header variety**: 20+ different column names for the same 7 concepts

### **Step 2: Configure Settings**

**Canonical Columns**:
```
date,region,salesperson,product_name,quantity,price,total
```

**Manual Mappings** (copy this JSON):
```json
{
  "Sale Date": "date",
  "Date": "date", 
  "transaction_date": "date",
  "Sale_Date": "date",
  "Date of Transaction": "date",
  "Territory": "region",
  "Area": "region",
  "Partner Region": "region",
  "Country": "region",
  "Rep Name": "salesperson",
  "Salesperson": "salesperson",
  "sales_rep": "salesperson",
  "Agent": "salesperson", 
  "Partner Rep": "salesperson",
  "Item": "product_name",
  "Product Name": "product_name",
  "product_name": "product_name",
  "SKU": "product_name",
  "Product Code": "product_name",
  "Qty": "quantity",
  "Quantity": "quantity",
  "quantity": "quantity",
  "Units": "quantity",
  "Sold Quantity": "quantity",
  "Unit Price": "price",
  "Price": "price",
  "price": "price",
  "Unit_Cost": "price",
  "Per Unit Price": "price",
  "Amount": "total",
  "Total Revenue": "total",
  "total": "total",
  "Revenue": "total",
  "Total Amount": "total"
}
```

**Exclude Columns**:
```
Customer ID,Name,Email,Phone,Partner ID,Manager,Commission Rate
```

### **Step 3: Preview Results**
Check the **Suggested Header Mappings** section to see:
- ✅ Green = Manual mapping applied
- 🔵 Blue = Fuzzy match found  
- 🟡 Yellow = No mapping (kept original)

### **Step 4: Merge and Analyze**
Click **Merge All Files** to see:
- **Total rows**: ~27 rows (some duplicates)
- **Source breakdown**: 7 different sheets
- **Unified columns**: All mapped to your canonical format

---

## 🔍 What Problems Each File Tests

### **Header Mapping Issues**
- **sales_team_north.xlsx**: Tests formal business headers ("Rep Name" vs "Salesperson")
- **sales_team_south.xlsx**: Tests casual headers ("Area" vs "Territory")  
- **online_sales.xlsx**: Tests technical headers ("transaction_date", "sales_rep")
- **international_sales.xlsx**: Tests abbreviated headers ("SKU", "Agent")
- **partner_sales.xlsx**: Tests verbose headers ("Date of Transaction")

### **Data Quality Issues**
- **Currency symbols**: `$1,250.50` needs cleaning
- **Date variety**: Multiple formats need parsing
- **Mixed types**: "eight" instead of 8, empty strings
- **Duplicates**: Exact duplicate rows
- **Missing values**: Empty totals that need calculation
- **Irrelevant sheets**: Customer and Partner info sheets

### **Real-World Scenarios**
- **Multi-team reports**: Each team uses different templates
- **International data**: Different naming conventions
- **System exports**: Technical field names
- **Manual entries**: Inconsistent formatting
- **Template evolution**: Old vs new report formats

---

## 🎉 Expected Results After Testing

When you successfully merge all 5 files, you should get:

**Unified DataFrame with**:
- **~25-27 rows** of sales data
- **9 columns**: date, region, salesperson, product_name, quantity, price, total, __source_file, __sheet
- **7 source files/sheets** tracked in __source_file column

**Source Breakdown**:
- sales_team_north.xlsx: 5 rows
- sales_team_south.xlsx: 5 rows  
- online_sales.xlsx (Transactions): 6 rows
- international_sales.xlsx: 5 rows
- partner_sales.xlsx (Partner_Transactions): 5 rows
- (Customer and Partner_Info sheets excluded)

**Data Quality Issues Found**:
- Duplicate online transaction
- Empty quantity/total fields
- Currency formatting
- Date inconsistencies

---

## 🚀 Next Steps After Testing

1. **Add Data Cleaning**: Clean currency, parse dates, handle duplicates
2. **Add Validation**: Flag suspicious data (missing totals, text quantities)
3. **Add Charts**: Show sales by region, top products, etc.
4. **Package as EXE**: Create standalone application

Your app successfully handles the messy reality of business data! 🎯