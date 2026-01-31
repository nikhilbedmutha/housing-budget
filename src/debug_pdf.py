from pypdf import PdfReader
import sys

def dump_text(path):
    reader = PdfReader(path)
    # Amex transactions usually start on page 2 or 3
    for i in range(1, 4): 
        if i < len(reader.pages):
            print(f"--- Page {i+1} ---")
            print(reader.pages[i].extract_text())

if __name__ == "__main__":
    if len(sys.argv) > 1:
        dump_text(sys.argv[1])
