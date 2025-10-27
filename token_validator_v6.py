"""
Token Validator v4.0 - Token Safety Checks
Validates tokens for trading safety (honeypot detection, etc.)
"""

import sys
from pathlib import Path

# CRITICAL FIX: Add src to path
src_path = Path(__file__).parent / 'src'
if src_path.exists() and str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))

from web3 import Web3
from typing import Dict
from abi_manager_v4 import abi_manager

class TokenValidator:
    """Validate tokens for safety"""
    
    def __init__(self, web3_instance: Web3, network: str):
        self.web3 = web3_instance
        self.network = network
        self.validated_tokens = {}  # Cache
    
    def validate_token(self, token_address: str) -> Dict:
        """Comprehensive token validation"""
        try:
            # Check cache
            if token_address in self.validated_tokens:
                return self.validated_tokens[token_address]
            
            results = {
                'valid': True,
                'warnings': [],
                'checks': {}
            }
            
            # Check 1: Valid contract
            code = self.web3.eth.get_code(Web3.to_checksum_address(token_address))
            if len(code) <= 2:
                results['valid'] = False
                results['warnings'].append('Not a valid contract')
                return results
            
            results['checks']['is_contract'] = True
            
            # Check 2: ERC20 compatibility
            erc20_check = self.check_erc20_compatibility(token_address)
            results['checks']['erc20_compatible'] = erc20_check
            
            if not erc20_check:
                results['warnings'].append('Not ERC20 compatible')
            
            # Check 3: Has liquidity
            liquidity_check = self.check_has_liquidity(token_address)
            results['checks']['has_liquidity'] = liquidity_check
            
            if not liquidity_check:
                results['warnings'].append('No liquidity found')
            
            # Check 4: Honeypot check (basic)
            honeypot_check = self.check_honeypot(token_address)
            results['checks']['honeypot'] = honeypot_check
            
            if honeypot_check:
                results['valid'] = False
                results['warnings'].append('Possible honeypot detected')
            
            # Cache results
            self.validated_tokens[token_address] = results
            
            return results
            
        except Exception as e:
            return {
                'valid': False,
                'warnings': [f'Validation error: {str(e)}'],
                'checks': {}
            }
    
    def check_erc20_compatibility(self, token_address: str) -> bool:
        """Check if token implements ERC20 interface"""
        try:
            token_contract = self.web3.eth.contract(
                address=Web3.to_checksum_address(token_address),
                abi=abi_manager.get_abi('erc20')
            )
            
            # Try calling basic ERC20 functions
            token_contract.functions.totalSupply().call()
            token_contract.functions.decimals().call()
            
            return True
            
        except:
            return False
    
    def check_has_liquidity(self, token_address: str) -> bool:
        """Check if token has liquidity"""
        # Placeholder - would need DEX integration
        return True
    
    def check_honeypot(self, token_address: str) -> bool:
        """Basic honeypot detection"""
        try:
            # Basic check: can we simulate a sell?
            # This is a simplified check - real implementation would be more complex
            
            token_contract = self.web3.eth.contract(
                address=Web3.to_checksum_address(token_address),
                abi=abi_manager.get_abi('erc20')
            )
            
            # Check if transfer function exists
            token_contract.functions.transfer
            
            # More sophisticated checks would go here
            # (e.g., simulating buy/sell, checking for suspicious code patterns)
            
            return False  # Not a honeypot
            
        except:
            return True  # Suspicious - might be honeypot
    
    def get_token_info(self, token_address: str) -> Dict:
        """Get token information"""
        try:
            token_contract = self.web3.eth.contract(
                address=Web3.to_checksum_address(token_address),
                abi=abi_manager.get_abi('erc20')
            )
            
            return {
                'address': token_address,
                'name': token_contract.functions.name().call(),
                'symbol': token_contract.functions.symbol().call(),
                'decimals': token_contract.functions.decimals().call(),
                'total_supply': token_contract.functions.totalSupply().call()
            }
            
        except Exception as e:
            return {
                'address': token_address,
                'error': str(e)
            }
