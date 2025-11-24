from ai_summary import get_technical_analysis
from data_fetch import get_stock_data

# Test with any stock symbol
stock = input("Enter Ticker symbol: ")
stock_summary = get_stock_data(stock)

print(stock_summary)
print(f"--- AI Analysis for {stock} ---")
print(get_technical_analysis(stock_summary))

