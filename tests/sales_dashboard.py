"""
Sales Dashboard - Production-Ready Analytics Interface
Designed for CSV/XLSX files with sales data structure similar to the uploaded samples.
"""
import os
import sys
from typing import List, Dict, Optional, Tuple
import io
from datetime import datetime, timedelta
import calendar
import requests
import json

import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Add src to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

st.set_page_config(
    page_title="Sales Analytics Dashboard", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# Cache data loading for better performance
@st.cache_data
def load_and_clean_data(uploaded_files) -> pd.DataFrame:
    """Load and standardize multiple sales files."""
    all_data = []
    
    for file in uploaded_files:
        try:
            # Read file based on extension
            if file.name.lower().endswith('.csv'):
                df = pd.read_csv(file)
            else:
                df = pd.read_excel(file, engine='openpyxl')
            
            # Add source file for tracking
            df['__source_file'] = file.name
            all_data.append(df)
            
        except Exception as e:
            st.error(f"Error reading {file.name}: {str(e)}")
            continue
    
    if not all_data:
        return pd.DataFrame()
    
    # Combine all files
    combined = pd.concat(all_data, ignore_index=True)
    
    # Standardize column names using mapping
    column_mapping = {
        # Date variations
        'sale date': 'Date', 'order date': 'Date', 'transaction date': 'Date', 'date of sale': 'Date',
        # Product variations  
        'item': 'Product', 'item name': 'Product', 'product name': 'Product', 
        'product title': 'Product', 'product': 'Product',
        # Category variations
        'type': 'Category', 'category type': 'Category', 'group': 'Category',
        'product category': 'Category', 'category': 'Category',
        # Quantity variations
        'qty': 'Quantity', 'qnt': 'Quantity', 'units': 'Quantity', 
        'quantity sold': 'Quantity', 'number sold': 'Quantity',
        # Price variations
        'price': 'Unit_Cost', 'price each': 'Unit_Cost', 'unit price': 'Unit_Cost',
        'cost per unit': 'Unit_Cost', 'unit cost': 'Unit_Cost',
        # Salesperson variations
        'seller': 'Salesperson', 'sales agent': 'Salesperson', 'rep': 'Salesperson',
        'employee': 'Salesperson', 'salesperson': 'Salesperson',
        # Region variations
        'area': 'Region', 'territory': 'Region', 'zone': 'Region', 
        'region name': 'Region', 'region': 'Region',
        # Total variations
        'amount': 'Total', 'total amount': 'Total', 'total sale': 'Total',
        'total value': 'Total', 'total': 'Total'
    }
    
    # Apply column mapping
    new_columns = [column_mapping.get(col.lower(), col) for col in combined.columns]
    combined.columns = new_columns
    
    # Handle duplicate columns by adding suffix
    seen = {}
    final_columns = []
    for col in combined.columns:
        if col in seen:
            seen[col] += 1
            final_columns.append(f"{col}_{seen[col]}")
        else:
            seen[col] = 0
            final_columns.append(col)
    combined.columns = final_columns
    
    # Consolidate duplicate mapped columns (keep first non-null value)
    base_columns = ['Date', 'Product', 'Category', 'Quantity', 'Unit_Cost', 'Salesperson', 'Region', 'Total']
    for base_col in base_columns:
        duplicate_cols = [col for col in combined.columns if col.startswith(base_col)]
        if len(duplicate_cols) > 1:
            # Combine the columns, preferring non-null values
            combined[base_col] = combined[duplicate_cols].bfill(axis=1).iloc[:, 0]
            # Drop the duplicate columns
            cols_to_drop = [col for col in duplicate_cols if col != base_col]
            combined = combined.drop(columns=cols_to_drop, errors='ignore')
    
    # Clean and convert data types
    if 'Date' in combined.columns:
        combined['Date'] = pd.to_datetime(combined['Date'], errors='coerce')
    
    # Clean numeric columns
    for col in ['Quantity', 'Unit_Cost', 'Total']:
        if col in combined.columns:
            combined[col] = pd.to_numeric(
                combined[col].astype(str).str.replace(r'[^\d\.\-]', '', regex=True), 
                errors='coerce'
            ).fillna(0)
    
    # Calculate Total if missing but have Quantity and Unit_Cost
    if 'Total' in combined.columns and 'Quantity' in combined.columns and 'Unit_Cost' in combined.columns:
        mask = (combined['Total'] == 0) | pd.isna(combined['Total'])
        combined.loc[mask, 'Total'] = combined.loc[mask, 'Quantity'] * combined.loc[mask, 'Unit_Cost']
    
    # Add derived columns for analysis
    if 'Date' in combined.columns:
        combined['Year'] = combined['Date'].dt.year
        combined['Month'] = combined['Date'].dt.month
        combined['Quarter'] = combined['Date'].dt.quarter
        combined['Week'] = combined['Date'].dt.isocalendar().week
        combined['Weekday'] = combined['Date'].dt.day_name()
        combined['Month_Name'] = combined['Date'].dt.strftime('%B')
        combined['Year_Month'] = combined['Date'].dt.to_period('M').astype(str)
    
    return combined.dropna(subset=['Date'] if 'Date' in combined.columns else [])

def create_kpi_cards(df: pd.DataFrame, filtered_df: pd.DataFrame):
    """Create KPI cards showing key metrics."""
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_sales = filtered_df['Total'].sum() if 'Total' in filtered_df.columns else 0
        prev_total = df['Total'].sum() if 'Total' in df.columns else 0
        delta = total_sales - prev_total if prev_total > 0 else 0
        st.metric(
            "Total Sales", 
            f"${total_sales:,.2f}", 
            delta=f"${delta:,.2f}" if delta != 0 else None
        )
    
    with col2:
        total_qty = filtered_df['Quantity'].sum() if 'Quantity' in filtered_df.columns else 0
        avg_order = total_sales / len(filtered_df) if len(filtered_df) > 0 else 0
        st.metric("Total Units Sold", f"{int(total_qty):,}")
        st.metric("Avg Order Value", f"${avg_order:.2f}")
    
    with col3:
        unique_products = filtered_df['Product'].nunique() if 'Product' in filtered_df.columns else 0
        unique_customers = filtered_df['Salesperson'].nunique() if 'Salesperson' in filtered_df.columns else 0
        st.metric("Unique Products", f"{unique_products:,}")
        st.metric("Active Salespeople", f"{unique_customers:,}")
    
    with col4:
        if 'Region' in filtered_df.columns and not filtered_df.empty:
            top_region = filtered_df.groupby('Region')['Total'].sum().idxmax()
            top_region_sales = filtered_df.groupby('Region')['Total'].sum().max()
            st.metric("Top Region", top_region)
            st.metric("Top Region Sales", f"${top_region_sales:,.2f}")

def create_time_series_chart(df: pd.DataFrame):
    """Create sales over time chart."""
    if 'Date' not in df.columns or df.empty:
        st.info("Date column not found or data is empty")
        return
    
    # Group by month for cleaner visualization
    monthly_sales = df.groupby('Year_Month').agg({
        'Total': 'sum',
        'Quantity': 'sum'
    }).reset_index()
    
    # Create subplot with secondary y-axis
    fig = make_subplots(
        rows=1, cols=1,
        specs=[[{"secondary_y": True}]],
        subplot_titles=["Sales Trends Over Time"]
    )
    
    # Add sales line
    fig.add_trace(
        go.Scatter(
            x=monthly_sales['Year_Month'],
            y=monthly_sales['Total'],
            name="Sales ($)",
            line=dict(color="#1f77b4", width=3),
            mode="lines+markers"
        ),
        secondary_y=False
    )
    
    # Add quantity line
    fig.add_trace(
        go.Scatter(
            x=monthly_sales['Year_Month'],
            y=monthly_sales['Quantity'],
            name="Units Sold",
            line=dict(color="#ff7f0e", width=2),
            mode="lines+markers"
        ),
        secondary_y=True
    )
    
    fig.update_xaxes(title_text="Month")
    fig.update_yaxes(title_text="Sales ($)", secondary_y=False)
    fig.update_yaxes(title_text="Units Sold", secondary_y=True)
    
    fig.update_layout(
        height=400,
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    
    st.plotly_chart(fig, use_container_width=True)

def create_category_analysis(df: pd.DataFrame):
    """Create category performance charts."""
    if 'Category' not in df.columns or df.empty:
        st.info("Category column not found")
        return
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Category sales bar chart
        cat_sales = df.groupby('Category')['Total'].sum().sort_values(ascending=False)
        fig = px.bar(
            x=cat_sales.index,
            y=cat_sales.values,
            title="Sales by Category",
            labels={'x': 'Category', 'y': 'Total Sales ($)'}
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Category pie chart
        fig = px.pie(
            values=cat_sales.values,
            names=cat_sales.index,
            title="Category Distribution (%)"
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

def create_geographic_analysis(df: pd.DataFrame):
    """Create regional performance analysis."""
    if 'Region' not in df.columns or df.empty:
        st.info("Region column not found")
        return
    
    # Regional performance
    region_stats = df.groupby('Region').agg({
        'Total': ['sum', 'mean', 'count'],
        'Quantity': 'sum'
    }).round(2)
    
    region_stats.columns = ['Total_Sales', 'Avg_Sale', 'Num_Transactions', 'Total_Quantity']
    region_stats = region_stats.sort_values('Total_Sales', ascending=False).reset_index()
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Regional sales bar chart
        fig = px.bar(
            region_stats,
            x='Region',
            y='Total_Sales',
            title="Sales by Region",
            labels={'Total_Sales': 'Total Sales ($)'},
            color='Total_Sales',
            color_continuous_scale='Blues'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Regional performance table
        st.subheader("Regional Performance Summary")
        st.dataframe(
            region_stats,
            column_config={
                'Total_Sales': st.column_config.NumberColumn('Total Sales', format='$%.2f'),
                'Avg_Sale': st.column_config.NumberColumn('Avg Sale', format='$%.2f'),
                'Num_Transactions': st.column_config.NumberColumn('# Transactions'),
                'Total_Quantity': st.column_config.NumberColumn('Units Sold')
            },
            hide_index=True
        )

def create_product_analysis(df: pd.DataFrame):
    """Create product performance analysis."""
    if 'Product' not in df.columns or df.empty:
        st.info("Product column not found")
        return
    
    # Top products by sales
    top_products = df.groupby('Product').agg({
        'Total': 'sum',
        'Quantity': 'sum'
    }).sort_values('Total', ascending=False).head(10)
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Top products by revenue
        fig = px.bar(
            x=top_products.index,
            y=top_products['Total'],
            title="Top 10 Products by Revenue",
            labels={'x': 'Product', 'y': 'Total Sales ($)'}
        )
        fig.update_layout(height=400, xaxis_tickangle=-45)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Top products by quantity
        fig = px.bar(
            x=top_products.index,
            y=top_products['Quantity'],
            title="Top 10 Products by Units Sold",
            labels={'x': 'Product', 'y': 'Units Sold'},
            color=top_products['Quantity'],
            color_continuous_scale='Reds'
        )
        fig.update_layout(height=400, xaxis_tickangle=-45)
        st.plotly_chart(fig, use_container_width=True)

def create_salesperson_analysis(df: pd.DataFrame):
    """Create salesperson performance analysis."""
    if 'Salesperson' not in df.columns or df.empty:
        st.info("Salesperson column not found")
        return
    
    # Salesperson performance
    sales_performance = df.groupby('Salesperson').agg({
        'Total': ['sum', 'mean', 'count'],
        'Quantity': 'sum'
    }).round(2)
    
    sales_performance.columns = ['Total_Sales', 'Avg_Sale', 'Num_Sales', 'Total_Quantity']
    sales_performance = sales_performance.sort_values('Total_Sales', ascending=False).reset_index()
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Salesperson performance bar chart
        fig = px.bar(
            sales_performance,
            x='Salesperson',
            y='Total_Sales',
            title="Sales Performance by Representative",
            labels={'Total_Sales': 'Total Sales ($)'},
            color='Total_Sales',
            color_continuous_scale='Greens'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Performance leaderboard
        st.subheader("🏆 Sales Leaderboard")
        for i, row in sales_performance.head(5).iterrows():
            with st.container():
                st.write(f"**#{i+1} {row['Salesperson']}**")
                st.write(f"💰 ${row['Total_Sales']:,.2f}")
                st.write(f"📦 {int(row['Total_Quantity'])} units")
                st.write("---")

def generate_basic_report(df: pd.DataFrame) -> str:
    """Generate a basic sales report without AI."""
    
    if df.empty:
        return "No data available for report generation."
    
    report = []
    current_date = datetime.now().strftime('%B %d, %Y')
    
    # Header
    report.append("="*60)
    report.append("SALES PERFORMANCE REPORT")
    report.append(f"Generated on: {current_date}")
    report.append("="*60)
    report.append("")
    
    # Executive Summary
    report.append("EXECUTIVE SUMMARY")
    report.append("-" * 20)
    total_sales = df['Total'].sum()
    total_units = df['Quantity'].sum()
    unique_products = df['Product'].nunique()
    date_range = f"{df['Date'].min().strftime('%Y-%m-%d')} to {df['Date'].max().strftime('%Y-%m-%d')}"
    avg_order = df['Total'].mean()
    
    report.append(f"• Total Sales: ${total_sales:,.2f}")
    report.append(f"• Total Units Sold: {int(total_units):,}")
    report.append(f"• Average Order Value: ${avg_order:.2f}")
    report.append(f"• Unique Products: {unique_products:,}")
    report.append(f"• Analysis Period: {date_range}")
    report.append("")
    
    # Regional Performance
    if 'Region' in df.columns:
        report.append("REGIONAL PERFORMANCE")
        report.append("-" * 22)
        region_sales = df.groupby('Region')['Total'].sum().sort_values(ascending=False)
        for region, sales in region_sales.head().items():
            percentage = (sales / total_sales) * 100
            report.append(f"• {region}: ${sales:,.2f} ({percentage:.1f}%)")
        report.append("")
    
    # Top Products
    if 'Product' in df.columns:
        report.append("TOP PERFORMING PRODUCTS")
        report.append("-" * 26)
        product_sales = df.groupby('Product')['Total'].sum().sort_values(ascending=False)
        for i, (product, sales) in enumerate(product_sales.head().items(), 1):
            report.append(f"{i}. {product}: ${sales:,.2f}")
        report.append("")
    
    # Category Analysis
    if 'Category' in df.columns:
        report.append("CATEGORY BREAKDOWN")
        report.append("-" * 18)
        category_sales = df.groupby('Category')['Total'].sum().sort_values(ascending=False)
        for category, sales in category_sales.items():
            percentage = (sales / total_sales) * 100
            report.append(f"• {category}: ${sales:,.2f} ({percentage:.1f}%)")
        report.append("")
    
    # Sales Team Performance
    if 'Salesperson' in df.columns:
        report.append("SALES TEAM PERFORMANCE")
        report.append("-" * 24)
        sales_performance = df.groupby('Salesperson').agg({
            'Total': 'sum',
            'Quantity': 'sum'
        }).sort_values('Total', ascending=False)
        
        for salesperson, data in sales_performance.head().iterrows():
            report.append(f"• {salesperson}: ${data['Total']:,.2f} ({int(data['Quantity'])} units)")
        report.append("")
    
    # Monthly Trends
    if 'Year_Month' in df.columns:
        report.append("MONTHLY TRENDS")
        report.append("-" * 14)
        monthly_sales = df.groupby('Year_Month')['Total'].sum().sort_index()
        for month, sales in monthly_sales.tail(6).items():
            report.append(f"• {month}: ${sales:,.2f}")
        
        # Calculate growth
        if len(monthly_sales) > 1:
            latest = monthly_sales.iloc[-1]
            previous = monthly_sales.iloc[-2]
            growth = ((latest - previous) / previous) * 100
            trend = "📈 Growing" if growth > 0 else "📉 Declining"
            report.append(f"\nLatest Month Trend: {trend} ({growth:+.1f}%)")
        report.append("")
    
    # Footer
    report.append("="*60)
    report.append("Report generated by Sales Analytics Dashboard")
    report.append("="*60)
    
    return "\n".join(report)

def generate_ai_report(df: pd.DataFrame, api_key: str) -> str:
    """Generate automated sales report using Replicate API."""
    
    # Prepare data summary for the AI
    report_data = {}
    
    if not df.empty:
        # Basic metrics
        report_data['total_sales'] = float(df['Total'].sum())
        report_data['total_units'] = int(df['Quantity'].sum())
        report_data['unique_products'] = int(df['Product'].nunique())
        report_data['date_range'] = f"{df['Date'].min().strftime('%Y-%m-%d')} to {df['Date'].max().strftime('%Y-%m-%d')}"
        report_data['avg_order_value'] = float(df['Total'].mean())
        
        # Top performers
        if 'Region' in df.columns:
            region_sales = df.groupby('Region')['Total'].sum().sort_values(ascending=False)
            report_data['top_regions'] = region_sales.head(3).to_dict()
            report_data['worst_region'] = region_sales.tail(1).to_dict()
        
        if 'Product' in df.columns:
            product_sales = df.groupby('Product')['Total'].sum().sort_values(ascending=False)
            report_data['top_products'] = product_sales.head(5).to_dict()
        
        if 'Category' in df.columns:
            category_sales = df.groupby('Category')['Total'].sum().sort_values(ascending=False)
            report_data['category_performance'] = category_sales.to_dict()
        
        if 'Salesperson' in df.columns:
            sales_performance = df.groupby('Salesperson')['Total'].sum().sort_values(ascending=False)
            report_data['top_salespeople'] = sales_performance.head(3).to_dict()
            report_data['underperforming_sales'] = sales_performance.tail(2).to_dict()
        
        # Time-based analysis
        if 'Year_Month' in df.columns:
            monthly_trend = df.groupby('Year_Month')['Total'].sum().sort_index()
            if len(monthly_trend) > 1:
                latest_month = monthly_trend.iloc[-1]
                previous_month = monthly_trend.iloc[-2]
                growth_rate = ((latest_month - previous_month) / previous_month) * 100
                report_data['monthly_growth'] = float(growth_rate)
                report_data['monthly_trend'] = monthly_trend.tail(3).to_dict()
    
    # Create prompt for AI
    prompt = f"""Generate a comprehensive business sales report based on the following data:

Sales Data Summary:
- Total Sales: ${report_data.get('total_sales', 0):,.2f}
- Total Units Sold: {report_data.get('total_units', 0):,}
- Unique Products: {report_data.get('unique_products', 0)}
- Analysis Period: {report_data.get('date_range', 'N/A')}
- Average Order Value: ${report_data.get('avg_order_value', 0):,.2f}

Top Performing Regions: {report_data.get('top_regions', {})}
Underperforming Region: {report_data.get('worst_region', {})}

Top Products: {report_data.get('top_products', {})}
Category Performance: {report_data.get('category_performance', {})}

Top Salespeople: {report_data.get('top_salespeople', {})}
Underperforming Salespeople: {report_data.get('underperforming_sales', {})}

Monthly Growth Rate: {report_data.get('monthly_growth', 0):.1f}%
Recent Monthly Trends: {report_data.get('monthly_trend', {})}

Please create a professional business report that includes:
1. Executive Summary
2. Key Performance Metrics
3. Regional Analysis
4. Product Performance
5. Sales Team Performance  
6. Trends and Growth Analysis
7. Actionable Recommendations
8. Areas of Concern

Write in a professional, data-driven tone suitable for executive leadership. Include specific numbers and percentages. Format it as a complete business report."""
    
    try:
        # Call Replicate API
        headers = {
            "Authorization": f"Token {api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "version": "2c1608e18606fad2812020dc541930f2d0495ce32eee50074220b87300bc16e1",
            "input": {
                "prompt": prompt,
                "max_new_tokens": 2000,
                "temperature": 0.3,
                "top_p": 0.9,
                "top_k": 50,
                "stop_sequences": "<|end_of_text|>"
            }
        }
        
        response = requests.post(
            "https://api.replicate.com/v1/predictions",
            headers=headers,
            json=data,
            timeout=30
        )
        
        if response.status_code == 201:
            prediction = response.json()
            prediction_id = prediction["id"]
            
            # Poll for completion
            import time
            max_attempts = 60  # 5 minutes max
            attempt = 0
            
            while attempt < max_attempts:
                status_response = requests.get(
                    f"https://api.replicate.com/v1/predictions/{prediction_id}",
                    headers=headers,
                    timeout=10
                )
                
                if status_response.status_code == 200:
                    status_data = status_response.json()
                    
                    if status_data["status"] == "succeeded":
                        if status_data.get("output"):
                            return "".join(status_data["output"])
                        else:
                            return "Report generated but output was empty."
                    elif status_data["status"] == "failed":
                        return f"Error: AI model failed - {status_data.get('error', 'Unknown error')}"
                    elif status_data["status"] in ["starting", "processing"]:
                        time.sleep(5)
                        attempt += 1
                        continue
                else:
                    return f"Error checking status: {status_response.status_code} - {status_response.text}"
            
            return "Error: AI model took too long to respond. Please try again."
        else:
            return f"Error starting AI model: {response.status_code} - {response.text}"
            
    except Exception as e:
        return f"Error generating AI report: {str(e)}"

def generate_insights(df: pd.DataFrame):
    """Generate automated insights from the data."""
    insights = []
    
    if not df.empty:
        # Time-based insights
        if 'Date' in df.columns:
            latest_month = df['Year_Month'].max()
            latest_sales = df[df['Year_Month'] == latest_month]['Total'].sum()
            prev_month_sales = df[df['Year_Month'] < latest_month]['Total'].sum()
            
            if prev_month_sales > 0:
                growth = ((latest_sales - prev_month_sales) / prev_month_sales) * 100
                if growth > 10:
                    insights.append(f"📈 Sales grew by {growth:.1f}% in {latest_month}")
                elif growth < -10:
                    insights.append(f"📉 Sales declined by {abs(growth):.1f}% in {latest_month}")
        
        # Product insights
        if 'Product' in df.columns and 'Category' in df.columns:
            top_product = df.groupby('Product')['Total'].sum().idxmax()
            top_category = df.groupby('Category')['Total'].sum().idxmax()
            insights.append(f"🎯 Best performing product: {top_product}")
            insights.append(f"📊 Leading category: {top_category}")
        
        # Regional insights
        if 'Region' in df.columns:
            region_performance = df.groupby('Region')['Total'].sum()
            best_region = region_performance.idxmax()
            worst_region = region_performance.idxmin()
            insights.append(f"🌟 Strongest region: {best_region}")
            insights.append(f"⚠️ Focus needed: {worst_region}")
    
    return insights

def main():
    st.title("📊 Sales Analytics Dashboard")
    st.markdown("### Upload your sales data to get instant insights and analytics")
    
    # Sidebar for file upload and filters
    st.sidebar.header("📁 Data Upload")
    uploaded_files = st.sidebar.file_uploader(
        "Upload CSV/XLSX files",
        type=['csv', 'xlsx', 'xls'],
        accept_multiple_files=True,
        help="Upload one or more sales files. The app will automatically merge and standardize them."
    )
    
    if not uploaded_files:
        st.info("👆 Upload your sales files using the sidebar to begin analysis")
        st.markdown("""
        ### Expected file format:
        Your files should contain sales data with columns like:
        - **Date**: Transaction date
        - **Product**: Product name or item
        - **Category**: Product category  
        - **Quantity**: Units sold
        - **Unit_Cost**: Price per unit
        - **Salesperson**: Sales representative
        - **Region**: Geographic region
        - **Total**: Total sale amount
        
        *The app automatically handles different column name variations.*
        """)
        return
    
    # Load and process data
    with st.spinner("🔄 Loading and processing data..."):
        df = load_and_clean_data(uploaded_files)
    
    if df.empty:
        st.error("❌ No valid data found in uploaded files")
        return
    
    # Show data summary
    st.success(f"✅ Loaded {len(df):,} sales records from {len(uploaded_files)} file(s)")
    
    # Sidebar filters
    st.sidebar.header("🎛️ Filters")
    
    # Date filter
    if 'Date' in df.columns:
        date_range = st.sidebar.date_input(
            "Date Range",
            value=(df['Date'].min().date(), df['Date'].max().date()),
            min_value=df['Date'].min().date(),
            max_value=df['Date'].max().date()
        )
    
    # Other filters
    region_filter = st.sidebar.multiselect(
        "Region", 
        options=sorted(df['Region'].unique()) if 'Region' in df.columns else [],
        default=[]
    )
    
    category_filter = st.sidebar.multiselect(
        "Category",
        options=sorted(df['Category'].unique()) if 'Category' in df.columns else [],
        default=[]
    )
    
    salesperson_filter = st.sidebar.multiselect(
        "Salesperson",
        options=sorted(df['Salesperson'].unique()) if 'Salesperson' in df.columns else [],
        default=[]
    )
    
    # Apply filters
    filtered_df = df.copy()
    
    if 'Date' in df.columns and len(date_range) == 2:
        filtered_df = filtered_df[
            (filtered_df['Date'].dt.date >= date_range[0]) & 
            (filtered_df['Date'].dt.date <= date_range[1])
        ]
    
    if region_filter:
        filtered_df = filtered_df[filtered_df['Region'].isin(region_filter)]
    
    if category_filter:
        filtered_df = filtered_df[filtered_df['Category'].isin(category_filter)]
        
    if salesperson_filter:
        filtered_df = filtered_df[filtered_df['Salesperson'].isin(salesperson_filter)]
    
    # Main dashboard
    st.header("📈 Key Performance Indicators")
    create_kpi_cards(df, filtered_df)
    
    st.header("📊 Sales Trends")
    create_time_series_chart(filtered_df)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.header("🎯 Category Analysis")
        create_category_analysis(filtered_df)
    
    with col2:
        st.header("🌍 Geographic Analysis") 
        create_geographic_analysis(filtered_df)
    
    st.header("📦 Product Performance")
    create_product_analysis(filtered_df)
    
    st.header("👥 Sales Team Performance")
    create_salesperson_analysis(filtered_df)
    
    # Insights section
    st.header("💡 Automated Insights")
    insights = generate_insights(filtered_df)
    if insights:
        for insight in insights:
            st.info(insight)
    else:
        st.info("No specific insights available with current data/filters")
    
    # Data export
    st.header("📥 Export Data")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        # CSV download
        csv_data = filtered_df.to_csv(index=False)
        st.download_button(
            "📄 Download CSV",
            csv_data,
            file_name=f"sales_data_filtered_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )
    
    with col2:
        # Excel download
        if not filtered_df.empty:
            excel_buffer = io.BytesIO()
            with pd.ExcelWriter(excel_buffer, engine='openpyxl') as writer:
                filtered_df.to_excel(writer, sheet_name='Sales Data', index=False)
                
                # Add summary sheet
                summary_data = {
                    'Metric': ['Total Sales', 'Total Units', 'Unique Products', 'Date Range', 'Top Region', 'Top Salesperson'],
                    'Value': [
                        f"${filtered_df['Total'].sum():,.2f}",
                        f"{int(filtered_df['Quantity'].sum()):,}",
                        f"{filtered_df['Product'].nunique():,}",
                        f"{filtered_df['Date'].min().strftime('%Y-%m-%d')} to {filtered_df['Date'].max().strftime('%Y-%m-%d')}",
                        filtered_df.groupby('Region')['Total'].sum().idxmax() if 'Region' in filtered_df.columns else 'N/A',
                        filtered_df.groupby('Salesperson')['Total'].sum().idxmax() if 'Salesperson' in filtered_df.columns else 'N/A'
                    ]
                }
                summary_df = pd.DataFrame(summary_data)
                summary_df.to_excel(writer, sheet_name='Summary', index=False)
            
            excel_buffer.seek(0)
            st.download_button(
                "📊 Download Excel",
                excel_buffer.getvalue(),
                file_name=f"sales_data_filtered_{datetime.now().strftime('%Y%m%d')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
    
    with col3:
        # Summary report CSV
        if not filtered_df.empty:
            summary_data = {
                'Metric': ['Total Sales', 'Total Units', 'Unique Products', 'Date Range', 'Top Region', 'Top Salesperson'],
                'Value': [
                    f"${filtered_df['Total'].sum():,.2f}",
                    f"{int(filtered_df['Quantity'].sum()):,}",
                    f"{filtered_df['Product'].nunique():,}",
                    f"{filtered_df['Date'].min().strftime('%Y-%m-%d')} to {filtered_df['Date'].max().strftime('%Y-%m-%d')}",
                    filtered_df.groupby('Region')['Total'].sum().idxmax() if 'Region' in filtered_df.columns else 'N/A',
                    filtered_df.groupby('Salesperson')['Total'].sum().idxmax() if 'Salesperson' in filtered_df.columns else 'N/A'
                ]
            }
            summary_df = pd.DataFrame(summary_data)
            summary_csv = summary_df.to_csv(index=False)
            st.download_button(
                "📋 Summary CSV",
                summary_csv,
                file_name=f"sales_summary_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )
    
    with col4:
        # Raw data preview
        if st.button("📋 Preview Raw Data"):
            st.subheader("Filtered Data Preview")
            st.dataframe(
                filtered_df.head(100), 
                use_container_width=True,
                height=400
            )
    
    # AI Report Generation Section
    st.header("🤖 AI-Generated Reports")
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.markdown("Generate comprehensive business reports using AI analysis of your sales data.")
        st.info("💡 **Get your Replicate API token at:** https://replicate.com/account/api-tokens")
        
        # API key input (empty by default for security)
        api_key = st.text_input(
            "Replicate API Token (Optional)",
            value="",
            type="password",
            placeholder="Enter your Replicate API token here",
            help="Get your API token at https://replicate.com/account/api-tokens"
        )
    
    with col2:
        st.write("**Report Options:**")
        if api_key:
            generate_ai_report_btn = st.button("🤖 Generate AI Report", type="primary")
        generate_basic_report_btn = st.button("📊 Generate Basic Report", help="No API token required")
    
    # Handle AI Report Generation
    if 'generate_ai_report_btn' in locals() and generate_ai_report_btn and not filtered_df.empty and api_key:
        with st.spinner("🤖 AI is analyzing your sales data and generating report... This may take 1-2 minutes."):
            ai_report = generate_ai_report(filtered_df, api_key)
            
            if ai_report and not ai_report.startswith("Error"):
                st.success("✅ AI Report Generated Successfully!")
                
                # Display the report
                with st.expander("📄 View Generated AI Report", expanded=True):
                    st.markdown(ai_report)
                
                # Download button for the report
                report_filename = f"AI_Sales_Report_{datetime.now().strftime('%Y%m%d_%H%M')}.txt"
                st.download_button(
                    "📥 Download AI Report (TXT)",
                    ai_report,
                    file_name=report_filename,
                    mime="text/plain",
                    help="Download the AI-generated sales report as a text file"
                )
                
            else:
                st.error(f"❌ Failed to generate AI report")
                
                # Show specific error messages
                if "401" in ai_report or "Unauthorized" in ai_report:
                    st.error("🔑 **Authentication Error**: Invalid API token. Please check your Replicate API token.")
                    st.markdown("""
                    **To fix this:**
                    1. Go to https://replicate.com/account/api-tokens
                    2. Create a free account or sign in
                    3. Generate a new API token
                    4. Copy and paste it in the field above
                    """)
                elif "403" in ai_report or "forbidden" in ai_report.lower():
                    st.error("🚫 **Access Denied**: API token doesn't have permission or quota exceeded.")
                elif "429" in ai_report or "rate limit" in ai_report.lower():
                    st.error("⏰ **Rate Limit**: Too many requests. Please wait a moment and try again.")
                else:
                    st.error(f"🔧 **Technical Error**: {ai_report}")
    
    # Handle Basic Report Generation
    if generate_basic_report_btn and not filtered_df.empty:
        with st.spinner("📊 Generating basic sales report..."):
            basic_report = generate_basic_report(filtered_df)
            
            st.success("✅ Basic Report Generated Successfully!")
            
            # Display the report
            with st.expander("📄 View Generated Basic Report", expanded=True):
                st.text(basic_report)
            
            # Download button for the report
            report_filename = f"Sales_Report_{datetime.now().strftime('%Y%m%d_%H%M')}.txt"
            st.download_button(
                "📥 Download Basic Report (TXT)",
                basic_report,
                file_name=report_filename,
                mime="text/plain",
                help="Download the basic sales report as a text file"
            )
    
    # Handle empty data or missing API key
    if ('generate_ai_report_btn' in locals() and generate_ai_report_btn and filtered_df.empty) or (generate_basic_report_btn and filtered_df.empty):
        st.warning("⚠️ No data available to generate report. Please upload sales data first.")
    
    elif 'generate_ai_report_btn' in locals() and generate_ai_report_btn and not api_key:
        st.warning("⚠️ Please enter your Replicate API token to generate an AI report.")
        st.info("💡 **Alternatively, use the Basic Report option which doesn't require an API token.**")

if __name__ == "__main__":
    main()