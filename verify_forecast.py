
import sys
import os
sys.path.append(os.path.join(os.getcwd(), 'src'))

from src.analysis import load_all_data, generate_2026_forecast, add_category_column

df = load_all_data("data")
if not df.empty:
    df = add_category_column(df)
    forecast = generate_2026_forecast(df)
    total = forecast['Amount'].sum()
    print(f"TOTAL_FORECAST_2026: ${total:,.2f}")
else:
    print("No data found.")
