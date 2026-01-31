import pandas as pd
from analysis import load_all_data, add_category_column

def inspect_entertainment():
    df = load_all_data("data")
    if df.empty:
        print("No data found.")
        return

    df = add_category_column(df)
    
    ent_df = df[df['Category'] == 'Entertainment']
    
    if ent_df.empty:
        print("No 'Entertainment' transactions found!")
        return
        
    print(f"Total 'Entertainment' transactions: {len(ent_df)}")
    print(f"Total 'Entertainment' amount: ${ent_df['Amount'].sum():,.2f}\n")
    
    # Group by description
    top_ent = ent_df.groupby('Description')['Amount'].sum().sort_values(ascending=False)
    
    print("--- Top 'Entertainment' Expenses ---")
    print(top_ent.head(20))
    
    print("\n--- All Unique 'Entertainment' Descriptions ---")
    for desc in sorted(ent_df['Description'].unique()):
        print(f"- {desc}")

if __name__ == "__main__":
    inspect_entertainment()
