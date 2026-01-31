import pandas as pd
from analysis import load_all_data, add_category_column

def inspect_other():
    df = load_all_data("data")
    if df.empty:
        print("No data found.")
        return

    df = add_category_column(df)
    
    # Filter for 'Other'
    other_df = df[df['Category'] == 'Other']
    
    if other_df.empty:
        print("No 'Other' transactions found!")
        return
        
    print(f"Total 'Other' transactions: {len(other_df)}")
    print(f"Total 'Other' amount: ${other_df['Amount'].sum():,.2f}\n")
    
    # Group by month to see distribution
    monthly_other = other_df.groupby(other_df['Date'].dt.to_period('M')).agg({'Amount': 'sum', 'Description': 'count'})
    print("--- 'Other' Expenses by Month ---")
    print(monthly_other)
    print("\n")
    
    # Group by description
    top_other = other_df.groupby('Description')['Amount'].sum().sort_values(ascending=False)
    
    print("--- Top 'Other' Expenses (All Time) ---")
    print(top_other.head(20))
    
    print("\n--- All Unique 'Other' Descriptions ---")
    for desc in sorted(other_df['Description'].unique()):
        print(f"- {desc}")

if __name__ == "__main__":
    inspect_other()
