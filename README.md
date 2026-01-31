# House Budgeting

House budgeting using local LLM and individual data - a privacy-focused application with Google OAuth authentication, automated transaction categorization, and AI-powered spending analysis.

## Features

- 🔐 **Secure Authentication**: Google OAuth with admin-controlled user access
- 📊 **Automated Categorization**: Smart transaction classification from PDF bank statements
- 📈 **2026 Forecast**: Seasonal spending projections based on historical patterns
- 📥 **Excel Export**: Download monthly budgets in Excel format
- 🤖 **AI Analysis**: Local Mistral LLM for spending insights (optional)
- 🎨 **Interactive Dashboard**: Built with Streamlit and Plotly

## Prerequisites

- Python 3.9+
- Google Cloud Project with OAuth credentials
- (Optional) Ollama for local AI analysis

## Quick Start

### 1. Clone & Install

```bash
cd house-budgeting
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Google OAuth

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable **Google+ API**
4. Create OAuth 2.0 credentials (Desktop app)
5. Download `credentials.json` to project root

### 3. Set Up User Access

Create `users.json` in project root:
```json
{
  "authorized_users": ["your-email@gmail.com"]
}
```

Create `requests.json`:
```json
[]
```

### 4. Add Your Data

Place PDF bank statements in the `data/` folder:
```
data/
├── statement-1.pdf
├── amex.pdf
└── December2025.pdf
```

Supported formats: Chase, Amex, Citi Costco

### 5. Run the App

```bash
streamlit run src/app.py
```

Visit `http://localhost:8501` and log in with Google!

## Local Mistral LLM Setup (Optional)

The app includes AI-powered spending analysis using Mistral. Here's how to deploy it locally:

### Install Ollama

**macOS:**
```bash
brew install ollama
```

**Linux:**
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

**Windows:**
Download from [ollama.com](https://ollama.com/download)

### Pull Mistral Model

```bash
ollama pull mistral
```

This downloads the ~4GB Mistral-7B model.

### Start Ollama Server

```bash
ollama serve
```

The server runs on `http://localhost:11434` by default.

### Verify Connection

```bash
curl http://localhost:11434/api/tags
```

You should see the `mistral` model listed.

### Use in App

The app automatically connects to Ollama. Navigate to the **"Analyze Forecast"** section in the sidebar to get AI-powered insights on your spending patterns!

## Project Structure

```
house-budgeting/
├── src/
│   ├── app.py              # Main Streamlit dashboard
│   ├── analysis.py         # Data processing & forecasting
│   ├── auth.py             # Google OAuth integration
│   ├── export.py           # Excel export functionality
│   ├── model.py            # Mistral LLM interface
│   ├── pdf_extractor.py    # PDF parsing logic
│   └── user_manager.py     # Access control
├── data/                   # Place PDF statements here
├── credentials.json        # Google OAuth credentials
├── users.json              # Authorized users
├── requests.json           # Pending access requests
└── requirements.txt
```

## Admin Features

If your email is set as admin (`houseofbedmutha@gmail.com` by default), you can:

- **Approve/Deny Access Requests**: Manage user access via sidebar
- **Upload New Statements**: Add PDFs directly through the UI
- **Refresh Data**: Force reload of all transactions

## Excel Export

1. Navigate to **"Export Forecast"** in the sidebar
2. Select a future month (e.g., 2026-03)
3. Click **"Generate/Update Excel"**
4. Download using the **"📥 Download Excel File"** button

The export uses your template from `data/Bedmutha Household monthly Budget.xlsx` and populates the "Budgeted" column with forecast values.

## Troubleshooting

### "No data found"
- Ensure PDF files are in `data/` folder
- Check that PDFs are from supported banks (Chase, Amex, Citi)

### OAuth Error
- Verify `credentials.json` is in project root
- Check that your email is in `users.json`
- Delete `token.json` and re-authenticate

### Mistral Not Working
- Ensure Ollama is running: `ollama serve`
- Verify model is installed: `ollama list`
- Check connection: `curl http://localhost:11434/api/tags`

## Security Notes

- All data stays **local** - no cloud uploads
- `.gitignore` excludes sensitive files (`credentials.json`, `token.json`, `data/`)
- Google OAuth provides secure authentication
- Admin approval required for new users

## Development

### Code Quality
The codebase follows PEP8 standards and has been optimized for maintainability:
- Average cyclomatic complexity: **A (4.5)**
- Automated formatting with `black` and `autopep8`
- No unused imports or duplicate code

### Run Quality Checks
```bash
./venv/bin/flake8 src/ --max-line-length=120
./venv/bin/radon cc src/ -a -s
```

## License

Private use only.

## Support

For issues or questions, contact the admin at `houseofbedmutha@gmail.com`.
