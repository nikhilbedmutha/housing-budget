import pandas as pd
import os
import shutil
from openpyxl import load_workbook

TEMPLATE_FILE = "data/Bedmutha Household monthly Budget.xlsx"
OUTPUT_FILE = "Bedmutha Household monthly Budget.xlsx"

# Mapping: Internal Category -> Template Row Name
CATEGORY_MAPPING = {
    "Housing": "Mortgage/Rent",
    "Utilities": "Utilities (Electric, Water, Gas)",
    "Groceries": "Groceries",
    "Dining": "Dining Out",
    "Entertainment": "Monthly Movie Night",
    "Transport/Auto": "Transportation / Gas",
    "Insurance": "Insurance (Home/Hazard)",
    "Education/Kids": "Daughter’s Activities",
    "Shopping": "miscellaneous ",
    "Other": "miscellaneous ",
    "Health/Personal": "miscellaneous ",
}


def export_month_to_excel(df: pd.DataFrame, month_str: str):
    """
    Exports the given DataFrame (Forecast) to an Excel file using the Data template.
    1. Loads template from data/
    2. Duplicates proper sheet
    3. Fills Budgeted column (Col B)
    """
    if df.empty:
        return f"No data to export for {month_str}"

    # 1. Prepare Output File
    # If output doesn't exist, copy from template first
    if not os.path.exists(OUTPUT_FILE):
        if os.path.exists(TEMPLATE_FILE):
            shutil.copy(TEMPLATE_FILE, OUTPUT_FILE)
        else:
            return "Error: Template file not found in data/ folder."

    # 2. Load Workbook
    try:
        wb = load_workbook(OUTPUT_FILE)
    except Exception as e:
        return f"Error loading workbook: {e}"

    # 3. Determine Template Sheet (try 'Feb26' or active)
    if "Feb26" in wb.sheetnames:
        source = wb["Feb26"]
    else:
        source = wb.active

    # 4. Create New Sheet
    # Format month_str (2026-03 -> Mar26 to match style?)
    # Input is usually '2026-03'. User template uses 'Feb26'.
    try:
        dt = pd.to_datetime(month_str + "-01")
        target_sheet_name = dt.strftime("%b%y")  # e.g. Mar26
    except BaseException:
        target_sheet_name = month_str

    if target_sheet_name in wb.sheetnames:
        # Delete existing to overwrite
        del wb[target_sheet_name]

    target_sheet = wb.copy_worksheet(source)
    target_sheet.title = target_sheet_name

    # 5. Build Row Index Map for the new sheet
    # Scan Column A to find where categories are
    row_map = {}  # 'Category Name' -> row_index
    for row in target_sheet.iter_rows(min_row=1, max_row=50, max_col=1):
        cell_val = row[0].value
        if cell_val:
            row_map[str(cell_val).strip()] = row[0].row

    # 6. Fill Data
    # df has ['Category', 'Amount']
    # Group by Category just in case
    summary = df.groupby("Category")["Amount"].sum()

    for cat, amount in summary.items():
        # Find mapped name
        target_name = CATEGORY_MAPPING.get(cat)

        # If mapped name exists in sheet, write it
        if target_name and target_name in row_map:
            r_idx = row_map[target_name]
            # Column B is 2
            target_sheet.cell(row=r_idx, column=2, value=amount)
            # Ensure currency format
            target_sheet.cell(row=r_idx, column=2).number_format = '"$"#,##0.00'

    # 7. Update Header Logic if needed (e.g. A1 title)
    # Template A2 says "Income (Total Monthly)" - maybe leave as is?

    try:
        wb.save(OUTPUT_FILE)
        return f"Successfully exported {month_str} to sheet '{target_sheet_name}' in '{OUTPUT_FILE}'"
    except Exception as e:
        return f"Error saving Excel file: {e}"
