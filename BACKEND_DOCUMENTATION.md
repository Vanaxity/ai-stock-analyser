# AI Stock Analyzer - Backend Documentation

## Overview
This is a Python-based stock analysis application that fetches real-time stock data using Yahoo Finance API (via yfinance) and generates AI-powered technical analysis using OpenRouter's API (specifically Google Gemini 2.5 Pro model). The backend is designed to be API-ready and can be integrated with a frontend UI framework.

## Project Structure
```
Ai_stock_analyser/
├── data_fetch.py      # Stock data retrieval and visualization
├── ai_summary.py      # AI-powered technical analysis generation
├── app.py            # Main application entry point (currently empty - ready for Flask/FastAPI)
├── requirements.txt  # Python dependencies
└── .env             # Environment variables (not in repo - contains OPENROUTER_API_KEY)
```

## Dependencies
- **yfinance**: Fetches stock market data from Yahoo Finance
- **pandas**: Data manipulation and analysis
- **numpy**: Numerical computations
- **dotenv** (python-dotenv): Environment variable management
- **matplotlib**: Data visualization (for plotting charts)
- **requests**: HTTP requests to OpenRouter API

## Module: `data_fetch.py`

### Function: `get_stock_data(ticker: str) -> dict`
**Purpose**: Fetches stock market data for a given ticker symbol and computes key metrics.

**Parameters**:
- `ticker` (str): Stock ticker symbol (e.g., "AAPL", "MSFT", "TSLA")

**Returns**:
- `dict`: A dictionary containing computed stock metrics with the following keys:
  - `"ticker"` (str): The stock ticker symbol
  - `"latest_close_price"` (float): The most recent closing price
  - `"latest_close"` (float): Alias for latest_close_price (for compatibility with ai_summary)
  - `"7_day_average"` (float): Average closing price over the last 7 days
  - `"avg_volume"` (float): Average trading volume over the last 7 days
  - `"daily_change"` (float or None): Percentage change from previous day to current day (as percentage, e.g., 2.5 means +2.5%)

**How it works**:
1. Downloads 7 days of daily stock data using yfinance
2. Normalizes column names (handles MultiIndex columns from yfinance)
3. Extracts Close prices and Volume data
4. Calculates:
   - Latest closing price (most recent value)
   - 7-day average closing price
   - Average trading volume
   - Daily percentage change (pct_change * 100)
5. Returns all metrics in a structured dictionary

**Data Source**: Yahoo Finance API via yfinance library
**Time Period**: Last 7 days, daily interval
**Error Handling**: Inherits yfinance error handling (may raise exceptions for invalid tickers)

---

### Function: `do_plot(data: pandas.DataFrame, ticker: str) -> None`
**Purpose**: Creates a dual-panel matplotlib visualization showing price trends and trading volume.

**Parameters**:
- `data` (pandas.DataFrame): Stock data DataFrame with 'Close' and 'Volume' columns and a DatetimeIndex
- `ticker` (str): Stock ticker symbol for display in chart title

**Returns**: None (displays plot directly)

**Visualization Details**:
- **Top Panel**: Line chart showing closing prices over time
  - Color: Lime green
  - Style: Line with markers (circles)
  - Y-axis: Price in USD ($)
  - Title: "{TICKER} - Last 5 Days Price Trend"
  - Grid: Semi-transparent dashed lines

- **Bottom Panel**: Bar chart showing trading volume
  - Color: Deep sky blue
  - Y-axis: Volume (number of shares)
  - X-axis: Date
  - Title: "Trading Volume"
  - Grid: Semi-transparent dashed lines

**Figure Size**: 10x6 inches
**Layout**: Tight layout to prevent overlap

**Note**: This function uses `plt.show()` which blocks execution until the plot window is closed. For web applications, this should be modified to save plots to files or return plot objects instead.

---

## Module: `ai_summary.py`

### Function: `_get_api_key() -> str`
**Purpose**: Private helper function to retrieve the OpenRouter API key from environment variables.

**Parameters**: None

**Returns**: 
- `str`: The API key string

**How it works**:
1. Checks environment variables in order of preference:
   - `OPENROUTER_API_KEY`
   - `OPENROUTER_APIKEY`
   - `OPENROUTER_KEY`
2. Returns the first found key
3. Raises `ValueError` if no key is found with helpful error message

**Error Handling**: 
- Raises `ValueError` with instructions if API key is not found
- Provides link to get API key: https://openrouter.ai/keys

**Environment Setup**: Requires a `.env` file in the project root with one of the accepted variable names, or system environment variables set.

---

### Function: `build_prompt(stock_summary: dict) -> str`
**Purpose**: Constructs a formatted prompt string for the AI model based on stock data metrics.

**Parameters**:
- `stock_summary` (dict): Dictionary containing stock metrics (from `get_stock_data()`)

**Returns**:
- `str`: Complete formatted prompt ready to send to OpenRouter API

**Expected Dictionary Keys** (all optional except ticker):
- `"ticker"` (str, required): Stock symbol
- `"latest_close"` (float, optional): Latest closing price
- `"daily_change"` (float, optional): Daily percentage change
- `"avg_volume"` (float, optional): Average trading volume
- `"sma_short"` (float, optional): Short-term Simple Moving Average
- `"sma_long"` (float, optional): Long-term Simple Moving Average
- `"volatility"` (float, optional): Standard deviation of price movements
- `"notes"` (str, optional): Additional notes to include

**How it works**:
1. Extracts all available metrics from the dictionary using `.get()` with None defaults
2. Formats each metric into a readable line with appropriate formatting:
   - Prices: 2 decimal places
   - Percentages: 2 decimal places with +/- sign
   - Volume: Whole numbers
   - Volatility: 4 decimal places
3. Builds a data block with all available metrics
4. Prepends instructions for the AI model specifying:
   - Role: Professional technical analyst
   - Output format: 5-8 sentences
   - Required coverage areas:
     a) Current short-term trend (bullish/bearish/neutral)
     b) Key support/resistance levels from SMA relationship
     c) Volume & volatility context
     d) Short actionable observation (no financial advice)
     e) One short risk note
   - Constraint: No hallucination of fundamentals, numeric and crisp language
5. Returns complete prompt: instruction + data block + output marker

**Output Format**: Structured text with clear sections for instruction and data

---

### Function: `call_openrouter(prompt: str, temperature: float = 0.0) -> str`
**Purpose**: Makes an HTTP POST request to OpenRouter API and retrieves AI-generated technical analysis.

**Parameters**:
- `prompt` (str): The formatted prompt string (from `build_prompt()`)
- `temperature` (float, optional): AI model temperature (0.0 = deterministic, default)

**Returns**:
- `str`: The AI-generated technical analysis text (stripped of whitespace)

**API Endpoint**: `https://openrouter.ai/api/v1/chat/completions`

**Model Used**: `google/gemini-2.5-pro`

**Request Structure**:
- **Headers**:
  - `Authorization`: Bearer token with API key
  - `Content-Type`: application/json
- **Payload**:
  - `model`: "google/gemini-2.5-pro"
  - `messages`: Array with system and user messages
    - System: "You are a concise financial technical analyst."
    - User: The prompt string
  - `temperature`: 0.0 (deterministic responses)

**How it works**:
1. Retrieves API key using `_get_api_key()`
2. Builds HTTP headers with authentication
3. Constructs JSON payload with model and messages
4. Sends POST request with 20-second timeout
5. Handles response:
   - Validates 200 status code
   - Extracts content from `result["choices"][0]["message"]["content"]`
   - Strips whitespace and returns text

**Error Handling**:
- **Network Errors**: Catches `requests.exceptions.RequestException`, raises `RuntimeError` with details
- **401 Unauthorized**: Special handling - suggests API key is invalid or missing
- **Other HTTP Errors**: Raises `RuntimeError` with status code and response snippet
- **Unexpected Response Shape**: 
  - Writes full response to `openrouter_debug.json` for debugging
  - Raises `RuntimeError` with debugging instruction

**Timeout**: 20 seconds

---

### Function: `get_technical_analysis(stock_summary: dict) -> str`
**Purpose**: High-level public function that orchestrates the entire AI analysis pipeline.

**Parameters**:
- `stock_summary` (dict): Dictionary containing stock metrics (typically from `get_stock_data()`)

**Returns**:
- `str`: Complete AI-generated technical analysis text

**How it works**:
1. Validates input is a dictionary (raises `TypeError` if not)
2. Calls `build_prompt()` to format the stock data into a prompt
3. Calls `call_openrouter()` to get AI analysis
4. Returns the analysis text

**Usage Example**:
```python
from data_fetch import get_stock_data
from ai_summary import get_technical_analysis

stock_data = get_stock_data("AAPL")
analysis = get_technical_analysis(stock_data)
print(analysis)
```

**Error Handling**: 
- Raises `TypeError` if input is not a dict
- Propagates errors from `call_openrouter()` (network errors, API errors, etc.)

---

## Main Application Entry Point: `app.py`

**Current Status**: Empty file - ready for backend framework integration

**Recommended Implementation**:
This file should be set up with a web framework (Flask or FastAPI) to expose REST API endpoints:

**Suggested Endpoints**:
1. `GET /api/stock/{ticker}` - Fetch stock data
   - Returns: JSON with stock metrics
   - Uses: `get_stock_data()`

2. `GET /api/analysis/{ticker}` - Get AI technical analysis
   - Returns: JSON with analysis text
   - Uses: `get_stock_data()` + `get_technical_analysis()`

3. `GET /api/full/{ticker}` - Get both data and analysis
   - Returns: JSON with both stock data and AI analysis
   - Uses: Both functions above

**Example Flask Implementation**:
```python
from flask import Flask, jsonify
from data_fetch import get_stock_data
from ai_summary import get_technical_analysis

app = Flask(__name__)

@app.route('/api/stock/<ticker>')
def stock_data(ticker):
    data = get_stock_data(ticker.upper())
    return jsonify(data)

@app.route('/api/analysis/<ticker>')
def analysis(ticker):
    data = get_stock_data(ticker.upper())
    analysis = get_technical_analysis(data)
    return jsonify({"analysis": analysis, "ticker": ticker})
```

---

## Data Flow

```
User Input (Ticker Symbol)
    ↓
get_stock_data(ticker)
    ↓
Stock Summary Dictionary
    ↓
get_technical_analysis(stock_summary)
    ↓
build_prompt(stock_summary)
    ↓
Formatted Prompt String
    ↓
call_openrouter(prompt)
    ↓
AI Analysis Text
    ↓
Return to User/Frontend
```

## Environment Variables

**Required**:
- `OPENROUTER_API_KEY` (or `OPENROUTER_APIKEY` or `OPENROUTER_KEY`): OpenRouter API authentication key

**Setup**:
1. Copy `env.example` to `.env` in the project root.
2. Replace `your_openrouter_key_here` with the real value.
3. Keep `.env` out of git (already covered in `.gitignore`).
4. Get API key from: https://openrouter.ai/keys

## Integration Notes for Frontend

### API Response Format

**Stock Data Response** (`get_stock_data()`):
```json
{
  "ticker": "AAPL",
  "latest_close_price": 175.43,
  "latest_close": 175.43,
  "7_day_average": 174.21,
  "avg_volume": 52345678.0,
  "daily_change": 1.25
}
```

**Analysis Response** (`get_technical_analysis()`):
```json
{
  "analysis": "The stock shows a bullish short-term trend with..."
}
```

### Optional Fields Not Currently Implemented

The `build_prompt()` function supports but does not require:
- `sma_short`: Short-term Simple Moving Average (e.g., 20-day SMA)
- `sma_long`: Long-term Simple Moving Average (e.g., 50-day SMA)
- `volatility`: Standard deviation of price movements
- `notes`: Additional context or notes

These can be added to `get_stock_data()` if needed for more advanced technical analysis.

### Visualization

The `do_plot()` function currently uses `plt.show()` which is not suitable for web applications. For frontend integration, consider:
- Saving plots to files (PNG/SVG) and serving them via API
- Using libraries like `plotly` for JSON-based chart generation
- Converting matplotlib figures to base64-encoded images

---

## Error Scenarios

1. **Invalid Ticker**: yfinance will raise exceptions - handle with try/except
2. **Missing API Key**: `_get_api_key()` raises `ValueError`
3. **Network Failures**: `call_openrouter()` raises `RuntimeError`
4. **API Authentication Failures**: 401 errors with helpful messages
5. **Unexpected API Responses**: Debug file written, error raised

---

## Testing

A test file (`test.py`) exists but is excluded from this documentation. It demonstrates basic usage of the main functions.

---

## Summary

This backend provides:
- **Stock Data Retrieval**: Real-time market data via yfinance
- **AI Analysis**: Professional technical analysis via OpenRouter (Gemini 2.5 Pro)
- **Data Visualization**: Matplotlib charts (needs adaptation for web)
- **Modular Design**: Clean separation of concerns, easy to extend
- **API-Ready**: Structured for REST API integration

The backend is ready to be wrapped in a web framework (Flask/FastAPI) to serve a frontend application.

