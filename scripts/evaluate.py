from deep_value import AlphaVantageLoader, load_api_key
import os

# Simple test script 
CONFIG_PATH = os.path.join(os.path.dirname(__file__), '..', 'config', 'config.yaml')

API_KEY = load_api_key(CONFIG_PATH)

if API_KEY:
    loader = AlphaVantageLoader(ticker='MSFT', api_key=API_KEY)
    data = loader.fetch_all_data()
    print(data['overview'].get('Name'))
