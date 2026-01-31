
import sys
import os
import pandas as pd
sys.path.append(os.path.join(os.getcwd(), 'src'))

from src.analysis import load_all_data
from pathlib import Path
from src.pdf_extractor import PDFExtractor

print("\n--- DIAGNOSING ALL FILES IN data/ ---")
data_dir = "data"
path = Path(data_dir)
files = list(path.glob("*.pdf"))

if not files:
    print("NO PDF FILES FOUND in data/")
else:
    print(f"Found {len(files)} PDF files.")
    
    total_tx = 0
    
    for file_path in files:
        print(f"\nProcessing: {file_path.name}")
        try:
            extractor = PDFExtractor(str(file_path))
            df = extractor.parse_transactions()
            if df.empty:
                print(f"  [WARNING] Result: EMPTY DataFrame (0 transactions)")
                # Print sample text to see why
                print("  [DEBUG] Header Text Sample:")
                print("  " + extractor.extract_text()[:300].replace('\n', ' '))
            else:
                print(f"  [OK] Result: {len(df)} transactions")
                print(f"  [INFO] Date Range: {df['Date'].min()} to {df['Date'].max()}")
                total_tx += len(df)
        except Exception as e:
             print(f"  [ERROR] Failed to parse: {e}")

    print("-" * 40)
    print(f"GRAND TOTAL TRANSACTIONS: {total_tx}")
