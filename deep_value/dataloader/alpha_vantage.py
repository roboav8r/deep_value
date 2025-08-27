import yaml
import requests
import pandas as pd
from io import StringIO
import time

# --- Configuration ---
def load_api_key(config_path='config/config.yaml'):
    """Loads the API key from a YAML configuration file."""
    try:
        with open(config_path, 'r') as file:
            config = yaml.safe_load(file)
            return config['api_key']
    except FileNotFoundError:
        print(f"Error: Configuration file '{config_path}' not found.")
        return None
    except KeyError:
        print(f"Error: 'api_key' not found in '{config_path}'.")
        return None

class AlphaVantageLoader:
    """A dataloader for fetching core financial data from Alpha Vantage."""
    
    BASE_URL = 'https://www.alphavantage.co/query'

    def __init__(self, ticker, api_key):
        if not api_key:
            raise ValueError("API key cannot be None.")
        self.ticker = ticker
        self.api_key = api_key
        print(f"✅ Initialized loader for ticker: {self.ticker}")

    def _make_request(self, function_name):
        """Helper function to make a generic API request."""
        params = {
            'function': function_name,
            'symbol': self.ticker,
            'apikey': self.api_key
        }
        try:
            response = requests.get(self.BASE_URL, params=params)
            response.raise_for_status() # Raises an HTTPError for bad responses (4XX or 5XX)
            # Check for API call frequency limit note
            if "Our standard API call frequency is 5 calls per minute and 500 calls per day" in response.text:
                print("⚠️ Note: Approaching API rate limit. Consider adding delays.")
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error making request for {function_name}: {e}")
            return None

    def _get_financial_statement(self, function_name):
        """Fetches and parses annual financial statements into a DataFrame."""
        params = {
            'function': function_name,
            'symbol': self.ticker,
            'apikey': self.api_key,
            'datatype': 'csv' # Requesting CSV for easier pandas parsing
        }
        try:
            response = requests.get(self.BASE_URL, params=params)
            response.raise_for_status()
            
            # The CSV data is in the text part of the response
            csv_data = StringIO(response.text)
            df = pd.read_csv(csv_data)
            
            # Set the fiscalDateEnding as the index for easier lookups
            df.set_index('fiscalDateEnding', inplace=True)
            return df
        except Exception as e:
            print(f"Could not fetch or parse {function_name}: {e}")
            return pd.DataFrame() # Return empty DataFrame on failure

    def fetch_all_data(self):
        """
        Fetches the complete set of required data: overview, income statement,
        balance sheet, and cash flow.
        """
        print("\nFetching data from Alpha Vantage...")
        
        # Note: The free tier has a rate limit of 25 requests per day as of recent updates.
        # Adding a small delay can sometimes help, but you must stay within the daily limit.
        data = {}
        
        # 1. Company Overview (JSON response)
        print(" -> Fetching Company Overview...")
        data['overview'] = self._make_request('OVERVIEW')
        time.sleep(1) # Be respectful of the API rate limits

        # 2. Income Statement (Annual, parsed into DataFrame)
        print(" -> Fetching Annual Income Statement...")
        data['income_statement'] = self._get_financial_statement('INCOME_STATEMENT')
        time.sleep(1)

        # 3. Balance Sheet (Annual, parsed into DataFrame)
        print(" -> Fetching Annual Balance Sheet...")
        data['balance_sheet'] = self._get_financial_statement('BALANCE_SHEET')
        time.sleep(1)

        # 4. Cash Flow (Annual, parsed into DataFrame)
        print(" -> Fetching Annual Cash Flow...")
        data['cash_flow'] = self._get_financial_statement('CASH_FLOW')
        
        print("\n✅ Data fetching complete.")
        return data

# --- Example Usage ---
if __name__ == '__main__':
    API_KEY = load_api_key()
    
    if API_KEY:
        # Example: Get data for Apple Inc.
        ticker_symbol = 'AAPL'
        loader = AlphaVantageLoader(ticker=ticker_symbol, api_key=API_KEY)
        
        stock_data = loader.fetch_all_data()
        
        # --- Display fetched data ---
        if stock_data:
            print("\n--- COMPANY OVERVIEW ---")
            overview = stock_data.get('overview', {})
            if overview:
                print(f"Name: {overview.get('Name')}")
                print(f"Description: {overview.get('Description', 'N/A')[:200]}...")
                print(f"Sector: {overview.get('Sector')}")
                print(f"Market Cap: ${int(overview.get('MarketCapitalization', 0)):,}")
            else:
                print("Could not retrieve company overview.")

            print("\n--- INCOME STATEMENT (First 5 rows) ---")
            income_df = stock_data.get('income_statement')
            if not income_df.empty:
                print(income_df.head())
            else:
                print("Could not retrieve income statement.")

            print("\n--- BALANCE SHEET (First 5 rows) ---")
            balance_df = stock_data.get('balance_sheet')
            if not balance_df.empty:
                print(balance_df.head())
            else:
                print("Could not retrieve balance sheet.")