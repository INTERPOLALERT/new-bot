"""
DEX Router v4.0 - Universal Router for All DEX Protocols
Handles PulseX, Uniswap V2/V3, PancakeSwap, SushiSwap, and more
"""

import sys
from pathlib import Path

# CRITICAL FIX: Add src to path
src_path = Path(__file__).parent / 'src'
if src_path.exists() and str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))

from web3 import Web3
from typing import Dict, List, Optional, Tuple
import json
import time
from abi_manager_v4 import abi_manager

class DEXRouter:
    """Universal DEX router for all supported protocols"""
    
    def __init__(self, web3_instance: Web3, network: str):
        self.web3 = web3_instance
        self.network = network
        self.abi_manager = abi_manager
        
        # Load network configuration
        self.network_config = self.load_network_config(network)
        
        # Router contracts cache
        self.routers = {}
        self.factories = {}
        
    def load_network_config(self, network: str) -> Dict:
        """Load network configuration from networks_v4.json"""
        try:
            networks_file = Path(__file__).parent / 'networks_v4.json'
            if networks_file.exists():
                with open(networks_file, 'r') as f:
                    all_networks = json.load(f)
                    return all_networks.get(network, {})
        except Exception as e:
            print(f"Error loading network config: {e}")
        
        # Fallback to basic config
        return self.get_default_config(network)
    
    def get_default_config(self, network: str) -> Dict:
        """Get default configuration if file not found"""
        configs = {
            'pulsechain': {
                'chain_id': 369,
                'wrapped_token': '0xA1077a294dDE1B09bB078844df40758a5D0f9a27',
                'dexs': {
                    'pulsex_v2': {
                        'router': '0x165C3410fC91EF562C50559f7d2289fEbed552d9',
                        'type': 'uniswap_v2'
                    }
                }
            },
            'ethereum': {
                'chain_id': 1,
                'wrapped_token': '0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2',
                'dexs': {
                    'uniswap_v2': {
                        'router': '0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D',
                        'type': 'uniswap_v2'
                    }
                }
            },
            'bsc': {
                'chain_id': 56,
                'wrapped_token': '0xbb4CdB9CBd36B01bD1cBaEBF2De08d9173bc095c',
                'dexs': {
                    'pancakeswap_v2': {
                        'router': '0x10ED43C718714eb63d5aA57B78B54704E256024E',
                        'type': 'uniswap_v2'
                    }
                }
            }
        }
        return configs.get(network, configs['ethereum'])
    
    def get_router_contract(self, dex: str):
        """Get router contract instance"""
        if dex in self.routers:
            return self.routers[dex]
        
        dex_config = self.network_config.get('dexs', {}).get(dex, {})
        if not dex_config:
            raise ValueError(f"DEX {dex} not found in {self.network} configuration")
        
        router_address = dex_config['router']
        router_type = dex_config['type']
        
        # Get appropriate ABI
        if router_type == 'uniswap_v2':
            abi = self.abi_manager.get_abi('uniswap_v2_router')
        elif router_type == 'uniswap_v3':
            abi = self.abi_manager.get_abi('uniswap_v3_router')
        else:
            abi = self.abi_manager.get_abi('uniswap_v2_router')  # Default to V2
        
        contract = self.web3.eth.contract(
            address=Web3.to_checksum_address(router_address),
            abi=abi
        )
        
        self.routers[dex] = contract
        return contract
    
    def get_amounts_out(self, dex: str, amount_in: int, path: List[str]) -> List[int]:
        """Get expected output amounts for a swap"""
        try:
            router = self.get_router_contract(dex)
            
            # Convert addresses to checksum
            checksum_path = [Web3.to_checksum_address(addr) for addr in path]
            
            # Call getAmountsOut
            amounts = router.functions.getAmountsOut(amount_in, checksum_path).call()
            
            return amounts
            
        except Exception as e:
            print(f"Error getting amounts out: {e}")
            return []
    
    def build_swap_path(self, token_in: str, token_out: str, wrapped_token: str = None) -> List[str]:
        """Build optimal swap path"""
        # Convert to checksum
        token_in = Web3.to_checksum_address(token_in) if token_in != 'native' else token_in
        token_out = Web3.to_checksum_address(token_out) if token_out != 'native' else token_out
        
        if not wrapped_token:
            wrapped_token = self.network_config.get('wrapped_token', self.network_config.get('wrapped_address'))
        
        wrapped_token = Web3.to_checksum_address(wrapped_token)
        
        # Direct path if possible
        if token_in != 'native' and token_out != 'native':
            # Try direct swap first
            return [token_in, token_out]
        
        # Handle native token swaps
        if token_in == 'native':
            if token_out == wrapped_token:
                return [wrapped_token, token_out]
            return [wrapped_token, token_out]
        
        if token_out == 'native':
            if token_in == wrapped_token:
                return [token_in, wrapped_token]
            return [token_in, wrapped_token]
        
        # Multi-hop through wrapped native token
        return [token_in, wrapped_token, token_out]
    
    def estimate_gas_for_swap(
        self,
        dex: str,
        token_in: str,
        token_out: str,
        amount_in: int,
        amount_out_min: int,
        recipient: str,
        deadline: int
    ) -> int:
        """Estimate gas for a swap transaction"""
        try:
            router = self.get_router_contract(dex)
            path = self.build_swap_path(token_in, token_out)
            
            # Build transaction for estimation
            if token_in == 'native':
                # swapExactETHForTokens
                tx = router.functions.swapExactETHForTokens(
                    amount_out_min,
                    path,
                    Web3.to_checksum_address(recipient),
                    deadline
                ).build_transaction({
                    'from': Web3.to_checksum_address(recipient),
                    'value': amount_in,
                    'gas': 300000,  # Temporary for estimation
                    'gasPrice': self.web3.eth.gas_price
                })
            elif token_out == 'native':
                # swapExactTokensForETH
                tx = router.functions.swapExactTokensForETH(
                    amount_in,
                    amount_out_min,
                    path,
                    Web3.to_checksum_address(recipient),
                    deadline
                ).build_transaction({
                    'from': Web3.to_checksum_address(recipient),
                    'gas': 300000,
                    'gasPrice': self.web3.eth.gas_price
                })
            else:
                # swapExactTokensForTokens
                tx = router.functions.swapExactTokensForTokens(
                    amount_in,
                    amount_out_min,
                    path,
                    Web3.to_checksum_address(recipient),
                    deadline
                ).build_transaction({
                    'from': Web3.to_checksum_address(recipient),
                    'gas': 300000,
                    'gasPrice': self.web3.eth.gas_price
                })
            
            # Estimate gas
            estimated_gas = self.web3.eth.estimate_gas(tx)
            
            # Add 20% buffer
            return int(estimated_gas * 1.2)
            
        except Exception as e:
            print(f"Error estimating gas: {e}")
            # Return default gas limit based on swap type
            if token_in == 'native' or token_out == 'native':
                return 250000
            else:
                return 300000
    
    def build_swap_transaction(
        self,
        dex: str,
        token_in: str,
        token_out: str,
        amount_in: int,
        amount_out_min: int,
        recipient: str,
        deadline: int = None,
        gas_price: int = None,
        gas_limit: int = None,
        nonce: int = None
    ) -> Dict:
        """Build swap transaction ready for signing"""
        try:
            router = self.get_router_contract(dex)
            path = self.build_swap_path(token_in, token_out)
            
            if deadline is None:
                deadline = int(time.time()) + 600  # 10 minutes
            
            if gas_price is None:
                gas_price = self.web3.eth.gas_price
            
            if nonce is None:
                nonce = self.web3.eth.get_transaction_count(Web3.to_checksum_address(recipient))
            
            # Estimate gas if not provided
            if gas_limit is None:
                gas_limit = self.estimate_gas_for_swap(
                    dex, token_in, token_out, amount_in, amount_out_min, recipient, deadline
                )
            
            # Build transaction based on token types
            if token_in == 'native':
                # swapExactETHForTokens
                tx = router.functions.swapExactETHForTokens(
                    amount_out_min,
                    path,
                    Web3.to_checksum_address(recipient),
                    deadline
                ).build_transaction({
                    'from': Web3.to_checksum_address(recipient),
                    'value': amount_in,
                    'gas': gas_limit,
                    'gasPrice': gas_price,
                    'nonce': nonce,
                    'chainId': self.network_config.get('chain_id', 1)
                })
            elif token_out == 'native':
                # swapExactTokensForETH
                tx = router.functions.swapExactTokensForETH(
                    amount_in,
                    amount_out_min,
                    path,
                    Web3.to_checksum_address(recipient),
                    deadline
                ).build_transaction({
                    'from': Web3.to_checksum_address(recipient),
                    'gas': gas_limit,
                    'gasPrice': gas_price,
                    'nonce': nonce,
                    'chainId': self.network_config.get('chain_id', 1)
                })
            else:
                # swapExactTokensForTokens
                tx = router.functions.swapExactTokensForTokens(
                    amount_in,
                    amount_out_min,
                    path,
                    Web3.to_checksum_address(recipient),
                    deadline
                ).build_transaction({
                    'from': Web3.to_checksum_address(recipient),
                    'gas': gas_limit,
                    'gasPrice': gas_price,
                    'nonce': nonce,
                    'chainId': self.network_config.get('chain_id', 1)
                })
            
            return {
                'success': True,
                'transaction': tx,
                'path': path,
                'estimated_gas': gas_limit,
                'gas_price': gas_price
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'transaction': None
            }
    
    def get_best_dex_for_swap(
        self,
        token_in: str,
        token_out: str,
        amount_in: int
    ) -> Tuple[str, int]:
        """Find DEX with best price for swap"""
        best_dex = None
        best_amount_out = 0
        
        path = self.build_swap_path(token_in, token_out)
        
        for dex_name in self.network_config.get('dexs', {}).keys():
            try:
                amounts = self.get_amounts_out(dex_name, amount_in, path)
                if amounts and amounts[-1] > best_amount_out:
                    best_amount_out = amounts[-1]
                    best_dex = dex_name
            except Exception as e:
                print(f"Error checking {dex_name}: {e}")
                continue
        
        return best_dex, best_amount_out
    
    def check_liquidity(self, dex: str, token_a: str, token_b: str) -> Dict:
        """Check liquidity for a token pair"""
        try:
            # Get factory contract
            dex_config = self.network_config.get('dexs', {}).get(dex, {})
            factory_address = dex_config.get('factory')
            
            if not factory_address:
                return {'has_liquidity': False, 'error': 'Factory not configured'}
            
            factory_abi = self.abi_manager.get_abi('uniswap_v2_factory')
            factory = self.web3.eth.contract(
                address=Web3.to_checksum_address(factory_address),
                abi=factory_abi
            )
            
            # Get pair address
            pair_address = factory.functions.getPair(
                Web3.to_checksum_address(token_a),
                Web3.to_checksum_address(token_b)
            ).call()
            
            if pair_address == '0x0000000000000000000000000000000000000000':
                return {'has_liquidity': False, 'pair': None}
            
            # Get reserves
            pair_abi = self.abi_manager.get_abi('uniswap_v2_pair')
            pair = self.web3.eth.contract(
                address=Web3.to_checksum_address(pair_address),
                abi=pair_abi
            )
            
            reserves = pair.functions.getReserves().call()
            token0 = pair.functions.token0().call()
            token1 = pair.functions.token1().call()
            
            return {
                'has_liquidity': True,
                'pair': pair_address,
                'reserve0': reserves[0],
                'reserve1': reserves[1],
                'token0': token0,
                'token1': token1
            }
            
        except Exception as e:
            return {
                'has_liquidity': False,
                'error': str(e)
            }
    
    def get_default_dex(self) -> str:
        """Get default DEX for the network"""
        dexs = self.network_config.get('dexs', {})
        
        # Priority order
        priority = [
            'pulsex_v2', 'pulsex_v1',  # PulseChain
            'uniswap_v2', 'uniswap_v3',  # Ethereum
            'pancakeswap_v2',  # BSC
            'quickswap',  # Polygon
            'traderjoe'  # Avalanche
        ]
        
        for dex in priority:
            if dex in dexs:
                return dex
        
        # Return first available
        return list(dexs.keys())[0] if dexs else None
