from pypdf import PdfReader
from pathlib import Path
import re
import pandas as pd
from typing import List, Dict, Any, Optional

class PDFExtractor:
    def __init__(self, file_path: str):
        self.file_path = Path(file_path)
        if not self.file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
            
    def extract_text(self) -> str:
        """Extract raw text from the PDF."""
        reader = PdfReader(self.file_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text

    def parse_header_date(self, text: str) -> Optional[str]:
        """Attempt to find statement year/date from header."""
        # Amex: "Closing Date 01/22/26"
        match = re.search(r'Closing Date\s+(\d{2}/\d{2}/\d{2})', text)
        if match:
            return match.group(1)
        return None

    def parse_amex(self, text: str) -> pd.DataFrame:
        """Parse American Express PDF format."""
        transactions = []
        lines = text.split('\n')
        
        current_trans = None
        
        # Date pattern: MM/DD/YY (e.g., 12/23/25)
        date_pattern = re.compile(r'^(\d{2}/\d{2}/\d{2})\s+(.*)')
        # Amount pattern: $1,234.56 or -$75.00, optionally with ⧫
        amount_pattern = re.compile(r'(-?\$[\d,]+\.\d{2})')
        
        for line in lines:
            line = line.strip()
            
            # Check for new transaction start
            date_match = date_pattern.match(line)
            if date_match:
                # If we were tracking a transaction but didn't find amount, save incomplete (or discard?)
                # Actually, Amex descriptions can be multi-line.
                # If we hit a new date, the previous one might be done (or missing amount).
                # But usually amount comes after description.
                if current_trans and 'Amount' not in current_trans:
                     # This happens if description has a date-like string or we missed the amount
                     # For now, let's assume previous one is done/broken
                     pass
                     
                date_str, desc = date_match.groups()
                current_trans = {
                    'Date': date_str,
                    'Description': desc,
                    'Source': 'Amex'
                }
                continue
                
            # If inside a transaction, look for amount or append description
            if current_trans and 'Amount' not in current_trans:
                amount_match = amount_pattern.search(line)
                if amount_match:
                    amount_str = amount_match.group(1).replace('$', '').replace(',', '')
                    try:
                        current_trans['Amount'] = float(amount_str)
                        # Append any text before amount to description? 
                        # Usually line is "$13.03" or "Something $13.03"
                        # For now, simple logic.
                        transactions.append(current_trans)
                        current_trans = None # Reset
                    except ValueError:
                        pass
                else:
                    # Append description line
                    # Ignore common noise lines
                    if "Continued on reverse" not in line and "Page" not in line:
                         current_trans['Description'] += " " + line
        
        df = pd.DataFrame(transactions)
        if not df.empty:
            df['Date'] = pd.to_datetime(df['Date'], format='%m/%d/%y', errors='coerce')
            
        return df

    def parse_transactions(self) -> pd.DataFrame:
        """
        Attempt to parse transactions from the extracted text.
        Dispatches to specific parsers based on content identifiers.
        """
        text = self.extract_text()
        
        # Detect Amex
        if "americanexpress.com" in text.lower() or "platinum card" in text.lower():
            return self.parse_amex(text)
            
        if "costco anywhere visa" in text.lower() or "citicards.com" in text.lower():
            return self.parse_citi(text)
            
        # Default / Chase Logic
        # Regex pattern looking for two dates followed by description and Amount
        # Example: Apr 18, 2025 Apr 20, 2025 SLING.COM $19.59
        transaction_pattern = re.compile(r'([A-Z][a-z]{2} \d{1,2}, \d{4})\s+([A-Z][a-z]{2} \d{1,2}, \d{4})\s+(.*?)\s+(-?\$?[\d,]+\.\d{2})')
        
        transactions = []
        for line in text.split('\n'):
            match = transaction_pattern.search(line)
            if match:
                trans_date, posted_date, desc, amount_str = match.groups()
                
                # Clean amount
                amount_str = amount_str.replace('$', '').replace(',', '')
                try:
                    amount = float(amount_str)
                    transactions.append({
                        'Date': trans_date,
                        'PostedDate': posted_date,
                        'Description': desc.strip(),
                        'Amount': amount,
                        'Source': 'Generic PDF'
                    })
                except ValueError:
                    continue
                    
        df = pd.DataFrame(transactions)
        
        if not df.empty:
            df['Date'] = pd.to_datetime(df['Date'], format='%b %d, %Y', errors='coerce')
        
        return df

    def parse_citi(self, text: str) -> pd.DataFrame:
        """Parse Citi Costco Visa format."""
        transactions = []
        lines = text.split('\n')
        
        # Regex for MM/DD
        date_pattern = re.compile(r'^(\d{2}/\d{2})$')
        # Regex for Amount ($123.45 or -$123.45)
        # Often has space like ' $378.48 '
        amount_pattern = re.compile(r'(-?\$[\d,]+\.\d{2})')
        
        # Extract Year from header "Billing Period: 11/15/25-12/12/25"
        year = "2025" # Default
        header_match = re.search(r'Billing Period:.*-(\d{2}/\d{2}/(\d{2}))', text)
        if header_match:
            year = "20" + header_match.group(2)
            
        current_date = None
        has_post_date = False
        current_desc = []
        
        for line in lines:
            line = line.strip()
            if not line: continue
            
            # 1. Check if Date
            if date_pattern.match(line):
                # If we were building a transaction but haven't finished (no amount),
                # and we hit a new date, it implies the previous one is done or broken.
                # However, in this format, we get SaleDate \n PostDate.
                if current_date and not has_post_date:
                    # Likely this is the Post Date
                    has_post_date = True
                    continue
                
                # Start new transaction
                current_date = line
                has_post_date = False
                current_desc = []
                continue
                
            # 2. Check if Amount (End of transaction)
            # Only if we have a date started
            if current_date and amount_pattern.search(line):
                # Ensure it's not a summary line like "Total fees... $0.00"
                if "Total" in line or "Balance" in line:
                    continue
                    
                match = amount_pattern.search(line)
                amount_str = match.group(1).replace('$', '').replace(',', '')
                try:
                    amount = float(amount_str)
                    
                    # If this is a Payment (negative amount usually, but in Citi "Payments" section comes separate?)
                    # In the dump: "AUTO-PMT ... -$415.09"
                    
                    # Construct full date
                    full_date = f"{current_date}/{year}" # e.g. 11/15/2025
                    
                    transactions.append({
                        'Date': full_date,
                        'Description': " ".join(current_desc),
                        'Amount': amount,
                        'Source': 'Citi Costco'
                    })
                    current_date = None # Reset
                    current_desc = []
                except ValueError:
                    pass
                continue
                
            # 3. Otherwise, append to description IF we have a date
            if current_date:
                # Ignore noise
                if "Page" in line or "www." in line: continue
                current_desc.append(line)
                
        df = pd.DataFrame(transactions)
        if not df.empty:
            df['Date'] = pd.to_datetime(df['Date'], format='%m/%d/%Y', errors='coerce')
            
        return df

    def parse_transactions(self) -> pd.DataFrame:
        """
        Attempt to parse transactions from the extracted text.
        Dispatches to specific parsers based on content identifiers.
        """
        text = self.extract_text()
        
        # Detect Amex
        if "americanexpress.com" in text.lower() or "platinum card" in text.lower():
            return self.parse_amex(text)
            
        # Detect Citi Costco
        if "costco anywhere visa" in text.lower() or "citicards.com" in text.lower():
            return self.parse_citi(text)
            
        # Default / Chase Logic
        # Regex pattern looking for two dates followed by description and Amount
        # Example: Apr 18, 2025 Apr 20, 2025 SLING.COM $19.59
        transaction_pattern = re.compile(r'([A-Z][a-z]{2} \d{1,2}, \d{4})\s+([A-Z][a-z]{2} \d{1,2}, \d{4})\s+(.*?)\s+(-?\$?[\d,]+\.\d{2})')
        
        transactions = []
        for line in text.split('\n'):
            match = transaction_pattern.search(line)
            if match:
                trans_date, posted_date, desc, amount_str = match.groups()
                
                # Clean amount
                amount_str = amount_str.replace('$', '').replace(',', '')
                try:
                    amount = float(amount_str)
                    transactions.append({
                        'Date': trans_date,
                        'PostedDate': posted_date,
                        'Description': desc.strip(),
                        'Amount': amount,
                        'Source': 'Generic PDF'
                    })
                except ValueError:
                    continue
                    
        df = pd.DataFrame(transactions)
        
        if not df.empty:
            df['Date'] = pd.to_datetime(df['Date'], format='%b %d, %Y', errors='coerce')
        
        return df
if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        extractor = PDFExtractor(sys.argv[1])
        print("Raw text sample:")
        print(extractor.extract_text()[:2000])
        df = extractor.parse_transactions()
        print(df.head())
        print(f"\nExtracted {len(df)} transactions.")
