import pandas as pd
from pathlib import Path
from typing import Optional, List, Dict

def load_spending_data(file_path: str) -> pd.DataFrame:
    """
    Load spending data from a CSV file.
    
    Args:
        file_path: Path to the CSV file.
        
    Returns:
        pd.DataFrame: Loaded data with standardized columns.
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    
    # Simple CSV loader - can be expanded for Excel/other formats
    if path.suffix.lower() == '.csv':
        df = pd.read_csv(path)
    elif path.suffix.lower() in ['.xls', '.xlsx']:
        df = pd.read_excel(path)
    else:
        raise ValueError(f"Unsupported file format: {path.suffix}")
        
    # Basic cleaning
    # Ensure Date is datetime
    if 'Date' in df.columns:
        df['Date'] = pd.to_datetime(df['Date'])
        
    return df

def get_monthly_summary(df: pd.DataFrame) -> pd.DataFrame:
    """
    Group spending by Month and Category.
    """
    if 'Date' not in df.columns or 'Amount' not in df.columns:
        raise ValueError("Dataframe must contain 'Date' and 'Amount' columns")
    
    df['Month'] = df['Date'].dt.to_period('M')
    summary = df.group_by(['Month', 'Category']).agg({'Amount': 'sum'}).reset_index()
    return summary
