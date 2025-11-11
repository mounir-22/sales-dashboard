import os
import sys
import shutil
import tempfile
import json
from typing import List, Dict, Optional
import pandas as pd
import streamlit as st

# Add src to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from services.file_importer import FileImporter, HeaderMapper, ColumnSelector, load_and_unify
from services.data_cleaner import DataCleaner

UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

def save_uploaded_files(uploaded_files) -> List[str]:
    """Save Streamlit uploaded files to UPLOAD_DIR and return list of paths."""
    paths: List[str] = []
    # clean upload dir each run for predictability
    shutil.rmtree(UPLOAD_DIR, ignore_errors=True)
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    for f in uploaded_files:
        out_path = os.path.join(UPLOAD_DIR, f.name)
        with open(out_path, "wb") as out:
            out.write(f.getbuffer())
        paths.append(out_path)
    return paths

def parse_manual_map(text: str) -> Dict[str, str]:
    """Parse manual mapping from simple JSON or key=value lines."""
    if not text:
        return {}
    text = text.strip()
    # try JSON first
    try:
        data = json.loads(text)
        if isinstance(data, dict):
            return {str(k): str(v) for k, v in data.items()}
    except Exception:
        pass
    # fallback to key=value per line
    mapping: Dict[str, str] = {}
    for line in text.splitlines():
        if not line.strip() or "=" not in line:
            continue
        k, v = line.split("=", 1)
        mapping[k.strip()] = v.strip()
    return mapping

def main():
    st.set_page_config(page_title="Input Tester", layout="wide")
    st.title("Input / Header Unification Tester")

    uploaded = st.file_uploader("Upload CSV / XLSX files", accept_multiple_files=True, type=["csv", "xlsx", "xls"])
    if not uploaded:
        st.info("Upload some CSV/XLSX files to begin. (You can use sample files in data/.)")
        return

    paths = save_uploaded_files(uploaded)
    st.success(f"Saved {len(paths)} files to {UPLOAD_DIR}")

    importer = FileImporter(paths)
    files = importer.discover_files()
    st.write("Detected files:")
    for p in files:
        st.write("- ", os.path.basename(p))

    # show sheet discovery
    st.header("Sheet discovery & columns")
    file_sheet_cols = {}
    for p in files:
        sheets = importer.list_sheets(p)
        with st.expander(f"{os.path.basename(p)} — sheets: {sheets}"):
            for s in sheets:
                df = importer.read(p, sheet=(None if s == "__csv__" else s), nrows=0)
                cols = list(df.columns)
                st.write(f"Sheet: {s} — columns: {cols}")
                file_sheet_cols[(p, s)] = cols

    # canonical columns input
    st.sidebar.header("Canonical columns (comma separated)")
    default_canonical = ["date", "region", "salesperson", "product_name", "quantity", "price", "total"]
    canon_text = st.sidebar.text_area("Canonical", value=",".join(default_canonical), height=120)
    canonical_columns = [c.strip() for c in canon_text.split(",") if c.strip()]

    st.sidebar.header("Manual mappings (JSON or key=value lines)")
    manual_text = st.sidebar.text_area("Manual map", value="", height=120)
    manual_map = parse_manual_map(manual_text)

    st.sidebar.header("Include / Exclude (comma separated)")
    include_text = st.sidebar.text_input("Include columns", value="")
    exclude_text = st.sidebar.text_input("Exclude columns", value="")

    include_columns = [c.strip() for c in include_text.split(",") if c.strip()] if include_text else None
    exclude_columns = [c.strip() for c in exclude_text.split(",") if c.strip()] if exclude_text else None

    # Data cleaning options
    st.sidebar.header("Data Cleaning Options")
    remove_empty = st.sidebar.checkbox("Remove empty rows", value=True)
    remove_duplicates = st.sidebar.checkbox("Remove duplicates", value=True)
    clean_dates = st.sidebar.checkbox("Clean dates", value=True)
    clean_numbers = st.sidebar.checkbox("Clean numbers", value=True)

    # show suggested mappings per file
    st.header("Suggested header mappings (preview)")
    mapper = HeaderMapper(canonical=canonical_columns, manual_map=manual_map, threshold=80)
    preview_frames = []
    for (p, s), cols in file_sheet_cols.items():
        # create a tiny df for mapping preview
        mapping = mapper.map_headers(cols)
        st.subheader(f"{os.path.basename(p)} — {s}")
        dfmap = pd.DataFrame({"original": cols, "suggested": [mapping[c] for c in cols]})
        st.table(dfmap)
        preview_frames.append((p, s, mapping))

    # run merge button
    if st.button("Merge using these settings"):
        try:
            merged = load_and_unify(
                paths=paths,
                canonical_columns=canonical_columns,
                manual_map=manual_map,
                include_columns=include_columns,
                exclude_columns=exclude_columns
            )
            
            if merged.empty:
                st.error("No data found after merging")
                return
                
            st.success(f"Merged {len(merged)} rows from {len(paths)} files")
            
            # Apply data cleaning if any options are enabled
            if any([remove_empty, remove_duplicates, clean_dates, clean_numbers]):
                st.subheader("Data Cleaning Results")
                
                with st.spinner("Cleaning data..."):
                    cleaner = DataCleaner()
                    cleaned_merged, cleaning_stats = cleaner.clean_data(
                        merged,
                        remove_empty=remove_empty,
                        remove_duplicates=remove_duplicates,
                        clean_dates=clean_dates,
                        clean_numbers=clean_numbers
                    )
                
                # Show cleaning summary
                summary = cleaner.get_cleaning_summary()
                st.info(f"✨ Cleaning Summary: {summary}")
                
                # Show detailed cleaning stats
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Original Rows", cleaning_stats['original_rows'])
                with col2:
                    st.metric("Final Rows", cleaning_stats['final_rows'])
                with col3:
                    rows_changed = cleaning_stats['original_rows'] - cleaning_stats['final_rows']
                    st.metric("Rows Removed", rows_changed)
                
                # Show warnings if any
                if cleaning_stats['errors']:
                    with st.expander("⚠️ Cleaning Warnings", expanded=False):
                        for error in cleaning_stats['errors']:
                            st.warning(error)
                
                # Use cleaned data for display and download
                final_data = cleaned_merged
                
            else:
                st.info("No cleaning options selected - using raw merged data")
                final_data = merged
            
            # Show final results
            st.subheader("Final Data Preview")
            st.write(f"**Columns**: {list(final_data.columns)}")
            st.dataframe(final_data.head(200))

            # show basic stats
            st.subheader("Data Summary")
            if "__source_file" in final_data.columns:
                st.write("**Files source counts:**")
                st.write(final_data["__source_file"].value_counts())

            # download buttons
            st.subheader("Download Options")
            col1, col2 = st.columns(2)
            
            with col1:
                csv_bytes = final_data.to_csv(index=False).encode("utf-8")
                st.download_button("Download CSV", data=csv_bytes, file_name="merged_cleaned.csv", mime="text/csv")

            with col2:
                # Excel download
                towrite = pd.ExcelWriter(tempfile.NamedTemporaryFile(suffix=".xlsx", delete=False).name, engine="openpyxl")
                final_data.to_excel(towrite, index=False, sheet_name="Cleaned_Data")
                towrite.save()
                with open(towrite.path, "rb") as f:
                    st.download_button("Download Excel", data=f.read(), file_name="merged_cleaned.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
                    
        except Exception as e:
            st.error(f"Error during merge/cleaning: {e}")
            st.exception(e)

if __name__ == "__main__":
    main()