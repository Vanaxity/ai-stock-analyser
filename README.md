# AI Stock Analyzer

A minimal Streamlit dashboard that pulls recent stock data from Yahoo Finance and generates AI-powered technical analysis using OpenRouter.

## Features
- Search any ticker supported by Yahoo Finance (e.g. `AAPL`, `TSLA`, `MSFT`)
- 7‑day price history and volume via `yfinance`
- Basic technical metrics (latest close, 7‑day average, volume, daily change)
- Dual-panel chart (price + volume)
- AI-generated technical commentary powered by OpenRouter

## Tech stack
- **Python**
- **Streamlit** for the UI (`app.py`)
- **yfinance**, **pandas**, **numpy**, **matplotlib** for data and charts
- **OpenRouter** API for LLM-based analysis (see `ai_summary.py`)

## Setup

### 1. Create a virtual environment (recommended)

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure your API key

1. Copy `env.example` to `.env` in the project root.
2. Replace `your_openrouter_key_here` with your real OpenRouter API key.
3. Keep `.env` out of version control (already covered by `.gitignore`).

You can get an API key from OpenRouter.

## Running the app

From the project root:

```bash
streamlit run app.py
```

Then open the URL Streamlit prints in your terminal (usually `http://localhost:8501`).

## Usage

1. Enter a stock ticker in the input box (e.g. `AAPL`).
2. Click **Analyze**.
3. The left side shows key metrics and AI commentary.
4. The right side shows a price/volume chart for the last 7 days.

The AI output is **technical commentary only** and **not financial advice**.

## Project internals

For a deeper dive into how the data fetching, plotting, and AI calls work, see `BACKEND_DOCUMENTATION.md`.
