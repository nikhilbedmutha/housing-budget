
import sys
import os
import pandas as pd
sys.path.append(os.path.join(os.getcwd(), 'src'))

from pdf_extractor import PDFExtractor

file_path = "data/December2025.pdf"

print(f"Attempting to parse: {file_path}")

try:
    extractor = PDFExtractor(file_path)
    df = extractor.parse_transactions()
    
    if not df.empty:
        print(f"SUCCESS. Found {len(df)} transactions.")
        print("Date Range:", df['Date'].min(), "to", df['Date'].max())
        print("\nSample Data:")
        print(df.head().to_string())
    else:
        print("WARNING: Parsed DataFrame is empty.")

        
except Exception as e:
    print(f"ERROR Parsing PDF: {e}")
    import traceback
    traceback.print_exc()
