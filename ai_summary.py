import requests
import os
import json
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv(usecwd=True), override=False)

OPENROUTER_ENDPOINT = "https://openrouter.ai/api/v1/chat/completions"

def _get_api_key():
    """Get the OpenRouter API key from environment variables.
    Tries common variable names and assumes .env has been loaded.
    """
    for var_name in ("OPENROUTER_API_KEY", "OPENROUTER_APIKEY", "OPENROUTER_KEY"):
        api_key = os.getenv(var_name)
        if api_key:
            return api_key
    raise ValueError(
        "OpenRouter API key not found. Set one of: OPENROUTER_API_KEY, "
        "OPENROUTER_APIKEY, or OPENROUTER_KEY in your environment or .env. "
        "Get a key from: https://openrouter.ai/keys"
    )

def build_prompt(stock_summary: dict) -> str:
    ticker = stock_summary.get("ticker", "UNKNOWN")
    latest = stock_summary.get("latest_close", None)
    daily_change = stock_summary.get("daily_change", None)
    avg_volume = stock_summary.get("avg_volume", None)
    sma_short = stock_summary.get("sma_short", None)
    sma_long = stock_summary.get("sma_long", None)
    volatility = stock_summary.get("volatility", None)
    extra_notes = stock_summary.get("notes", "")

    lines = [
        f"Ticker: {ticker}",
        f"Latest Close: {latest:.2f}" if latest is not None else "Latest Close: N/A",
        f"Daily % Change: {daily_change:+.2f}%" if daily_change is not None else "Daily % Change: N/A",
        f"Short SMA: {sma_short:.2f}" if sma_short is not None else "Short SMA: N/A",
        f"Long SMA: {sma_long:.2f}" if sma_long is not None else "Long SMA: N/A",
        f"Avg Volume: {avg_volume:.0f}" if avg_volume is not None else "Avg Volume: N/A",
    ]

    if volatility is not None:
        lines.append(f"Volatility (std dev): {volatility:.4f}")

    if extra_notes:
        lines.append(f"Notes: {extra_notes}")

    data_block = "\n".join(lines)

    instruction = (
        "You are a professional technical analyst. Based ONLY on the data below, "
        "produce a clear technical analysis in 5-8 sentences covering:\n"
        "1) current short-term trend (bullish/bearish/neutral),\n"
        "2) key support/resistance levels derived from SMA relationship,\n"
        "3) volume & volatility context,\n"
        "4) short actionable observation (no financial advice),\n"
        "5) one short risk note.\n"
        "Do NOT hallucinate fundamentals. Keep language crisp and numeric where useful.\n\n"
    )

    prompt = instruction + "DATA:\n" + data_block + "\n\nOUTPUT:"
    return prompt


def call_openrouter(prompt: str, temperature: float = 0.0) -> str:
    """
    Call OpenRouter chat completions and return the text.
    """
    api_key = _get_api_key()
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    payload = {
        "model":"deepseek/deepseek-chat-v3.1:free" ,
        "messages": [
            {"role": "system", "content": "You are a concise financial technical analyst."},
            {"role": "user", "content": prompt}
        ],
        "temperature": temperature,
    }

    try:
        resp = requests.post(OPENROUTER_ENDPOINT, headers=headers, json=payload, timeout=20)
    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"Network/API error while calling OpenRouter: {e}") from e

    if resp.status_code != 200:
        # surface a helpful error
        snippet = resp.text[:1000]
        if resp.status_code == 401:
            error_msg = (
                f"OpenRouter authentication failed (401). "
                f"This usually means your OPENROUTER_API_KEY is invalid or missing. "
                f"Response: {snippet}"
            )
            raise RuntimeError(error_msg)
        raise RuntimeError(f"OpenRouter returned {resp.status_code}: {snippet}")

    result = resp.json()
    # Different providers have slightly different shapes. OpenRouter typical: choices[0].message.content
    try:
        content = result["choices"][0]["message"]["content"]
    except Exception:
        # debug dump structure if something unexpected arrives
        with open("openrouter_debug.json", "w") as f:
            json.dump(result, f, indent=2)
        raise RuntimeError("Unexpected response shape from OpenRouter; wrote debug to openrouter_debug.json")

    return content.strip()


def get_technical_analysis(stock_summary: dict) -> str:
    """
    High-level function to call from your main app.
    Pass in the computed stock_summary dict (must include numeric fields).
    Returns the analysis string.
    """
    if not isinstance(stock_summary, dict):
        raise TypeError("stock_summary must be a dict")

    prompt = build_prompt(stock_summary)
    analysis_text = call_openrouter(prompt)
    return analysis_text

