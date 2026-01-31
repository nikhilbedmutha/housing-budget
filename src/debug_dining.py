import pandas as pd
from analysis import load_all_data, add_category_column

def inspect_dining():
    df = load_all_data("data")
    if df.empty:
        print("No data found.")
        return

    df = add_category_column(df)
    
    # Filter out Exclude just in case
    df = df[df['Category'] != 'Exclude']
    
    dining_df = df[df['Category'] == 'Dining']
    
    if dining_df.empty:
        print("No 'Dining' transactions found!")
        return
        
    print(f"Total 'Dining' transactions: {len(dining_df)}")
    print(f"Total 'Dining' amount: ${dining_df['Amount'].sum():,.2f}\n")
    
    # Group by description
    top_dining = dining_df.groupby('Description')['Amount'].sum().sort_values(ascending=False)
    
    print("--- Top 'Dining' Expenses ---")
    print(top_dining.head(20))
    
    print("\n--- All Unique 'Dining' Descriptions ---")
    for desc in sorted(dining_df['Description'].unique()):
        print(f"- {desc}")

if __name__ == "__main__":
    inspect_dining()
