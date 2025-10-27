"""
Swap Executor v4.0 - Real On-Chain Swap Execution
Handles actual blockchain transactions with proper error handling
"""

import sys
from pathlib import Path

# CRITICAL FIX: Add src to path
src_path = Path(__file__).parent / 'src'
if src_path.exists() and str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))

from web3 import Web3
from eth_account import Account
from typing import Dict, Optional, List
import time
import json

try:
    from dex_router_v4 import DEXRouter
    from slippage_calculator_v4 import SlippageCalculator
    from transaction_manager_v4 import TransactionManager
    from abi_manager_v4 import abi_manager
except:
    # Modules will be available after backend_modules_v4.bat is run
    pass

class SwapExecutor:
    """Execute real swaps on DEXs with proper safety checks"""
    
    def __init__(self, web3_instance: Web3, network: str, wallet_manager=None):
        self.web3 = web3_instance
        self.network = network
        self.wallet_manager = wallet_manager
        
        # Initialize components
        try:
            self.dex_router = DEXRouter(web3_instance, network)
            self.slippage_calc = SlippageCalculator(web3_instance, network)
            self.tx_manager = TransactionManager(web3_instance, network)
        except:
            # Components may not be available yet
            self.dex_router = None
            self.slippage_calc = None
            self.tx_manager = None
        
        self.abi_manager = abi_manager
        
        # Transaction history
        self.executed_swaps = []
        
    def approve_token(
        self,
        token_address: str,
        spender_address: str,
        amount: int,
        private_key: str
    ) -> Dict:
        """Approve token spending"""
        try:
            # Get account
            account = Account.from_key(private_key)
            sender = account.address
            
            # Get token contract
            token_abi = self.abi_manager.get_abi('erc20')
            token_contract = self.web3.eth.contract(
                address=Web3.to_checksum_address(token_address),
                abi=token_abi
            )
            
            # Check current allowance
            current_allowance = token_contract.functions.allowance(
                Web3.to_checksum_address(sender),
                Web3.to_checksum_address(spender_address)
            ).call()
            
            if current_allowance >= amount:
                return {
                    'success': True,
                    'message': 'Already approved',
                    'tx_hash': None
                }
            
            # Build approval transaction
            nonce = self.web3.eth.get_transaction_count(sender)
            gas_price = self.web3.eth.gas_price
            
            tx = token_contract.functions.approve(
                Web3.to_checksum_address(spender_address),
                amount
            ).build_transaction({
                'from': sender,
                'nonce': nonce,
                'gas': 100000,
                'gasPrice': gas_price,
                'chainId': self.web3.eth.chain_id
            })
            
            # Sign and send
            signed_tx = self.web3.eth.account.sign_transaction(tx, private_key)
            tx_hash = self.web3.eth.send_raw_transaction(signed_tx.raw_transaction)
            
            # Wait for confirmation
            receipt = self.web3.eth.wait_for_transaction_receipt(tx_hash, timeout=180)
            
            if receipt['status'] == 1:
                return {
                    'success': True,
                    'tx_hash': tx_hash.hex(),
                    'message': 'Approval successful'
                }
            else:
                return {
                    'success': False,
                    'error': 'Approval transaction reverted',
                    'tx_hash': tx_hash.hex()
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Approval failed: {str(e)}'
            }
    
    def execute_swap(
        self,
        dex: str,
        token_in: str,
        token_out: str,
        amount_in: int,
        amount_out_min: int,
        private_key: str,
        slippage_percent: float = 0.5,
        deadline: int = None,
        gas_multiplier: float = 1.2
    ) -> Dict:
        """Execute a swap on-chain"""
        try:
            # Get account
            account = Account.from_key(private_key)
            sender = account.address
            
            print(f"🔄 Executing swap on {dex}")
            print(f"   From: {token_in}")
            print(f"   To: {token_out}")
            print(f"   Amount In: {amount_in}")
            print(f"   Min Out: {amount_out_min}")
            
            # Step 1: Approve token if needed (not for native token)
            if token_in != 'native':
                router_address = self.dex_router.network_config.get('dexs', {}).get(dex, {}).get('router')
                if not router_address:
                    return {'success': False, 'error': f'Router not found for {dex}'}
                
                print(f"   ✓ Approving token...")
                approval_result = self.approve_token(
                    token_in,
                    router_address,
                    amount_in,
                    private_key
                )
                
                if not approval_result['success']:
                    return {
                        'success': False,
                        'error': f"Token approval failed: {approval_result.get('error')}",
                        'stage': 'approval'
                    }
                
                print(f"   ✓ Token approved")
            
            # Step 2: Calculate slippage protection
            if self.slippage_calc:
                slippage_result = self.slippage_calc.calculate_slippage(
                    dex, token_in, token_out, amount_in, slippage_percent
                )
                
                if slippage_result['success']:
                    amount_out_min = slippage_result['min_amount_out']
                    print(f"   ✓ Slippage protection: {slippage_percent}%")
            
            # Step 3: Build swap transaction
            print(f"   ✓ Building transaction...")
            
            if deadline is None:
                deadline = int(time.time()) + 600  # 10 minutes
            
            swap_tx_data = self.dex_router.build_swap_transaction(
                dex=dex,
                token_in=token_in,
                token_out=token_out,
                amount_in=amount_in,
                amount_out_min=amount_out_min,
                recipient=sender,
                deadline=deadline
            )
            
            if not swap_tx_data['success']:
                return {
                    'success': False,
                    'error': f"Failed to build transaction: {swap_tx_data.get('error')}",
                    'stage': 'build_tx'
                }
            
            tx = swap_tx_data['transaction']
            
            # Apply gas multiplier
            tx['gas'] = int(tx['gas'] * gas_multiplier)
            
            print(f"   ✓ Transaction built")
            print(f"   Gas Limit: {tx['gas']}")
            print(f"   Gas Price: {Web3.from_wei(tx['gasPrice'], 'gwei')} Gwei")
            
            # Step 4: Sign transaction
            print(f"   ✓ Signing transaction...")
            signed_tx = self.web3.eth.account.sign_transaction(tx, private_key)
            
            # Step 5: Send transaction
            print(f"   ✓ Sending transaction...")
            tx_hash = self.web3.eth.send_raw_transaction(signed_tx.raw_transaction)
            tx_hash_hex = tx_hash.hex()
            
            print(f"   ✓ Transaction sent: {tx_hash_hex}")
            print(f"   ⏳ Waiting for confirmation...")
            
            # Step 6: Wait for confirmation
            receipt = self.web3.eth.wait_for_transaction_receipt(tx_hash, timeout=180)
            
            # Step 7: Check status
            if receipt['status'] == 1:
                gas_used = receipt['gasUsed']
                gas_cost = gas_used * tx['gasPrice']
                
                result = {
                    'success': True,
                    'tx_hash': tx_hash_hex,
                    'block_number': receipt['blockNumber'],
                    'gas_used': gas_used,
                    'gas_cost_wei': gas_cost,
                    'gas_cost_native': Web3.from_wei(gas_cost, 'ether'),
                    'from_token': token_in,
                    'to_token': token_out,
                    'amount_in': amount_in,
                    'amount_out_min': amount_out_min,
                    'timestamp': int(time.time())
                }
                
                print(f"   ✅ SWAP SUCCESSFUL!")
                print(f"   Gas Used: {gas_used}")
                print(f"   Gas Cost: {Web3.from_wei(gas_cost, 'ether')} {self.network.upper()}")
                
                # Save to history
                self.executed_swaps.append(result)
                
                return result
            else:
                return {
                    'success': False,
                    'error': 'Transaction reverted on-chain',
                    'tx_hash': tx_hash_hex,
                    'stage': 'execution'
                }
                
        except Exception as e:
            error_msg = str(e)
            print(f"   ❌ Swap failed: {error_msg}")
            
            return {
                'success': False,
                'error': error_msg,
                'stage': 'unknown'
            }
    
    def get_expected_output(
        self,
        dex: str,
        token_in: str,
        token_out: str,
        amount_in: int
    ) -> Dict:
        """Get expected output amount for a swap"""
        try:
            path = self.dex_router.build_swap_path(token_in, token_out)
            amounts = self.dex_router.get_amounts_out(dex, amount_in, path)
            
            if amounts and len(amounts) > 0:
                return {
                    'success': True,
                    'expected_output': amounts[-1],
                    'path': path,
                    'amounts': amounts
                }
            else:
                return {
                    'success': False,
                    'error': 'Could not get expected output'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def simulate_swap(
        self,
        dex: str,
        token_in: str,
        token_out: str,
        amount_in: int,
        sender: str
    ) -> Dict:
        """Simulate a swap without executing it"""
        try:
            # Build transaction
            swap_tx_data = self.dex_router.build_swap_transaction(
                dex=dex,
                token_in=token_in,
                token_out=token_out,
                amount_in=amount_in,
                amount_out_min=0,  # No slippage for simulation
                recipient=sender
            )
            
            if not swap_tx_data['success']:
                return {
                    'success': False,
                    'error': swap_tx_data.get('error')
                }
            
            tx = swap_tx_data['transaction']
            
            # Try to call the transaction (simulation)
            try:
                self.web3.eth.call(tx)
                
                # Get expected output
                output_result = self.get_expected_output(dex, token_in, token_out, amount_in)
                
                return {
                    'success': True,
                    'simulation': 'passed',
                    'estimated_gas': tx['gas'],
                    'gas_price': tx['gasPrice'],
                    'expected_output': output_result.get('expected_output', 0)
                }
            except Exception as call_error:
                return {
                    'success': False,
                    'simulation': 'failed',
                    'error': str(call_error)
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_swap_history(self, limit: int = 100) -> List[Dict]:
        """Get recent swap history"""
        return self.executed_swaps[-limit:]
    
    def estimate_swap_cost(
        self,
        dex: str,
        token_in: str,
        token_out: str,
        amount_in: int
    ) -> Dict:
        """Estimate total cost of a swap"""
        try:
            # Get expected output
            output_result = self.get_expected_output(dex, token_in, token_out, amount_in)
            
            if not output_result['success']:
                return output_result
            
            # Estimate gas
            gas_limit = self.dex_router.estimate_gas_for_swap(
                dex, token_in, token_out, amount_in, 
                output_result['expected_output'], 
                '0x0000000000000000000000000000000000000000', 
                int(time.time()) + 600
            )
            
            gas_price = self.web3.eth.gas_price
            gas_cost = gas_limit * gas_price
            
            return {
                'success': True,
                'expected_output': output_result['expected_output'],
                'gas_limit': gas_limit,
                'gas_price': gas_price,
                'gas_cost_wei': gas_cost,
                'gas_cost_native': Web3.from_wei(gas_cost, 'ether'),
                'path': output_result['path']
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
