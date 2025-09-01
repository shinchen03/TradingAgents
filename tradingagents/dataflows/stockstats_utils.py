import pandas as pd
import yfinance as yf
from stockstats import wrap
from typing import Annotated
import os
from .config import get_config
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class StockstatsUtils:
    @staticmethod
    def get_stock_stats(
        symbol: Annotated[str, "ticker symbol for the company"],
        indicator: Annotated[
            str, "quantitative indicators based off of the stock data for the company"
        ],
        curr_date: Annotated[
            str, "curr date for retrieving stock price data, YYYY-mm-dd"
        ],
        data_dir: Annotated[
            str,
            "directory where the stock data is stored.",
        ],
        online: Annotated[
            bool,
            "whether to use online tools to fetch data or offline tools. If True, will use online tools.",
        ] = False,
    ):
        df = None
        data = None

        if not online:
            try:
                data = pd.read_csv(
                    os.path.join(
                        data_dir,
                        f"{symbol}-YFin-data-2015-01-01-2025-03-25.csv",
                    )
                )
                df = wrap(data)
            except FileNotFoundError:
                raise Exception(
                    "Stockstats fail: Yahoo Finance data not fetched yet!")
        else:
            try:
                # Get today's date as YYYY-mm-dd to add to cache
                today_date = pd.Timestamp.today()
                curr_date_obj = pd.to_datetime(curr_date)

                end_date = today_date
                start_date = today_date - pd.DateOffset(years=15)
                start_date = start_date.strftime("%Y-%m-%d")
                end_date = end_date.strftime("%Y-%m-%d")

                # Get config and ensure cache directory exists
                config = get_config()
                os.makedirs(config["data_cache_dir"], exist_ok=True)

                data_file = os.path.join(
                    config["data_cache_dir"],
                    f"{symbol}-YFin-data-{start_date}-{end_date}.csv",
                )

                if os.path.exists(data_file):
                    try:
                        data = pd.read_csv(data_file)
                        data["Date"] = pd.to_datetime(data["Date"])
                    except Exception as e:
                        logger.warning(
                            f"Error reading cached data for {symbol}: {e}")
                        # If cached data is corrupted, remove it and re-download
                        os.remove(data_file)
                        data = None

                if data is None:
                    # Download fresh data
                    logger.info(
                        f"Downloading data for {symbol} from {start_date} to {end_date}")

                    # Use yf.download with better error handling
                    data = yf.download(
                        symbol,
                        start=start_date,
                        end=end_date,
                        multi_level_index=False,
                        progress=False,
                        auto_adjust=True,
                        ignore_tz=True,  # Ignore timezone issues
                    )

                    if data.empty:
                        raise Exception(
                            f"No data returned for symbol {symbol}")

                    # Reset index and ensure proper column names
                    data = data.reset_index()

                    # Ensure we have the required columns
                    required_columns = ['Date', 'Open',
                                        'High', 'Low', 'Close', 'Volume']
                    missing_columns = [
                        col for col in required_columns if col not in data.columns]
                    if missing_columns:
                        raise Exception(
                            f"Missing required columns for {symbol}: {missing_columns}")

                    # Save to cache
                    data.to_csv(data_file, index=False)
                    logger.info(f"Data saved to cache: {data_file}")

                # Wrap data with stockstats
                df = wrap(data)

                # Handle date formatting
                if 'Date' in df.columns:
                    if df['Date'].dtype == 'object':
                        df['Date'] = pd.to_datetime(df['Date'])
                    df["Date"] = df["Date"].dt.strftime("%Y-%m-%d")

                curr_date = curr_date_obj.strftime("%Y-%m-%d")

            except Exception as e:
                logger.error(f"Error fetching data for {symbol}: {e}")
                raise Exception(f"Failed to fetch data for {symbol}: {str(e)}")

        try:
            # Trigger stockstats to calculate the indicator
            df[indicator]

            # Find matching rows
            matching_rows = df[df["Date"].str.startswith(curr_date)]

            if not matching_rows.empty:
                indicator_value = matching_rows[indicator].values[0]
                return indicator_value
            else:
                return "N/A: Not a trading day (weekend or holiday)"

        except Exception as e:
            logger.error(
                f"Error calculating indicator {indicator} for {symbol}: {e}")
            return f"Error: {str(e)}"
