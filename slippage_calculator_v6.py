"""
Slippage Calculator v4.0 - Dynamic Slippage Protection
Calculates optimal slippage based on liquidity and market conditions
"""

import sys
from pathlib import Path

# CRITICAL FIX: Add src to path
src_path = Path(__file__).parent / 'src'
if src_path.exists() and str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))

from web3 import Web3
from typing import Dict

try:
    from dex_router_v4 import DEXRouter
except:
    pass

class SlippageCalculator:
    """Calculate dynamic slippage based on liquidity"""
    
    def __init__(self, web3_instance: Web3, network: str):
        self.web3 = web3_instance
        self.network = network
        
        try:
            self.dex_router = DEXRouter(web3_instance, network)
        except:
            self.dex_router = None
    
    def calculate_slippage(
        self,
        dex: str,
        token_in: str,
        token_out: str,
        amount_in: int,
        slippage_percent: float = 0.5
    ) -> Dict:
        """Calculate minimum output with slippage protection"""
        try:
            # Get expected output
            path = self.dex_router.build_swap_path(token_in, token_out)
            amounts = self.dex_router.get_amounts_out(dex, amount_in, path)
            
            if not amounts or len(amounts) == 0:
                return {
                    'success': False,
                    'error': 'Could not get expected amounts'
                }
            
            expected_output = amounts[-1]
            
            # Calculate minimum output with slippage
            slippage_multiplier = 1 - (slippage_percent / 100)
            min_amount_out = int(expected_output * slippage_multiplier)
            
            return {
                'success': True,
                'expected_output': expected_output,
                'min_amount_out': min_amount_out,
                'slippage_percent': slippage_percent,
                'path': path
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def estimate_price_impact(
        self,
        dex: str,
        token_a: str,
        token_b: str,
        amount_in: int
    ) -> Dict:
        """Estimate price impact of a trade"""
        try:
            # Check liquidity
            liquidity = self.dex_router.check_liquidity(dex, token_a, token_b)
            
            if not liquidity.get('has_liquidity'):
                return {
                    'success': False,
                    'error': 'No liquidity found'
                }
            
            reserve0 = liquidity['reserve0']
            reserve1 = liquidity['reserve1']
            
            # Calculate price impact
            # Impact = (amount_in / reserve_in) * 100
            price_impact = (amount_in / reserve0) * 100
            
            return {
                'success': True,
                'price_impact_percent': price_impact,
                'reserve0': reserve0,
                'reserve1': reserve1
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
