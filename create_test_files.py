import pandas as pd
import os

# Create data directory if it doesn't exist
data_dir = "data"
os.makedirs(data_dir, exist_ok=True)

# File 1: Sales Team North - Inconsistent headers and currency formatting
print("Creating File 1: Sales Team North...")

sales_north_data = [
    {"Sale Date": "2025-01-01", "Territory": "North", "Rep Name": "Alice Johnson", "Item": "Widget A", "Qty": "10", "Unit Price": "$1,250.50", "Amount": "$12,505.00"},
    {"Sale Date": "2025-01-02", "Territory": "North", "Rep Name": "Bob Smith", "Item": "Widget B", "Qty": "5", "Unit Price": "$2,100.25", "Amount": "$10,501.25"},
    {"Sale Date": "2025-01-03", "Territory": "North", "Rep Name": "Alice Johnson", "Item": "Widget C", "Qty": "8", "Unit Price": "$750.00", "Amount": "$6,000.00"},
    {"Sale Date": "2025-01-04", "Territory": "North", "Rep Name": "Charlie Brown", "Item": "Widget A", "Qty": "12", "Unit Price": "$1,250.50", "Amount": "$15,006.00"},
    {"Sale Date": "2025-01-05", "Territory": "North", "Rep Name": "Bob Smith", "Item": "Widget D", "Qty": "3", "Unit Price": "$3,200.75", "Amount": "$9,602.25"},
]

df_north = pd.DataFrame(sales_north_data)

with pd.ExcelWriter(f"{data_dir}/sales_team_north.xlsx", engine="openpyxl") as writer:
    df_north.to_excel(writer, sheet_name="Weekly Sales", index=False)

print("Created sales_team_north.xlsx")

# File 2: Sales Team South - Different header names, mixed date formats
print("Creating File 2: Sales Team South...")

sales_south_data = [
    {"Date": "01/06/2025", "Area": "South", "Salesperson": "Diana Prince", "Product Name": "Widget A", "Quantity": 15, "Price": 1250.5, "Total Revenue": 18757.5},
    {"Date": "01/07/2025", "Area": "South", "Salesperson": "Ethan Hunt", "Product Name": "Widget B", "Quantity": 7, "Price": 2100.25, "Total Revenue": 14701.75},
    {"Date": "01-08-2025", "Area": "South", "Salesperson": "Diana Prince", "Product Name": "Widget E", "Quantity": 20, "Price": 850.0, "Total Revenue": 17000.0},
    {"Date": "Jan 9, 2025", "Area": "South", "Salesperson": "Frank Castle", "Product Name": "Widget C", "Quantity": 6, "Price": 750.0, "Total Revenue": 4500.0},
    {"Date": "2025/01/10", "Area": "South", "Salesperson": "Ethan Hunt", "Product Name": "Widget F", "Quantity": 4, "Price": 4200.0, "Total Revenue": 16800.0},
]

df_south = pd.DataFrame(sales_south_data)

with pd.ExcelWriter(f"{data_dir}/sales_team_south.xlsx", engine="openpyxl") as writer:
    df_south.to_excel(writer, sheet_name="Sales Data", index=False)

print("Created sales_team_south.xlsx")

# File 3: Online Sales - Multiple sheets, empty rows, duplicates
print("Creating File 3: Online Sales...")

online_sales_data = [
    {"transaction_date": "2025-01-01", "region": "Online", "sales_rep": "Emma Stone", "product_name": "Widget A", "quantity": 25, "price": 1250.5, "total": 31262.5},
    {"transaction_date": "2025-01-02", "region": "Online", "sales_rep": "Emma Stone", "product_name": "Widget B", "quantity": 18, "price": 2100.25, "total": 37804.5},
    # Duplicate row
    {"transaction_date": "2025-01-02", "region": "Online", "sales_rep": "Emma Stone", "product_name": "Widget B", "quantity": 18, "price": 2100.25, "total": 37804.5},
    {"transaction_date": "2025-01-03", "region": "Online", "sales_rep": "John Doe", "product_name": "Widget G", "quantity": 30, "price": 125.0, "total": 3750.0},
    # Empty row (will be added as NaN)
    {"transaction_date": "", "region": "", "sales_rep": "", "product_name": "", "quantity": "", "price": "", "total": ""},
    {"transaction_date": "2025-01-04", "region": "Online", "sales_rep": "Jane Smith", "product_name": "Widget H", "quantity": 12, "price": 950.0, "total": 11400.0},
]

# Customer data sheet (irrelevant for sales analysis)
customer_data = [
    {"Customer ID": "C001", "Name": "ABC Corp", "Email": "contact@abc.com", "Phone": "555-1234"},
    {"Customer ID": "C002", "Name": "XYZ Ltd", "Email": "info@xyz.com", "Phone": "555-5678"},
    {"Customer ID": "C003", "Name": "Tech Solutions", "Email": "sales@tech.com", "Phone": "555-9012"},
]

df_online = pd.DataFrame(online_sales_data)
df_customers = pd.DataFrame(customer_data)

with pd.ExcelWriter(f"{data_dir}/online_sales.xlsx", engine="openpyxl") as writer:
    df_online.to_excel(writer, sheet_name="Transactions", index=False)
    df_customers.to_excel(writer, sheet_name="Customers", index=False)

print("Created online_sales.xlsx")

# File 4: International Sales - Different currency, mixed numeric types
print("Creating File 4: International Sales...")

intl_sales_data = [
    {"Sale_Date": "2025-01-01", "Country": "UK", "Agent": "George Wilson", "SKU": "Widget A", "Units": "22", "Unit_Cost": "1,050.75", "Revenue": "23,116.50"},
    {"Sale_Date": "2025-01-02", "Country": "Germany", "Agent": "Hans Mueller", "SKU": "Widget B", "Units": 15, "Unit_Cost": "1,890.50", "Revenue": "28,357.50"},
    {"Sale_Date": "2025-01-03", "Country": "UK", "Agent": "Sarah Connor", "SKU": "Widget C", "Units": "eight", "Unit_Cost": "675.25", "Revenue": "5,402.00"},
    {"Sale_Date": "2025-01-04", "Country": "France", "Agent": "Pierre Dubois", "SKU": "Widget D", "Units": 9, "Unit_Cost": "2,750.00", "Revenue": "24,750.00"},
    {"Sale_Date": "2025-01-05", "Country": "Germany", "Agent": "Hans Mueller", "SKU": "Widget E", "Units": "", "Unit_Cost": "825.50", "Revenue": ""},
]

df_intl = pd.DataFrame(intl_sales_data)

with pd.ExcelWriter(f"{data_dir}/international_sales.xlsx", engine="openpyxl") as writer:
    df_intl.to_excel(writer, sheet_name="Q1_Sales", index=False)

print("Created international_sales.xlsx")

# File 5: Partner Sales - Completely different structure, missing totals
print("Creating File 5: Partner Sales...")

partner_sales_data = [
    {"Date of Transaction": "2025-01-06", "Partner Region": "East", "Partner Rep": "Michael Scott", "Product Code": "WGT-A", "Sold Quantity": 14, "Per Unit Price": 1250.5, "Total Amount": ""},
    {"Date of Transaction": "2025-01-07", "Partner Region": "West", "Partner Rep": "Dwight Schrute", "Product Code": "WGT-B", "Sold Quantity": 11, "Per Unit Price": 2100.25, "Total Amount": 23102.75},
    {"Date of Transaction": "2025-01-08", "Partner Region": "East", "Partner Rep": "Jim Halpert", "Product Code": "WGT-C", "Sold Quantity": 19, "Per Unit Price": 750.0, "Total Amount": 14250.0},
    {"Date of Transaction": "2025-01-09", "Partner Region": "West", "Partner Rep": "Pam Beesly", "Product Code": "WGT-D", "Sold Quantity": 5, "Per Unit Price": 3200.75, "Total Amount": ""},
    {"Date of Transaction": "2025-01-10", "Partner Region": "East", "Partner Rep": "Stanley Hudson", "Product Code": "WGT-E", "Sold Quantity": 23, "Per Unit Price": 850.0, "Total Amount": 19550.0},
]

# Add partner info sheet
partner_info_data = [
    {"Partner ID": "P001", "Region": "East", "Manager": "Michael Scott", "Commission Rate": "5%"},
    {"Partner ID": "P002", "Region": "West", "Manager": "Dwight Schrute", "Commission Rate": "7%"},
    {"Partner ID": "P003", "Region": "East", "Manager": "Jim Halpert", "Commission Rate": "6%"},
]

df_partner_sales = pd.DataFrame(partner_sales_data)
df_partner_info = pd.DataFrame(partner_info_data)

with pd.ExcelWriter(f"{data_dir}/partner_sales.xlsx", engine="openpyxl") as writer:
    df_partner_sales.to_excel(writer, sheet_name="Partner_Transactions", index=False)
    df_partner_info.to_excel(writer, sheet_name="Partner_Info", index=False)

print("Created partner_sales.xlsx")

print("\nSuccessfully created 5 Excel test files:")
print("1. sales_team_north.xlsx - Currency formatting, consistent headers")
print("2. sales_team_south.xlsx - Mixed date formats, different header names")  
print("3. online_sales.xlsx - Multiple sheets, duplicates, empty rows")
print("4. international_sales.xlsx - Different currencies, mixed data types")
print("5. partner_sales.xlsx - Completely different structure, missing totals")

print("\nFiles saved to data/ folder")