import pandas as pd
import os
from openpyxl import load_workbook, Workbook
from openpyxl.utils.dataframe import dataframe_to_rows
from openpyxl.styles import Font, PatternFill

EXCEL_FILE = "Bedmutha Household monthly Budget.xlsx"

def export_month_to_excel(df: pd.DataFrame, month_str: str):
    """
    Exports the given DataFrame (for a specific month) to an Excel file.
    Creates a new sheet named after the month.
    """
    if df.empty:
        return f"No data to export for {month_str}"

    # Prepare Data
    # 1. Summary by Category
    summary = df.groupby('Category')['Amount'].sum().reset_index()
    summary = summary.sort_values(by='Amount', ascending=False)
    
    # 2. Transactions
    # Select specific columns
    cols = ['Date', 'Description', 'Category', 'Amount', 'Source']
    # Ensure columns exist
    cols = [c for c in cols if c in df.columns]
    
    # Only try to sort/export transactions if we have Date/Description
    has_details = 'Date' in df.columns and 'Description' in df.columns
    
    if has_details:
        transactions = df[cols].sort_values(by='Date')
    else:
        transactions = pd.DataFrame()

    # Load or Create Workbook
    if os.path.exists(EXCEL_FILE):
        try:
            wb = load_workbook(EXCEL_FILE)
        except Exception:
            wb = Workbook()
    else:
        wb = Workbook()
        # Remove default sheet if created new
        if 'Sheet' in wb.sheetnames:
            del wb['Sheet']

    # Create/Get Sheet
    sheet_name = month_str
    if sheet_name in wb.sheetnames:
        # Overwrite: delete and recreate
        del wb[sheet_name]
    
    ws = wb.create_sheet(sheet_name)
    
    # Styling
    bold_font = Font(bold=True)
    header_fill = PatternFill(start_color="D3D3D3", end_color="D3D3D3", fill_type="solid")

    # --- Write Summary Section ---
    ws['A1'] = f"Budget Summary - {month_str}"
    ws['A1'].font = Font(size=14, bold=True)
    
    ws['A3'] = "Category"
    ws['B3'] = "Amount"
    ws['A3'].font = bold_font
    ws['B3'].font = bold_font
    ws['A3'].fill = header_fill
    ws['B3'].fill = header_fill

    row_idx = 4
    for _, row in summary.iterrows():
        ws.cell(row=row_idx, column=1, value=row['Category'])
        ws.cell(row=row_idx, column=2, value=row['Amount'])
        ws.cell(row=row_idx, column=2).number_format = '$#,##0.00'
        row_idx += 1
        
    # Total
    ws.cell(row=row_idx, column=1, value="TOTAL")
    ws.cell(row=row_idx, column=1).font = bold_font
    ws.cell(row=row_idx, column=2, value=summary['Amount'].sum())
    ws.cell(row=row_idx, column=2).font = bold_font
    ws.cell(row=row_idx, column=2).number_format = '$#,##0.00'

    # --- Write Transactions Section ---
    if has_details and not transactions.empty:
        # Start separate from Summary (e.g., Column E)
        start_col = 5 # E
        ws.cell(row=1, column=start_col, value="Detailed Transactions")
        ws.cell(row=1, column=start_col).font = Font(size=14, bold=True)

        # Headers
        for c_idx, col_name in enumerate(cols, start=start_col):
            cell = ws.cell(row=3, column=c_idx, value=col_name)
            cell.font = bold_font
            cell.fill = header_fill

        # Data
        for r_idx, row in transactions.reset_index(drop=True).iterrows():
            excel_row = r_idx + 4
            for c_idx, col_name in enumerate(cols, start=start_col):
                val = row[col_name]
                # Format Date
                if col_name == 'Date':
                    # ensure it's datetime or string
                    val = str(val).split()[0] if hasattr(val, 'date') else val
                
                cell = ws.cell(row=excel_row, column=c_idx, value=val)
                
                if col_name == 'Amount':
                    cell.number_format = '$#,##0.00'

    try:
        wb.save(EXCEL_FILE)
        return f"Successfully exported {month_str} to '{EXCEL_FILE}'"
    except Exception as e:
        return f"Error saving Excel file: {e}"
