import streamlit as st
from data_fetch import get_stock_data, do_plot
from ai_summary import get_technical_analysis
import pandas as pd
import matplotlib.pyplot as plt
import yfinance as yf
import time

# --- PAGE CONFIG ---
st.set_page_config(page_title="AI Stock Analyzer", layout="wide")

# --- DARK THEME STYLING ---
st.markdown("""
    <style>
        .metric-card {
        box-shadow: 0 0 8px rgba(88,166,255,0.2);
        }
        body { background-color: #0E1117; color: #FAFAFA; }
        .stMarkdown, .stTextInput, .stButton, .stSelectbox {
            color: #FAFAFA !important;
        }
    </style>
""", unsafe_allow_html=True)

st.title("📈 AI Stock Analyzer Dashboard")
st.caption("Real-time stock data with AI-powered technical insights.")
st.divider()


# --- INPUT SECTION ---
ticker = st.text_input("Enter Stock Symbol (e.g. AAPL, TSLA, MSFT):", "AAPL")
analyze_button = st.button("Analyze")

if analyze_button:
    with st.spinner("Fetching stock data and AI analysis..."):
        data = get_stock_data(ticker)

        if isinstance(data, dict) and data:
            msg = st.empty()
            msg.success(f"Data for {ticker} loaded successfully ✅")
            time.sleep(3)
            msg.empty()
                      # --- TWO COLUMN LAYOUT ---
            left_col, right_col = st.columns([1, 1.5])

            with left_col:
                st.subheader("📊 Stock Summary")
                latest_close_val = data.get('latest_close_price') or data.get('latest_close')
                avg7_val = data.get('7_day_average')
                avg_vol_val = data.get('avg_volume')
                daily_change_val = data.get('daily_change')

                latest_close_str = f"${latest_close_val:.2f}" if isinstance(latest_close_val, (int, float)) else "N/A"
                avg7_str = f"${avg7_val:.2f}" if isinstance(avg7_val, (int, float)) else "N/A"
                avg_vol_str = f"{avg_vol_val:,.0f}" if isinstance(avg_vol_val, (int, float)) else "N/A"
                daily_change_str = f"{daily_change_val:.2f}%" if isinstance(daily_change_val, (int, float)) else "N/A"

                st.markdown(
                f"""
                <div class=\"metric-card\" style=\"
                    background-color:#161B22;
                    padding:1.2rem;
                    border-radius:10px;
                    border:1px solid #30363D;
                    color:#FAFAFA;
                    font-family: 'Consolas', monospace;
                    line-height:1.6;
                \">
                    <b>🪙 Ticker:</b> {ticker}<br>
                    <b>💰 Latest Close:</b> {latest_close_str}<br>
                    <b>📈 7-Day Avg:</b> {avg7_str}<br>
                    <b>📊 Avg. Volume:</b> {avg_vol_str}<br>
                    <b>🔄 Daily Change:</b> {daily_change_str}
                </div>
                """,
                unsafe_allow_html=True
            )


            st.markdown("---")
            st.subheader("🧠 AI Technical Insights")

            with st.spinner("Analyzing stock data with AI..."):
                try: 
                    analysis = get_technical_analysis(data)  # uses the summary from get_stock_data()
                    st.markdown(
                                f"""
                        <div style="
                        background-color:#0D1117;
                        padding:1.2rem;
                        border-radius:10px;
                        border:1px solid #21262D;
                        font-size:15px;
                        color:#E6EDF3;
                        line-height:1.7;
                                ">
                    {analysis}
                    </div>
                    """,
                    unsafe_allow_html=True
                    )
                except Exception as e:
                    st.error(f"AI analysis failed: {e}")




            with right_col:
                st.subheader("📈 Price Chart")
                df = yf.download(ticker, period='7d', interval='1d')
                if not df.empty and "Close" in df:
                    fig = do_plot(df, ticker)
                    st.pyplot(fig)
                else:
                    st.info("No price data available for chart.")



        else:
            st.error("Failed to fetch data. Check the ticker symbol.")


