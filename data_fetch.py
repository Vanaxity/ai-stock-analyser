import yfinance as yf
import matplotlib.pyplot as plt
import pandas as pd

def get_stock_data(ticker):
    import yfinance as yf

    # Download last 7 days of data
    data = yf.download(ticker, period='7d', interval='1d')
    data.columns = [col[0] if isinstance(col, tuple) else col for col in data.columns]

    # --- CALCULATE METRICS ---
    close_prices = data['Close']
    volume = data['Volume']

    data['daily_change'] = close_prices.pct_change() * 100
    data['SMA_3'] = close_prices.rolling(window=3).mean()  # short-term SMA
    data['SMA_7'] = close_prices.rolling(window=7).mean()  # long-term SMA

    # --- SUMMARY VALUES ---
    average_volume = volume.mean()
    average_close_price = close_prices.mean()
    latest_close_price = close_prices.iloc[-1]
    last_daily_change = (
        data['daily_change'].dropna().iloc[-1]
        if not data['daily_change'].dropna().empty
        else None
    )

    # --- SUMMARY DICT FOR AI ---
    stock_summary = {
        "ticker": ticker,
        "latest_close": latest_close_price,
        "7_day_average": average_close_price,
        "avg_volume": average_volume,
        "daily_change": last_daily_change,
        "SMA_3": float(data['SMA_3'].iloc[-1]),
        "SMA_7": float(data['SMA_7'].iloc[-1]),
    }

    return stock_summary


def do_plot(data, ticker):
        df = data.copy()

        def extract_series(frame, column_name):
                if column_name not in frame.columns:
                        # Try level-0 access if MultiIndex columns
                        if hasattr(frame.columns, "levels"):
                                try:
                                        sub = frame[column_name]
                                        if isinstance(sub, pd.DataFrame):
                                                return pd.to_numeric(sub.iloc[:, 0], errors="coerce")
                                except Exception:
                                        return None
                        return None
                col = frame[column_name]
                if isinstance(col, pd.DataFrame):
                        col = col.iloc[:, 0]
                return pd.to_numeric(col, errors="coerce")

        close_series = extract_series(df, "Close")
        volume_series = extract_series(df, "Volume")

        # Align and drop NaNs
        plot_df = pd.DataFrame({
                "Close": close_series,
                "Volume": volume_series,
        })
        plot_df = plot_df.dropna(how="all")

        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6))

        if "Close" in plot_df and plot_df["Close"].notna().any():
                ax1.plot(plot_df.index, plot_df["Close"], marker='o', color='lime', linewidth=1.5)
        ax1.set_title(f"{ticker.upper()} - Last 7 Days Price Trend", fontsize=14)
        ax1.set_ylabel("Price ($)")
        ax1.grid(True, linestyle='--', alpha=0.5)

        if "Volume" in plot_df and plot_df["Volume"].notna().any():
                # Use integer x positions to avoid matplotlib datetime bar edge cases
                x_pos = range(len(plot_df))
                ax2.bar(x_pos, plot_df["Volume"].astype(float).values, color='deepskyblue', linewidth=0)
                ax2.set_xticks(list(x_pos))
                ax2.set_xticklabels([getattr(d, 'strftime', lambda fmt: str(d))("%Y-%m-%d") for d in plot_df.index], rotation=45, ha='right')
        ax2.set_title("Trading Volume", fontsize=14)
        ax2.set_ylabel("Volume")
        ax2.set_xlabel("Date")
        ax2.grid(True, linestyle='--', alpha=0.3)

        fig.tight_layout()
        return fig


