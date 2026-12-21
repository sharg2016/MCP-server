import asyncio
import os
import yfinance as yf
from mcp.server import MCPServer

mcp = MCPServer("stock-price-server")


def fetch_stock_price(symbol: str) -> str:
    try:
        info = yf.Ticker(symbol).fast_info
        price = info.last_price
        if price is None:
            return f"could not find stock data for '{symbol}'."

        prev_close = info.previous_close
        currency = info.currency
        day_high = info.day_high
        day_low = info.day_low

        change_str = ""
        if prev_close:
            pct = (price - prev_close) / (prev_close) * 100
            change_str = f"({pct:+.2f}%)"

        return (
            f"stock: {symbol}\n"
            f"price: {price:.2f} {currency}{change_str}\n"
            f"Previous Close: {prev_close:.2f}{currency}\n"
            f"Day Range: {day_low:.2f} - {day_high:.2f} {currency}"
        )
    except Exception as e:
        return f"failed to fetch stock price for {symbol} : {e}"


def fetch_stock_history(symbol: str, period: str) -> str:

    try:
        hist = yf.Ticker(symbol).history(period=period)

        if hist.empty:
            return f"Could not found stock history for this ticker symbol '{symbol}'."

        lines = [f"History for {symbol} ({period}): "]
        for date, row in hist.iterrows():
            lines.append(
                f"{date.strftime('%Y-%m-%d')}:  Open{row['Open']:.2f},"
                f"High {row['High']:.2f}, Low {row['Low']:.2f}, Close {row['Close']:.2f}"
            )
        return "\n".join(lines)
    except Exception as e:
        return f"Failed to fetch history data for this Ticker symbol {e}."


@mcp.tool()
async def get_stock_price(symbol: str) -> str:
    """
    Get the latest stock price for any stock for country usa and india by using ticker symbol.
    Args:
        symbol: Stock ticker symbol (e.g. "AAPL", "TSLA", "RELIANCE.NS", "TCS.NS").
    """
    symbol = symbol.strip().upper()
    if not symbol:
        return "Please provide a valid stock ticker symbol."

    return await asyncio.to_thread(fetch_stock_price, symbol)


@mcp.tool()
async def get_stock_history(symbol: str, period: str) -> str:
    """
    Get the history of any Stock with respect to time period using ticker symbol.
    Args:
        symbol: Stock ticker symbol (e.g. "AAPL", "TSLA", "RELIANCE.NS", "TCS.NS").
        period: time period (e.g. "1d","5d", "1mo", "3mo","6mo", "1y", "2y","5y","10y","ytd","max").
    """
    symbol = symbol.strip().upper()
    period = period.strip().lower()
    if not symbol:
        return f"please enter the valid ticker symbol."

    if not period or period not in [
        "1d",
        "5d",
        "1mo",
        "3mo",
        "6mo",
        "1y",
        "2y",
        "5y",
        "10y",
        "ytd",
        "max",
    ]:
        return f"please enter the period to get the history for {symbol}."

    return await asyncio.to_thread(fetch_stock_history, symbol, period)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    mcp.run(transport="streamable-http", host="0.0.0.0", port=port, stateless_http=True)
