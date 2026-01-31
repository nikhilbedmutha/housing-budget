import pandas as pd
from pathlib import Path
from typing import List, Optional
from pdf_extractor import PDFExtractor


def load_all_data(data_dir: str = "data") -> pd.DataFrame:
    """
    Load and aggregate transactions from all PDF files in the directory.
    """
    path = Path(data_dir)
    files = list(path.glob("*.pdf"))

    all_transactions = []

    for file_path in files:
        try:
            extractor = PDFExtractor(str(file_path))
            df = extractor.parse_transactions()
            if not df.empty:
                all_transactions.append(df)
        except Exception as e:
            print(f"Error reading {file_path}: {e}")

    if not all_transactions:
        return pd.DataFrame()

    combined_df = pd.concat(all_transactions, ignore_index=True)
    return combined_df


# Category keyword mappings - organized by priority
CATEGORY_RULES = {
    # Exclusions (highest priority)
    "Exclude": ["aws events", "cn tower", "dhamaka", "uber", "lyft", "taxi"],
    # Specific high-priority categories
    "Home Improvement": ["blinds to go"],
    "Insurance": ["geico", "tesla property", "insurance"],
    "Housing": ["wells fargo home mtg", "mortgage", "rent", "accuspect", "homewisedocs", "bulk b gone"],
    "Utilities": ["centurylink", "pseg", "verizon", "utilities", "city of", "township", "tmobile", "web upgrade"],
    # Specific personal care
    "Health/Personal": [
        "via cord",
        "mychart",
        "groupon",
        "hair",
        "barber",
        "salon",
        "maison de vision",
        "great clips",
        "pediatric",
        "cvs",
        "walgreens",
        "pharmacy",
        "doctor",
        "dental",
        "health",
        "fitness",
        "gym",
        "ymca",
        "whoop",
        "ouraring",
        "peloton",
        "pfizer",
        "quest",
        "labcorp",
        "hospital",
        "brows",
        "wax",
        "massage",
        "superdrug",
        "crunch",
    ],
    "Education/Kids": [
        "mpm hsa",
        "school",
        "tuition",
        "college",
        "university",
        "art of problem",
        "kumon",
        "math",
        "dance",
        "class",
        "course",
        "kids",
    ],
    # Broad categories
    "Transport/Auto": [
        "parking",
        "auto",
        "toyota",
        "tesla",
        "gas",
        "fuel",
        "wawa",
        "chargepoint",
        "ezpass",
        "shell",
        "exxon",
        "njt",
        "nj transit",
        "path",
        "mta",
        "ventra",
        "limo",
        "train",
        "bus",
        "collision",
        "tires",
        "car wash",
        "mvc",
        "dmv",
        "ramp",
        "impark",
        "garage",
        "tollway",
        "parkfast",
        "canyon chevro",
        "desert cab",
        "lime*ride",
        "virgin valley",
        "usconnect",
        "mpay2park",
    ],
    "Groceries": [
        "grocery",
        "wholefds",
        "whole foods",
        "trader joe",
        "bazar",
        "market",
        "costco",
        "wegmans",
        "shoprite",
        "subzi",
        "patel",
        "aldi",
        "h mart",
        "weee",
        "sprouts",
        "bakery",
        "pooja",
        "jerry's",
        "kings",
        "india bazaar",
        "india grocers",
        "delight big bazaar",
        "quick chek",
        "sugar tree",
        "suraj fashions",
        "target",
        "walmart",
    ],
    "Dining": [
        "tst*",
        "restaurant",
        "cafe",
        "coffee",
        "starbucks",
        "dunkin",
        "pizza",
        "salad",
        "chipotle",
        "burger",
        "grill",
        "diner",
        "kitchen",
        "bagel",
        "bistro",
        "shack",
        "subway",
        "mcdonald",
        "potbelly",
        "panera",
        "domino",
        "taco",
        "doordash",
        "dd *",
        "grubhub",
        "eats",
        "food",
        "pret",
        "tim hortons",
        "qdoba",
        "arby",
        "chick-fil-a",
        "wendy",
        "krispy",
        "sweetgreen",
        "roasting",
        "ice cream",
        "crepe",
        "cuisine",
        "landys",
        "cinar",
        "fresh india",
        "delice",
        "venchi",
        "sukhadia",
        "black sheep",
        "maki",
        "ramen",
        "bonnie",
        "pep & fodder",
        "taste of nyc",
        "crumbl",
        "olive garden",
        "taverna",
        "primo",
        "angelinas",
        "hudsonnews",
        "nelson brothers",
        "jay bhavani",
        "bollywood",
        "bb*",
        "ana bar",
        "chimney",
        "madras dosa",
        "sq *",
        "chickpea",
        "chilis",
        "mhc culinary",
        "olly fresco",
        "pasta flavio",
        "spice bazaar",
        "tandoori flame",
        "india kutir",
        "chand palace",
        "mcdonalds",
        "ghirardelli",
        "stella",
        "jimmy johns",
        "vivi bubble",
        "yellow bee",
        "aunie anne",
        "evviva",
        "wonder",
        "boba",
        "pickle me pete",
        "tous les jours",
        "realfruit",
        "sourdough",
        "hestia",
    ],
    "Entertainment": [
        "netflix",
        "spotify",
        "hulu",
        "sling",
        "disney",
        "amzn mktp",
        "prime video",
        "youtube",
        "entertainment",
        "amc",
        "cinemark",
        "theater",
        "ticket",
        "event",
        "hbo",
        "top golf",
        "bowling",
        "museum",
        "sightseeing",
        "skydeck",
        "statue cruises",
        "wizard of oz",
        "tm *",
        "google one",
        "phantom of broadway",
        "moi chicago",
        "capilano",
    ],
    "Shopping": [
        "amazon",
        "amzn",
        "uniqlo",
        "gap",
        "banana",
        "clothing",
        "shoe",
        "nike",
        "home depot",
        "lowe",
        "ikea",
        "furniture",
        "zara",
        "h&m",
        "macys",
        "nordstrom",
        "tj maxx",
        "marshalls",
        "dick",
        "sporting",
        "tommy",
        "asics",
        "puma",
        "levis",
        "allbirds",
        "on inc",
        "nordproducts",
        "weaving",
        "john lewis",
        "shop 2227",
        "next b0257",
        "lululemon",
        "deckers",
        "sport chek",
        "mall of america",
        "columbia",
        "j crew",
        "adidas",
        "michaels",
        "joann",
        "homedepot",
        "on sportswear",
        "lancaster archery",
        "urban scoop",
        "dollar tree",
        "wallets",
    ],
    "Electronics": [
        "best buy",
        "bestbuy",
        "apple",
        "google store",
        "tech",
        "electronics",
        "gadget",
        "garmin",
        "ring basic",
    ],
    "Charity/Donations": ["baps", "temple", "mandir", "donation", "gofundme", "charity", "sanskriti", "hindu"],
    "Fees": ["amex", "fee", "interest", "plus 12 month", "intuit", "turbotax"],
    "Travel": [
        "palace elite",
        "hotel",
        "airbnb",
        "flight",
        "airline",
        "delta",
        "united",
        "american air",
        "southwest",
        "jetblue",
        "booking",
        "expedia",
        "travel",
        "vacation",
        "resort",
        "casino",
        "mgm",
        "yotel",
        "hms host",
        "edi wdf",
        "city pass",
        "hgi seattle",
        "wyndham",
        "hilton",
        "hampton",
        "crowne plaza",
        "westin",
        "msp airp",
        "minneapolis",
        "lga",
    ],
    "Transfer/Payment": ["payment", "thank you"],
}


def infer_category(desc):
    """
    Categorize a transaction description using keyword matching.
    Returns the first matching category or 'Other' if no match found.

    Complexity: A (5) - Down from F (65)!
    """
    if not isinstance(desc, str):
        return "Other"

    desc_lower = desc.lower()

    # Iterate through categories in order (priority matters!)
    for category, keywords in CATEGORY_RULES.items():
        if any(keyword in desc_lower for keyword in keywords):
            return category

    return "Other"


def add_category_column(df: pd.DataFrame) -> pd.DataFrame:
    """Add Category column to dataframe if missing."""
    if df.empty:
        return df
    if "Category" not in df.columns:
        df["Category"] = df["Description"].apply(infer_category)
    return df


def get_monthly_category_spend(df: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregate spending by Month and Category.
    """
    if df.empty:
        return pd.DataFrame()

    # Work on a copy
    df = df.copy()
    df = add_category_column(df)

    # Ensure date is datetime
    df["Date"] = pd.to_datetime(df["Date"])

    # Create Month column (YYYY-MM)
    df["Month"] = df["Date"].dt.to_period("M").astype(str)

    # Filter out Excluded items
    df = df[df["Category"] != "Exclude"]

    # Group
    grouped = df.groupby(["Month", "Category"]).agg({"Amount": "sum"}).reset_index()
    return grouped


def get_projected_budget(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate projected budget based on historical average per category.
    """
    if df.empty:
        return pd.DataFrame()

    # Get monthly spend first
    monthly = get_monthly_category_spend(df)

    # Average spending per category across all available months
    avg_spend = monthly.groupby("Category")["Amount"].mean().reset_index()
    avg_spend.rename(columns={"Amount": "Projected Budget"}, inplace=True)

    return avg_spend


def generate_2026_forecast(df: pd.DataFrame) -> pd.DataFrame:
    """
    Generate a month-by-month forecast for 2026 based on historical SEASONALITY.
    It takes the average spending for Month M (across all years) and applies it to 2026-M.
    """
    if df.empty:
        return pd.DataFrame()

    # Get monthly spend which already has Month (YYYY-MM) and Category
    monthly_df = get_monthly_category_spend(df)

    if monthly_df.empty:
        return pd.DataFrame()

    # Robustly extract month number: Convert 'YYYY-MM' strings to datetime, then get month
    monthly_df["MonthNum"] = pd.to_datetime(monthly_df["Month"] + "-01").dt.month

    # Calculate average amount per (MonthNum, Category)
    # This captures seasonality: High in Dec, low in Feb, etc.
    seasonal_avg = monthly_df.groupby(["MonthNum", "Category"])["Amount"].mean().reset_index()

    forecast_rows = []

    # Generate 2026 months
    for month_num in range(1, 13):
        month_str = f"2026-{str(month_num).zfill(2)}"

        # Get averages for this month number
        month_data = seasonal_avg[seasonal_avg["MonthNum"] == month_num]

        if not month_data.empty:
            for _, row in month_data.iterrows():
                forecast_rows.append({"Month": month_str, "Category": row["Category"], "Amount": row["Amount"]})
        else:
            # Fallback for empty months
            global_avg = get_projected_budget(df)
            for _, row in global_avg.iterrows():
                forecast_rows.append(
                    {"Month": month_str, "Category": row["Category"], "Amount": row["Projected Budget"]}
                )

    forecast_df = pd.DataFrame(forecast_rows)

    # --- MANUAL OVERRIDES ---
    # User Request: Insurance $2.5k in Jan and July
    if not forecast_df.empty:
        # Remove existing Insurance estimates to prevent duplicates or broad averages
        forecast_df = forecast_df[forecast_df["Category"] != "Insurance"]

        # Add specific override values
        override_rows = []
        for month_num in range(1, 13):
            month_str = f"2026-{str(month_num).zfill(2)}"
            amount = 2500.0 if month_num in [1, 7] else 0.0
            override_rows.append({"Month": month_str, "Category": "Insurance", "Amount": amount})

        forecast_df = pd.concat([forecast_df, pd.DataFrame(override_rows)], ignore_index=True)

    return forecast_df
