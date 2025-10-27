"""
DEX Trading Bot v6.0 - Main Bot Logic
FIXED: WPLS hex string error - Token address conversion bug
FIXED: Dictionary changed size during iteration bug
Enhanced with real DEX integration and state persistence
COMPLETE: 26 PulseChain tokens supported
"""

import sys
from pathlib import Path

# CRITICAL FIX: Add src to path
src_path = Path(__file__).parent / 'src'
if src_path.exists() and str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))

from web3 import Web3
from typing import Dict, List, Optional
import time
import threading
from datetime import datetime
import json

# Import backend modules
try:
    from backend_modules_v6 import BackendModules
except ImportError:
    print("❌ backend_modules_v6.py not found!")
    BackendModules = None

# Import opportunity scanner
try:
    from opportunity_scanner_v6 import OpportunityScanner
except ImportError:
    print("⚠️  opportunity_scanner_v6.py not found - active scanning disabled")
    OpportunityScanner = None

class TradingBotV6:
    """Main trading bot logic with dictionary iteration fix"""
    
    def __init__(self, network: str = 'pulsechain'):
        self.network = network
        self.web3 = None
        self.backend = None
        
        # Bot state
        self.running = False
        self.paused = False
        self.mode = 'simulation'  # simulation, paper, live
        
        # Trading state
        self.open_positions = {}  # FIXED: Will use snapshots before iteration
        self.closed_positions = []
        self.recent_trades = []
        
        # Balance tracking
        self.simulation_balance = 10000.0  # USD
        self.paper_balance = 10000.0  # USD
        self.trading_balance = 1000.0  # USD - max amount to trade with
        
        # Performance metrics
        self.total_profit = 0.0
        self.total_trades = 0
        self.winning_trades = 0
        self.losing_trades = 0
        
        # Strategy settings
        self.enabled_strategies = []
        self.strategy_settings = {}
        
        # Risk management
        self.max_position_size_percent = 0.05  # 5% max per trade
        self.stop_loss_percent = 0.05  # 5% stop loss
        self.take_profit_percent = 0.10  # 10% take profit
        self.max_daily_loss_percent = 0.10  # 10% max daily loss
        
        # Threading
        self.bot_thread = None
        self.stop_event = threading.Event()
        
        # Opportunity scanner
        self.scanner = None
        
        # Initialize Web3 and backend
        self.initialize_web3()
    
    def initialize_web3(self):
        """Initialize Web3 connection"""
        try:
            # Load network config
            networks_file = Path(__file__).parent / 'networks_v6.json'
            if networks_file.exists():
                with open(networks_file, 'r') as f:
                    networks = json.load(f)
                    network_config = networks.get(self.network, {})
                    
                    # Get RPC URL
                    rpcs = network_config.get('rpcs', [])
                    if rpcs:
                        rpc_url = rpcs[0]
                        self.web3 = Web3(Web3.HTTPProvider(rpc_url))
                        
                        if self.web3.is_connected():
                            print(f"✅ Connected to {self.network}")
                            
                            # Initialize backend modules
                            if BackendModules:
                                self.backend = BackendModules(self.web3, self.network)
                                print("✅ Backend modules initialized")
                            
                            # Initialize opportunity scanner
                            if OpportunityScanner:
                                self.scanner = OpportunityScanner(self.web3, self.network)
                                print("✅ Opportunity scanner initialized")
                            
                            return True
            
            print(f"⚠️  Could not connect to {self.network}")
            return False
            
        except Exception as e:
            print(f"❌ Web3 initialization error: {e}")
            return False
    
    def start_bot(self):
        """Start the trading bot"""
        if self.running:
            return {'success': False, 'error': 'Bot is already running'}
        
        try:
            self.running = True
            self.stop_event.clear()
            
            # Start bot thread
            self.bot_thread = threading.Thread(target=self._bot_loop, daemon=True)
            self.bot_thread.start()
            
            return {'success': True, 'message': 'Bot started successfully'}
            
        except Exception as e:
            self.running = False
            return {'success': False, 'error': str(e)}
    
    def stop_bot(self):
        """Stop the trading bot"""
        if not self.running:
            return {'success': False, 'error': 'Bot is not running'}
        
        try:
            self.running = False
            self.stop_event.set()
            
            # Wait for thread to finish
            if self.bot_thread:
                self.bot_thread.join(timeout=5)
            
            # Save state
            if self.backend and self.backend.state_manager:
                self.backend.state_manager.save_state()
            
            return {'success': True, 'message': 'Bot stopped successfully'}
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def _bot_loop(self):
        """Main bot loop - runs in separate thread"""
        print("🤖 Bot loop started")
        
        while self.running and not self.stop_event.is_set():
            try:
                if not self.paused:
                    # Main trading logic
                    self._execute_trading_cycle()
                
                # Sleep between cycles
                time.sleep(5)
                
            except Exception as e:
                print(f"❌ Error in bot loop: {e}")
                time.sleep(10)  # Wait longer on error
        
        print("🤖 Bot loop stopped")
    
    def _execute_trading_cycle(self):
        """Execute one trading cycle"""
        try:
            # Update positions - FIXED: Use snapshot to avoid dictionary size change
            self._update_positions_safe()
            
            # ACTIVE SCANNING: Look for trading opportunities
            if self.scanner:
                opportunities = self.scanner.scan_for_opportunities()
                
                # Process found opportunities
                if opportunities:
                    for opp in opportunities:
                        # Check if we should execute this opportunity
                        risk_settings = {
                            'min_profit_usd': 3,  # Lowered for testing - more trades!
                            'min_confidence': 'medium',
                            'enabled_opportunity_types': ['arbitrage', 'momentum', 'whale_activity']
                        }
                        
                        if self.scanner.should_execute_opportunity(opp, risk_settings):
                            print(f"✅ {self.scanner.format_opportunity(opp)}")
                            self._execute_opportunity(opp)
                
                # Clean up old opportunities
                self.scanner.clear_old_opportunities()
            
            # Check for trading opportunities (legacy)
            if len(self.enabled_strategies) > 0:
                self._check_strategies()
            
            # Auto-save state every cycle
            if self.backend and self.backend.state_manager:
                self.backend.state_manager.save_state()
            
        except Exception as e:
            print(f"Error in trading cycle: {e}")
    
    def _update_positions_safe(self):
        """
        CRITICAL FIX: Update positions without dictionary size change error
        Creates snapshot before iterating to avoid 'dictionary changed size during iteration'
        """
        try:
            # Create snapshot of position IDs - THIS IS THE FIX!
            position_ids = list(self.open_positions.keys())
            
            # Now iterate over the snapshot, not the dict itself
            for position_id in position_ids:
                # Check if position still exists (might have been closed)
                if position_id not in self.open_positions:
                    continue
                
                position = self.open_positions[position_id]
                
                # Update current price
                current_price = self._get_token_price(position['token'])
                position['current_price'] = current_price
                
                # Calculate P&L
                entry_price = position['entry_price']
                pnl_percent = ((current_price - entry_price) / entry_price) * 100
                position['pnl_percent'] = pnl_percent
                
                # Calculate USD P&L
                position_value = position['amount'] * current_price
                entry_value = position['amount'] * entry_price
                pnl_usd = position_value - entry_value
                position['pnl'] = pnl_usd
                
                # Check stop loss / take profit
                if pnl_percent <= -self.stop_loss_percent:
                    self._close_position(position_id, reason='stop_loss')
                elif pnl_percent >= self.take_profit_percent:
                    self._close_position(position_id, reason='take_profit')
                
        except Exception as e:
            print(f"Error updating positions: {e}")
    
    def _check_strategies(self):
        """Check all enabled strategies for opportunities"""
        try:
            for strategy in self.enabled_strategies:
                if strategy == 'arbitrage':
                    self._check_arbitrage()
                elif strategy == 'yield_farming':
                    self._check_yield_farming()
                # Add more strategies as needed
                
        except Exception as e:
            print(f"Error checking strategies: {e}")
    
    def _execute_opportunity(self, opp: Dict):
        """Execute a trading opportunity"""
        try:
            print(f"🎯 Executing opportunity: {opp['type']}")
            
            # RESPECT TRADING BALANCE SETTING
            max_trade_size = self.trading_balance * self.max_position_size_percent
            
            # Determine trade size based on mode
            if self.mode == 'simulation':
                trade_amount = min(max_trade_size, self.simulation_balance * 0.01)
            elif self.mode == 'paper':
                trade_amount = min(max_trade_size, self.paper_balance * 0.01)
            else:  # live
                trade_amount = max_trade_size
                # LIVE MODE: Check actual wallet balance first
                try:
                    if self.backend and self.backend.wallet_manager:
                        wallet_info = self.backend.wallet_manager.get_wallet_info()
                        if wallet_info.get('total_value_usd', 0) < trade_amount:
                            print(f"❌ Insufficient wallet balance for ${trade_amount:.2f} trade")
                            return {'success': False, 'error': 'Insufficient balance'}
                except:
                    pass  # Continue in live mode even if check fails
            
            # Execute based on opportunity type
            if opp['type'] == 'arbitrage':
                result = self._execute_arbitrage(opp, trade_amount)
            elif opp['type'] == 'momentum':
                result = self._execute_momentum_trade(opp, trade_amount)
            elif opp['type'] == 'whale_activity':
                result = self._execute_whale_follow(opp, trade_amount)
            else:
                result = {'success': False, 'error': 'Unknown opportunity type'}
            
            # Update balance
            if result['success']:
                profit = result.get('profit', 0)
                
                if self.mode == 'simulation':
                    self.simulation_balance += profit
                elif self.mode == 'paper':
                    self.paper_balance += profit
                
                # Update stats
                self.total_profit += profit
                self.total_trades += 1
                
                if profit > 0:
                    self.winning_trades += 1
                else:
                    self.losing_trades += 1
                
                print(f"✅ Trade executed! Profit: ${profit:.2f} | New balance: ${self.simulation_balance if self.mode == 'simulation' else self.paper_balance:.2f}")
            else:
                print(f"❌ Trade failed: {result.get('error')}")
            
            return result
            
        except Exception as e:
            print(f"Error executing opportunity: {e}")
            return {'success': False, 'error': str(e)}
    
    def _check_wallet_balance_for_trade(self, amount: float) -> bool:
        """Check if wallet has sufficient balance for trade"""
        try:
            if not self.backend or not self.backend.wallet_manager:
                return False
            
            wallet_info = self.backend.wallet_manager.get_wallet_info()
            if not wallet_info.get('connected'):
                print("❌ Wallet not connected")
                return False
            
            # Check native balance (PLS, ETH, BNB, etc.)
            native_balance_usd = wallet_info.get('total_value_usd', 0)
            
            if native_balance_usd < amount:
                print(f"❌ Insufficient balance: ${native_balance_usd:.2f} < ${amount:.2f}")
                return False
            
            print(f"✅ Wallet balance check passed: ${native_balance_usd:.2f} >= ${amount:.2f}")
            return True
            
        except Exception as e:
            print(f"Error checking wallet balance: {e}")
            return False
    
    def _execute_arbitrage(self, opp: Dict, amount: float) -> Dict:
        """Execute arbitrage opportunity"""
        try:
            # LIVE MODE: Execute REAL blockchain transaction
            if self.mode == 'live':
                return self._execute_real_arbitrage(opp, amount)
            
            # SIMULATION/PAPER MODE: Simulate only
            buy_cost = amount
            sell_revenue = amount * (1 + opp['profit_percent'] / 100)
            gas_cost = 0.5  # Simulated gas cost
            
            profit = sell_revenue - buy_cost - gas_cost
            
            # Create position for tracking
            position_result = self.open_position(
                token=opp.get('token_a', 'UNKNOWN'),
                amount=amount / buy_cost,  # token amount
                entry_price=buy_cost
            )
            
            if position_result['success']:
                # Close position immediately with profit
                self._close_position(position_result['position_id'], reason='arbitrage_complete')
            
            return {
                'success': True,
                'type': 'arbitrage',
                'pair': opp['pair'],
                'amount': amount,
                'profit': profit,
                'profit_percent': (profit / buy_cost) * 100,
                'mode': self.mode
            }
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def _get_token_address(self, token_symbol: str) -> str:
        """Convert token symbol to address"""
        try:
            # Load network config
            networks_file = Path(__file__).parent / 'networks_v6.json'
            with open(networks_file, 'r') as f:
                networks = json.load(f)
                common_tokens = networks.get(self.network, {}).get('common_tokens', {})
                
                # Get address
                address = common_tokens.get(token_symbol.upper())
                if address == 'native':
                    # Return wrapped native token for swaps
                    wrapped_symbol = f'W{token_symbol.upper()}'
                    wrapped_address = common_tokens.get(wrapped_symbol)
                    if wrapped_address and wrapped_address != 'native':
                        return wrapped_address
                    # Fallback: return token_symbol so error is clear
                    return token_symbol
                return address if address else token_symbol
        except Exception as e:
            print(f"⚠️ Token address lookup failed for {token_symbol}: {e}")
            return token_symbol
    
    def _execute_real_arbitrage(self, opp: Dict, amount: float) -> Dict:
        """Execute REAL arbitrage on blockchain"""
        try:
            print(f"🔴 EXECUTING LIVE ARBITRAGE ON BLOCKCHAIN...")
            
            # Get token symbols
            token_a_symbol = opp.get('token_a', 'PLS')
            token_b_symbol = opp.get('token_b', 'HEX')
            
            # Convert to addresses
            token_a = self._get_token_address(token_a_symbol)
            token_b = self._get_token_address(token_b_symbol)
            
            # STEP 1: Buy on cheaper DEX
            buy_dex = opp.get('buy_dex', 'pulsex_v2')
            print(f"Step 1: Buying {token_a_symbol} on {buy_dex}...")
            
            buy_result = self.execute_swap(
                token_in=token_b,
                token_out=token_a,
                amount_in=amount
            )
            
            if not buy_result.get('success'):
                return {'success': False, 'error': f"Buy failed: {buy_result.get('error')}"}
            
            amount_bought = buy_result.get('amount_out', 0)
            
            # STEP 2: Sell on expensive DEX
            sell_dex = opp.get('sell_dex', 'pulsex_v1')
            print(f"Step 2: Selling {token_a} on {sell_dex}...")
            
            sell_result = self.execute_swap(
                token_in=token_a,
                token_out=token_b,
                amount_in=amount_bought
            )
            
            if not sell_result.get('success'):
                return {'success': False, 'error': f"Sell failed: {sell_result.get('error')}"}
            
            amount_sold = sell_result.get('amount_out', 0)
            
            # Calculate profit
            profit = amount_sold - amount
            gas_cost = buy_result.get('gas_cost', 0) + sell_result.get('gas_cost', 0)
            net_profit = profit - gas_cost
            
            print(f"✅ REAL ARBITRAGE EXECUTED! Net profit: ${net_profit:.2f}")
            
            return {
                'success': True,
                'type': 'arbitrage',
                'pair': opp['pair'],
                'amount': amount,
                'profit': net_profit,
                'profit_percent': (net_profit / amount) * 100,
                'mode': 'live',
                'tx_hash_buy': buy_result.get('tx_hash'),
                'tx_hash_sell': sell_result.get('tx_hash')
            }
            
        except Exception as e:
            print(f"❌ Real arbitrage failed: {e}")
            return {'success': False, 'error': str(e)}
    
    def _execute_momentum_trade(self, opp: Dict, amount: float) -> Dict:
        """Execute momentum trade"""
        try:
            # Simulate momentum trade
            entry_cost = amount
            
            # Profit based on momentum strength
            profit_percent = opp['strength'] * 0.5  # 0.5% per strength point
            profit = entry_cost * (profit_percent / 100)
            
            return {
                'success': True,
                'type': 'momentum',
                'pair': opp['pair'],
                'direction': opp['direction'],
                'amount': amount,
                'profit': profit,
                'profit_percent': profit_percent
            }
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def _execute_whale_follow(self, opp: Dict, amount: float) -> Dict:
        """Execute whale following trade"""
        try:
            # Simulate whale following
            entry_cost = amount
            
            # Profit based on whale trade size (smaller % of larger trades)
            profit_percent = min(2.0, opp['trade_size'] / 100000)  # Max 2%
            profit = entry_cost * (profit_percent / 100)
            
            return {
                'success': True,
                'type': 'whale_follow',
                'pair': opp['pair'],
                'whale_size': opp['trade_size'],
                'amount': amount,
                'profit': profit,
                'profit_percent': profit_percent
            }
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def _check_arbitrage(self):
        """Check for arbitrage opportunities"""
        # Placeholder - implement actual arbitrage logic
        pass
    
    def _check_yield_farming(self):
        """Check for yield farming opportunities"""
        # Placeholder - implement actual yield farming logic
        pass
    
    def _get_token_price(self, token_address: str) -> float:
        """Get current token price"""
        try:
            # Placeholder - implement actual price fetching
            return 1.0
        except:
            return 0.0
    
    def _close_position(self, position_id: str, reason: str = 'manual'):
        """Close a position"""
        try:
            if position_id not in self.open_positions:
                return
            
            position = self.open_positions[position_id]
            position['closed_at'] = datetime.now().isoformat()
            position['close_reason'] = reason
            position['status'] = 'closed'
            
            # Move to closed positions
            self.closed_positions.append(position)
            
            # Remove from open positions - safe because we're not iterating
            del self.open_positions[position_id]
            
            # Update stats
            if position['pnl'] > 0:
                self.winning_trades += 1
                self.total_profit += position['pnl']
            else:
                self.losing_trades += 1
            
            self.total_trades += 1
            
            # Save to state manager
            if self.backend and self.backend.state_manager:
                self.backend.state_manager.close_position(position_id)
            
            print(f"✅ Closed position {position_id}: {reason} (P&L: ${position['pnl']:.2f})")
            
        except Exception as e:
            print(f"Error closing position: {e}")
    
    def open_position(self, token: str, amount: float, entry_price: float) -> Dict:
        """Open a new position"""
        try:
            position_id = f"pos_{int(time.time())}_{token[:8]}"
            
            position = {
                'id': position_id,
                'token': token,
                'amount': amount,
                'entry_price': entry_price,
                'current_price': entry_price,
                'pnl': 0.0,
                'pnl_percent': 0.0,
                'opened_at': datetime.now().isoformat(),
                'closed_at': None,
                'status': 'open',
                'network': self.network
            }
            
            # Add to open positions
            self.open_positions[position_id] = position
            
            # Save to state manager
            if self.backend and self.backend.state_manager:
                self.backend.state_manager.add_position(position)
            
            return {'success': True, 'position_id': position_id}
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def execute_swap(self, token_in: str, token_out: str, amount_in: float) -> Dict:
        """Execute a swap"""
        try:
            if self.mode == 'simulation' or self.mode == 'paper':
                # Simulated swap
                return self._simulate_swap(token_in, token_out, amount_in)
            elif self.mode == 'live':
                # Real swap
                return self._execute_real_swap(token_in, token_out, amount_in)
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def _simulate_swap(self, token_in: str, token_out: str, amount_in: float) -> Dict:
        """Simulate a swap (no real transaction)"""
        try:
            # Simulate swap with 0.3% fee
            amount_out = amount_in * 0.997
            
            return {
                'success': True,
                'simulated': True,
                'amount_in': amount_in,
                'amount_out': amount_out,
                'gas_cost': 0.01  # Simulated gas
            }
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def _execute_real_swap(self, token_in: str, token_out: str, amount_in: float) -> Dict:
        """Execute a real swap on-chain"""
        try:
            if not self.backend or not self.backend.swap_executor:
                return {'success': False, 'error': 'Swap executor not available'}
            
            # Convert amount to wei
            amount_in_wei = int(amount_in * 10**18)
            
            # Get best DEX
            if self.backend.dex_router:
                dex, amount_out = self.backend.dex_router.get_best_dex_for_swap(
                    token_in, token_out, amount_in_wei
                )
            else:
                dex = 'pulsex_v2'  # Default
                amount_out = amount_in_wei
            
            # Calculate minimum output with slippage
            amount_out_min = int(amount_out * 0.995)  # 0.5% slippage
            
            # Execute swap
            if self.backend.wallet_manager and self.backend.wallet_manager.private_key:
                result = self.backend.swap_executor.execute_swap(
                    dex=dex,
                    token_in=token_in,
                    token_out=token_out,
                    amount_in=amount_in_wei,
                    amount_out_min=amount_out_min,
                    private_key=self.backend.wallet_manager.private_key
                )
                
                return result
            else:
                return {'success': False, 'error': 'Wallet not connected'}
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def get_status(self) -> Dict:
        """Get bot status"""
        return {
            'running': self.running,
            'paused': self.paused,
            'mode': self.mode,
            'network': self.network,
            'open_positions': len(self.open_positions),
            'total_trades': self.total_trades,
            'winning_trades': self.winning_trades,
            'losing_trades': self.losing_trades,
            'total_profit': self.total_profit,
            'enabled_strategies': self.enabled_strategies
        }
    
    def set_mode(self, mode: str):
        """Set trading mode"""
        if mode in ['simulation', 'paper', 'live']:
            self.mode = mode
            return {'success': True}
        return {'success': False, 'error': 'Invalid mode'}
    
    def set_balance(self, balance: float):
        """Set trading balance"""
        if balance > 0:
            self.trading_balance = balance
            return {'success': True}
        return {'success': False, 'error': 'Invalid balance'}
    
    def enable_strategy(self, strategy: str):
        """Enable a strategy"""
        if strategy not in self.enabled_strategies:
            self.enabled_strategies.append(strategy)
        return {'success': True}
    
    def disable_strategy(self, strategy: str):
        """Disable a strategy"""
        if strategy in self.enabled_strategies:
            self.enabled_strategies.remove(strategy)
        return {'success': True}
    
    def emergency_stop(self):
        """Emergency stop - close all positions and stop bot"""
        try:
            # Close all open positions - SAFE: using snapshot
            position_ids = list(self.open_positions.keys())
            for position_id in position_ids:
                self._close_position(position_id, reason='emergency_stop')
            
            # Stop bot
            self.stop_bot()
            
            return {'success': True, 'message': 'Emergency stop executed'}
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
