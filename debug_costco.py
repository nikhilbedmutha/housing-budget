
import sys
import os
import pandas as pd
sys.path.append(os.path.join(os.getcwd(), 'src'))

from src.analysis import load_all_data, add_category_column

df = load_all_data("data")
if not df.empty:
    df = add_category_column(df)
    # Filter for Costco
    costco_tx = df[df['Description'].str.contains('costco', case=False, na=False)]
    
    if not costco_tx.empty:
        print(f"FOUND {len(costco_tx)} COSTCO TRANSACTIONS:")
        print("-" * 50)
        print(costco_tx[['Date', 'Description', 'Amount', 'Category']].to_string(index=False))
        print("-" * 50)
        print(f"Total Costco Spend: ${costco_tx['Amount'].sum():,.2f}")
    else:
        print("No Costco transactions found.")
else:
    print("No data found.")
