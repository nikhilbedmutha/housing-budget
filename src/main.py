import sys
import pandas as pd
from pathlib import Path
from pdf_extractor import PDFExtractor
from model import BudgetAdvisor

def summarize_df(df: pd.DataFrame) -> str:
    """Create a string summary of the dataframe for the LLM."""
    if df.empty:
        return "No transactions found."
        
    total_spend = df['Amount'].sum()
    
    # Simple top merchants
    top_merchants = df.groupby('Description')['Amount'].sum().sort_values(ascending=False).head(5)
    
    summary = f"Total Spending: ${total_spend:.2f}\n\nTop Merchants:\n"
    for merchant, amount in top_merchants.items():
        summary += f"- {merchant}: ${amount:.2f}\n"
        
    summary += "\nRecent Transactions:\n"
    for _, row in df.sort_values('Date', ascending=False).head(10).iterrows():
        date_str = row['Date'].strftime('%Y-%m-%d') if pd.notnull(row.get('Date')) else "N/A"
        summary += f"- {date_str}: {row['Description']} (${row['Amount']:.2f}) [{row.get('Source', 'Unknown')}]\n"
        
    # Categorization hint (group by source)
    summary += "\nSpending by Source:\n"
    source_group = df.groupby('Source')['Amount'].sum()
    for source, amount in source_group.items():
        summary += f"- {source}: ${amount:.2f}\n"
        
    return summary

def main():
    # If arguments provided, use them, otherwise scan data/ directory
    if len(sys.argv) > 1:
        files = [Path(f) for f in sys.argv[1:]]
    else:
        data_dir = Path("data")
        files = list(data_dir.glob("*.pdf"))
        
    if not files:
        print("No PDF files found in data/ or provided as arguments.")
        sys.exit(1)
        
    print(f"Processing {len(files)} files...")
    
    all_transactions = []
    
    for file_path in files:
        print(f"Loading data from {file_path}...")
        try:
            extractor = PDFExtractor(str(file_path))
            df = extractor.parse_transactions()
            print(f"  Found {len(df)} transactions.")
            if not df.empty:
                all_transactions.append(df)
        except Exception as e:
            print(f"  Error processing {file_path}: {e}")
            
    if not all_transactions:
        print("No transactions extracted from any file.")
        sys.exit(1)
        
    combined_df = pd.concat(all_transactions, ignore_index=True)
    print(f"\nTotal transactions extracted: {len(combined_df)}")
            
    summary = summarize_df(combined_df)
    print("\n--- Spending Summary ---")
    print(summary)
    
    print("\nConnecting to Budget Advisor (Mistral)...")
    advisor = BudgetAdvisor()
    
    if advisor.check_connection():
        print("Generating advice...")
        advice = advisor.analyze_spending(summary)
        print("\n--- Advisor Recommendations ---")
        print(advice)
    else:
        print("Could not connect to Ollama. Is it running?")

if __name__ == "__main__":
    main()
