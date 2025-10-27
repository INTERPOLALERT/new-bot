"""
API Manager v4.0 - API Integration Layer
Manages all external API connections (CoinGecko, Moralis, etc.)
"""

import sys
from pathlib import Path

# CRITICAL FIX: Add src to path
src_path = Path(__file__).parent / 'src'
if src_path.exists() and str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))

import requests
import os
from dotenv import load_dotenv
from typing import Dict, List, Optional

# Load environment variables
load_dotenv()

class APIManager:
    """Manage external API connections"""
    
    def __init__(self):
        # Load API keys from .env or use hardcoded values
        self.coingecko_key = os.getenv('COINGECKO_API_KEY') or 'CG-57CKRSL1ZQZ81A9F7UC1bGMw'
        self.moralis_key = os.getenv('MORALIS_API_KEY') or 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJub25jZSI6IjYyNjYxZWFjLWRiOTAtNDc1MC04OTBjLWUwYjliOTliYTAyOCIsIm9yZ0lkIjoiNDc3OTIxIiwidXNlcklkIjoiNDkxNjg2IiwidHlwZUlkIjoiYWYzMjMzYjMtY2YzNi00ZDBlLWJjZGYtZGY5YTk3MmZjOTdmIiwidHlwZSI6IlBST0pFQ1QiLCJpYXQiOjE3NjE0NDk4NTEsImV4cCI6NDkxNzIwOTg1MX0.Karo35aYvHbcdI80h11M3dS_Gy-rJXoUyrKuMSCPoJE'
        self.etherscan_key = os.getenv('ETHERSCAN_API_KEY') or 'ESYX1V1WG14IWRN835WN38SY74F9ZK17TM'
        self.coinmarketcap_key = os.getenv('COINMARKETCAP_API_KEY') or 'ce90920f7db7465aa31857794d16ca89'
        
        # Price cache
        self.price_cache = {}
        self.cache_duration = 60  # seconds
    
    def get_token_price(self, token_symbol: str) -> float:
        """Get token price in USD"""
        try:
            # Check cache first
            import time
            if token_symbol in self.price_cache:
                cached_time, cached_price = self.price_cache[token_symbol]
                if time.time() - cached_time < self.cache_duration:
                    return cached_price
            
            # Map symbol to CoinGecko ID
            symbol_map = {
                'eth': 'ethereum',
                'bnb': 'binancecoin',
                'pls': 'pulsechain',
                'hex': 'hex',
                'usdt': 'tether',
                'usdc': 'usd-coin'
            }
            
            coin_id = symbol_map.get(token_symbol.lower(), token_symbol.lower())
            
            url = f"https://api.coingecko.com/api/v3/simple/price"
            params = {
                'ids': coin_id,
                'vs_currencies': 'usd',
                'x_cg_demo_api_key': self.coingecko_key
            }
            
            response = requests.get(url, params=params, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                price = data.get(coin_id, {}).get('usd', 0)
                
                # Cache the price
                import time
                self.price_cache[token_symbol] = (time.time(), price)
                
                return price
            
            return 0.0
            
        except Exception as e:
            print(f"Error getting price for {token_symbol}: {e}")
            return 0.0
    
    def get_gas_price(self, network: str = 'ethereum') -> Dict:
        """Get current gas prices"""
        try:
            if network == 'ethereum':
                url = f"https://api.etherscan.io/api"
                params = {
                    'module': 'gastracker',
                    'action': 'gasoracle',
                    'apikey': self.etherscan_key
                }
                
                response = requests.get(url, params=params, timeout=5)
                
                if response.status_code == 200:
                    data = response.json()
                    result = data.get('result', {})
                    
                    return {
                        'safe': int(result.get('SafeGasPrice', 0)),
                        'standard': int(result.get('ProposeGasPrice', 0)),
                        'fast': int(result.get('FastGasPrice', 0))
                    }
            
            return {'safe': 20, 'standard': 50, 'fast': 100}
            
        except Exception as e:
            print(f"Error getting gas price: {e}")
            return {'safe': 20, 'standard': 50, 'fast': 100}
