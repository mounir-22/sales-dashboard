import os
from typing import List, Dict, Tuple, Optional
import pandas as pd
from rapidfuzz import process, fuzz

class FileImporter:
    """
    Read multiple CSV/XLSX files and return DataFrames keyed by (path, sheet)
    """
    SUPPORTED_EXT = {".csv", ".xlsx", ".xls"}

    def __init__(self, paths: List[str]):
        self.paths = paths

    @staticmethod
    def _is_supported(path: str) -> bool:
        return os.path.splitext(path)[1].lower() in FileImporter.SUPPORTED_EXT

    def discover_files(self) -> List[str]:
        return [p for p in self.paths if self._is_supported(p) and os.path.exists(p)]

    def list_sheets(self, path: str) -> List[str]:
        ext = os.path.splitext(path)[1].lower()
        if ext == ".csv":
            return ["__csv__"]
        # read sheet names using pandas
        try:
            xls = pd.ExcelFile(path, engine="openpyxl")
            return xls.sheet_names
        except Exception:
            return []

    def read(self, path: str, sheet: Optional[str] = None, **read_kwargs) -> pd.DataFrame:
        ext = os.path.splitext(path)[1].lower()
        if ext == ".csv":
            return pd.read_csv(path, **read_kwargs)
        else:
            if sheet is None:
                # default first sheet
                sheet = 0
            return pd.read_excel(path, sheet_name=sheet, engine="openpyxl", **read_kwargs)

    def read_all(self) -> Dict[Tuple[str,str], pd.DataFrame]:
        out: Dict[Tuple[str,str], pd.DataFrame] = {}
        for p in self.discover_files():
            sheets = self.list_sheets(p)
            for s in sheets:
                df = self.read(p, sheet=(None if s == "__csv__" else s))
                out[(p, s)] = df
        return out

class HeaderMapper:
    """
    Map similar headers to canonical names using fuzzy matching.
    Provide manual_map to force mappings.
    """
    def __init__(self, canonical: List[str], manual_map: Optional[Dict[str,str]] = None, threshold: int = 80):
        self.canonical = canonical
        self.manual_map = manual_map or {}
        self.threshold = threshold

    @staticmethod
    def _norm(name: str) -> str:
        if name is None:
            return ""
        return "".join(ch for ch in name.strip().lower() if ch.isalnum() or ch.isspace())

    def map_headers(self, columns: List[str]) -> Dict[str,str]:
        mapped: Dict[str,str] = {}
        for col in columns:
            if col in self.manual_map:
                mapped[col] = self.manual_map[col]
                continue
            
            # Try fuzzy matching against canonical names
            best_match = process.extractOne(
                col, self.canonical, 
                scorer=fuzz.WRatio, 
                score_cutoff=self.threshold
            )
            
            if best_match:
                best_canonical, score, _ = best_match
                mapped[col] = best_canonical
            else:
                mapped[col] = col  # keep original if no good match
        return mapped

    def apply(self, df: pd.DataFrame) -> pd.DataFrame:
        mapping = self.map_headers(list(df.columns))
        return df.rename(columns=mapping)

class ColumnSelector:
    """
    Include/exclude specific columns from DataFrame
    """
    def __init__(self, include: Optional[List[str]] = None, exclude: Optional[List[str]] = None):
        self.include = include
        self.exclude = exclude or []

    def apply(self, df: pd.DataFrame) -> pd.DataFrame:
        columns = list(df.columns)
        
        if self.include:
            # Only keep specified columns that exist
            columns = [col for col in self.include if col in columns]
        
        # Remove excluded columns
        columns = [col for col in columns if col not in self.exclude]
        
        return df[columns] if columns else pd.DataFrame()

# Example usage helper
def load_and_unify(paths: List[str], canonical_columns: List[str], 
                   manual_map: Optional[Dict[str,str]] = None,
                   include_columns: Optional[List[str]] = None,
                   exclude_columns: Optional[List[str]] = None) -> pd.DataFrame:
    """
    Load multiple files, unify headers, and optionally filter columns
    """
    importer = FileImporter(paths)
    all_tables = importer.read_all()
    mapper = HeaderMapper(canonical=canonical_columns, manual_map=manual_map or {})
    selector = ColumnSelector(include=include_columns, exclude=exclude_columns)
    
    unified: List[pd.DataFrame] = []
    for (path, sheet), df in all_tables.items():
        # Apply header mapping
        df = mapper.apply(df)
        # Apply column selection
        df = selector.apply(df)
        # Add metadata columns
        df['__source_file'] = os.path.basename(path)
        df['__sheet'] = sheet
        unified.append(df)
    
    if unified:
        return pd.concat(unified, ignore_index=True, sort=False)
    return pd.DataFrame()