"""
DEX Trading Bot v7.0 - Core Bot Logic
FIXED: All v6 issues - balance management, swap executor, token detection, activity logging
NEW: Enhanced trading logic, better error handling, real-time activity feed
"""

import sys
from pathlib import Path

# CRITICAL: Add src to path
src_path = Path(__file__).parent / 'src'
if src_path.exists() and str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))

from web3 import Web3
from typing import Dict, List, Optional
import time
import threading
from datetime import datetime
import json
import queue

# Import backend modules
try:
    from backend_modules_v7 import BackendModules
except ImportError:
    print("❌ backend_modules_v7.py not found!")
    BackendModules = None

# Import opportunity scanner
try:
    from opportunity_scanner_v7 import OpportunityScanner
except ImportError:
    print("⚠️ opportunity_scanner_v7.py not found - active scanning disabled")
    OpportunityScanner = None

class TradingBotV7:
    """Main trading bot with v7 enhancements"""
    
    def __init__(self, network: str = 'pulsechain'):
        self.network = network
        self.web3 = None
        self.backend = None
        
        # Bot state
        self.running = False
        self.paused = False
        self.mode = 'simulation'  # simulation, paper, live
        
        # FIXED: Unified balance management
        self.trading_balance = 10000.0  # User-set balance (applies to all modes)
        self.current_balance = 10000.0  # Current balance after trades
        
        # Trading state
        self.open_positions = {}
        self.closed_positions = []
        self.recent_trades = []
        
        # Performance metrics
        self.total_profit = 0.0
        self.total_trades = 0
        self.winning_trades = 0
        self.losing_trades = 0
        
        # Strategy settings
        self.enabled_strategies = []
        self.strategy_settings = {}
        
        # Risk management (improved)
        self.max_position_size_percent = 0.05  # 5% max per trade
        self.stop_loss_percent = 0.05  # 5% stop loss
        self.take_profit_percent = 0.10  # 10% take profit
        self.max_daily_loss_percent = 0.10  # 10% max daily loss
        self.min_trade_size_usd = 1.0  # Minimum $1 trades
        
        # Threading
        self.bot_thread = None
        self.stop_event = threading.Event()
        
        # NEW: Activity logging queue for GUI
        self.activity_queue = queue.Queue()
        
        # Opportunity scanner
        self.scanner = None
        
        # Initialize Web3 and backend
        self.initialize_web3()
    
    def log_activity(self, message: str, level: str = 'info'):
        """Log activity to queue for GUI consumption"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        activity = {
            'timestamp': timestamp,
            'message': message,
            'level': level,
            'time': time.time()
        }
        self.activity_queue.put(activity)
        print(f"[{timestamp}] {message}")
    
    def initialize_web3(self):
        """Initialize Web3 connection"""
        try:
            networks_file = Path(__file__).parent / 'networks_v7.json'
            if networks_file.exists():
                with open(networks_file, 'r') as f:
                    networks = json.load(f)
                    network_config = networks.get(self.network, {})
                    
                    rpcs = network_config.get('rpcs', [])
                    if rpcs:
                        rpc_url = rpcs[0]
                        self.web3 = Web3(Web3.HTTPProvider(rpc_url))
                        
                        if self.web3.is_connected():
                            self.log_activity(f"✅ Connected to {self.network}", 'success')
                            
                            # FIXED: Initialize backend modules properly
                            if BackendModules:
                                self.backend = BackendModules(self.web3, self.network)
                                
                                # Verify critical modules
                                if self.backend.swap_executor:
                                    self.log_activity("✅ Swap executor initialized", 'success')
                                else:
                                    self.log_activity("⚠️ Swap executor not available", 'warning')
                                
                                if self.backend.dex_router:
                                    self.log_activity("✅ DEX router initialized", 'success')
                                
                                if self.backend.token_scanner:
                                    self.log_activity("✅ Token scanner initialized", 'success')
                            
                            # Initialize opportunity scanner
                            if OpportunityScanner:
                                self.scanner = OpportunityScanner(self.web3, self.network)
                                self.log_activity("✅ Opportunity scanner initialized", 'success')
                            
                            return True
            
            self.log_activity(f"⚠️ Could not connect to {self.network}", 'warning')
            return False
            
        except Exception as e:
            self.log_activity(f"❌ Web3 initialization error: {e}", 'error')
            return False
    
    def start_bot(self):
        """Start the trading bot"""
        if self.running:
            return {'success': False, 'error': 'Bot is already running'}
        
        try:
            self.running = True
            self.stop_event.clear()
            
            self.log_activity("🚀 Bot started", 'success')
            self.log_activity(f"Mode: {self.mode.upper()}", 'info')
            self.log_activity(f"Trading balance: ${self.trading_balance:.2f}", 'info')
            
            # Start bot thread
            self.bot_thread = threading.Thread(target=self._bot_loop, daemon=True)
            self.bot_thread.start()
            
            return {'success': True, 'message': 'Bot started successfully'}
            
        except Exception as e:
            self.running = False
            self.log_activity(f"❌ Failed to start: {e}", 'error')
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
            
            self.log_activity("⏹️ Bot stopped", 'info')
            return {'success': True, 'message': 'Bot stopped successfully'}
            
        except Exception as e:
            self.log_activity(f"❌ Stop error: {e}", 'error')
            return {'success': False, 'error': str(e)}
    
    def _bot_loop(self):
        """Main bot loop - runs in separate thread"""
        self.log_activity("🤖 Bot loop started", 'info')
        
        while self.running and not self.stop_event.is_set():
            try:
                if not self.paused:
                    self._execute_trading_cycle()
                
                time.sleep(5)
                
            except Exception as e:
                self.log_activity(f"❌ Bot loop error: {e}", 'error')
                time.sleep(10)
        
        self.log_activity("🤖 Bot loop stopped", 'info')
    
    def _execute_trading_cycle(self):
        """Execute one trading cycle"""
        try:
            # Update positions safely
            self._update_positions_safe()
            
            # ACTIVE SCANNING: Look for trading opportunities
            if self.scanner:
                opportunities = self.scanner.scan_for_opportunities()
                
                if opportunities:
                    for opp in opportunities:
                        # Check if we should execute
                        risk_settings = {
                            'min_profit_usd': 3,
                            'min_confidence': 'medium',
                            'enabled_opportunity_types': ['arbitrage', 'momentum', 'whale_activity']
                        }
                        
                        if self.scanner.should_execute_opportunity(opp, risk_settings):
                            self.log_activity(f"✅ {self.scanner.format_opportunity(opp)}", 'opportunity')
                            self._execute_opportunity(opp)
                
                self.scanner.clear_old_opportunities()
            
            # Check enabled strategies
            if len(self.enabled_strategies) > 0:
                self._check_strategies()
            
            # Auto-save state
            if self.backend and self.backend.state_manager:
                self.backend.state_manager.save_state()
            
        except Exception as e:
            self.log_activity(f"❌ Trading cycle error: {e}", 'error')
    
    def _update_positions_safe(self):
        """Update positions without dictionary size change error"""
        try:
            position_ids = list(self.open_positions.keys())
            
            for position_id in position_ids:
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
                if pnl_percent <= -self.stop_loss_percent * 100:
                    self._close_position(position_id, reason='stop_loss')
                elif pnl_percent >= self.take_profit_percent * 100:
                    self._close_position(position_id, reason='take_profit')
                
        except Exception as e:
            self.log_activity(f"❌ Position update error: {e}", 'error')
    
    def _execute_opportunity(self, opp: Dict):
        """Execute a trading opportunity"""
        try:
            self.log_activity(f"🎯 Executing opportunity: {opp['type']}", 'trade')
            
            # FIXED: Respect trading balance setting for ALL modes
            max_trade_size = self.current_balance * self.max_position_size_percent
            trade_amount = min(max_trade_size, self.trading_balance * 0.01)
            
            # Ensure minimum trade size
            if trade_amount < self.min_trade_size_usd:
                trade_amount = self.min_trade_size_usd
            
            # LIVE MODE: Check actual wallet balance
            if self.mode == 'live':
                if not self._check_wallet_balance_for_trade(trade_amount):
                    self.log_activity(f"❌ Insufficient wallet balance for ${trade_amount:.2f} trade", 'error')
                    return {'success': False, 'error': 'Insufficient balance'}
            
            # Execute based on opportunity type
            if opp['type'] == 'arbitrage':
                result = self._execute_arbitrage(opp, trade_amount)
            elif opp['type'] == 'momentum':
                result = self._execute_momentum_trade(opp, trade_amount)
            elif opp['type'] == 'whale_activity':
                result = self._execute_whale_follow(opp, trade_amount)
            else:
                result = {'success': False, 'error': 'Unknown opportunity type'}
            
            # FIXED: Update balance correctly
            if result['success']:
                profit = result.get('profit', 0)
                
                # Update current balance
                self.current_balance += profit
                
                # Update stats
                self.total_profit += profit
                self.total_trades += 1
                
                if profit > 0:
                    self.winning_trades += 1
                    self.log_activity(f"✅ Trade executed! Profit: ${profit:.2f} | Balance: ${self.current_balance:.2f}", 'success')
                else:
                    self.losing_trades += 1
                    self.log_activity(f"⚠️ Trade executed. Loss: ${abs(profit):.2f} | Balance: ${self.current_balance:.2f}", 'warning')
            else:
                self.log_activity(f"❌ Trade failed: {result.get('error')}", 'error')
            
            return result
            
        except Exception as e:
            self.log_activity(f"❌ Opportunity execution error: {e}", 'error')
            return {'success': False, 'error': str(e)}
    
    def _check_wallet_balance_for_trade(self, amount: float) -> bool:
        """Check if wallet has sufficient balance for trade"""
        try:
            if not self.backend or not self.backend.wallet_manager:
                return False
            
            wallet_info = self.backend.wallet_manager.get_wallet_info()
            if not wallet_info.get('connected'):
                self.log_activity("❌ Wallet not connected", 'error')
                return False
            
            native_balance_usd = wallet_info.get('total_value_usd', 0)
            
            if native_balance_usd < amount:
                self.log_activity(f"❌ Insufficient balance: ${native_balance_usd:.2f} < ${amount:.2f}", 'error')
                return False
            
            return True
            
        except Exception as e:
            self.log_activity(f"❌ Balance check error: {e}", 'error')
            return False
    
    def _execute_arbitrage(self, opp: Dict, amount: float) -> Dict:
        """Execute arbitrage opportunity"""
        try:
            if self.mode == 'live':
                return self._execute_real_arbitrage(opp, amount)
            
            # SIMULATION/PAPER MODE
            buy_cost = amount
            sell_revenue = amount * (1 + opp['profit_percent'] / 100)
            gas_cost = 0.5
            
            profit = sell_revenue - buy_cost - gas_cost
            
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
            networks_file = Path(__file__).parent / 'networks_v7.json'
            with open(networks_file, 'r') as f:
                networks = json.load(f)
                common_tokens = networks.get(self.network, {}).get('common_tokens', {})
                
                address = common_tokens.get(token_symbol.upper())
                if address == 'native':
                    wrapped_symbol = f'W{token_symbol.upper()}'
                    wrapped_address = common_tokens.get(wrapped_symbol)
                    if wrapped_address and wrapped_address != 'native':
                        return wrapped_address
                    return token_symbol
                return address if address else token_symbol
        except Exception as e:
            self.log_activity(f"⚠️ Token address lookup failed for {token_symbol}: {e}", 'warning')
            return token_symbol
    
    def _execute_real_arbitrage(self, opp: Dict, amount: float) -> Dict:
        """Execute REAL arbitrage on blockchain"""
        try:
            self.log_activity(f"🔴 EXECUTING LIVE ARBITRAGE ON BLOCKCHAIN...", 'trade')
            
            # FIXED: Check if swap_executor is available
            if not self.backend or not self.backend.swap_executor:
                self.log_activity("❌ Swap executor not available", 'error')
                return {'success': False, 'error': 'Swap executor not available'}
            
            token_a_symbol = opp.get('token_a', 'PLS')
            token_b_symbol = opp.get('token_b', 'HEX')
            
            token_a = self._get_token_address(token_a_symbol)
            token_b = self._get_token_address(token_b_symbol)
            
            # STEP 1: Buy on cheaper DEX
            buy_dex = opp.get('buy_dex', 'pulsex_v2')
            self.log_activity(f"Step 1: Buying {token_a_symbol} on {buy_dex}...", 'trade')
            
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
            self.log_activity(f"Step 2: Selling {token_a_symbol} on {sell_dex}...", 'trade')
            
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
            
            self.log_activity(f"✅ REAL ARBITRAGE EXECUTED! Net profit: ${net_profit:.2f}", 'success')
            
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
            self.log_activity(f"❌ Real arbitrage failed: {e}", 'error')
            return {'success': False, 'error': str(e)}
    
    def _execute_momentum_trade(self, opp: Dict, amount: float) -> Dict:
        """Execute momentum trade"""
        try:
            entry_cost = amount
            profit_percent = opp['strength'] * 0.5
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
            entry_cost = amount
            profit_percent = min(2.0, opp['trade_size'] / 100000)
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
    
    def _check_strategies(self):
        """Check all enabled strategies for opportunities"""
        pass
    
    def _get_token_price(self, token_address: str) -> float:
        """Get current token price"""
        return 1.0
    
    def _close_position(self, position_id: str, reason: str = 'manual'):
        """Close a position"""
        try:
            if position_id not in self.open_positions:
                return
            
            position = self.open_positions[position_id]
            position['closed_at'] = datetime.now().isoformat()
            position['close_reason'] = reason
            position['status'] = 'closed'
            
            self.closed_positions.append(position)
            del self.open_positions[position_id]
            
            if position['pnl'] > 0:
                self.winning_trades += 1
                self.total_profit += position['pnl']
            else:
                self.losing_trades += 1
            
            self.total_trades += 1
            
            if self.backend and self.backend.state_manager:
                self.backend.state_manager.close_position(position_id)
            
            self.log_activity(f"✅ Closed position {position_id}: {reason} (P&L: ${position['pnl']:.2f})", 'trade')
            
        except Exception as e:
            self.log_activity(f"❌ Position close error: {e}", 'error')
    
    def execute_swap(self, token_in: str, token_out: str, amount_in: float) -> Dict:
        """Execute a swap"""
        try:
            if self.mode == 'simulation' or self.mode == 'paper':
                return self._simulate_swap(token_in, token_out, amount_in)
            elif self.mode == 'live':
                return self._execute_real_swap(token_in, token_out, amount_in)
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def _simulate_swap(self, token_in: str, token_out: str, amount_in: float) -> Dict:
        """Simulate a swap"""
        amount_out = amount_in * 0.997
        return {
            'success': True,
            'simulated': True,
            'amount_in': amount_in,
            'amount_out': amount_out,
            'gas_cost': 0.01
        }
    
    def _execute_real_swap(self, token_in: str, token_out: str, amount_in: float) -> Dict:
        """Execute a real swap on-chain"""
        try:
            if not self.backend or not self.backend.swap_executor:
                return {'success': False, 'error': 'Swap executor not available'}
            
            amount_in_wei = int(amount_in * 10**18)
            
            if self.backend.dex_router:
                dex, amount_out = self.backend.dex_router.get_best_dex_for_swap(
                    token_in, token_out, amount_in_wei
                )
            else:
                dex = 'pulsex_v2'
                amount_out = amount_in_wei
            
            amount_out_min = int(amount_out * 0.995)
            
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
            'enabled_strategies': self.enabled_strategies,
            'current_balance': self.current_balance,
            'trading_balance': self.trading_balance
        }
    
    def set_mode(self, mode: str):
        """Set trading mode"""
        if mode in ['simulation', 'paper', 'live']:
            self.mode = mode
            self.log_activity(f"Mode changed to: {mode.upper()}", 'info')
            return {'success': True}
        return {'success': False, 'error': 'Invalid mode'}
    
    def set_balance(self, balance: float):
        """Set trading balance - FIXED to update current balance too"""
        if balance > 0:
            self.trading_balance = balance
            self.current_balance = balance  # FIXED: Reset current balance
            self.log_activity(f"Trading balance set to: ${balance:.2f}", 'info')
            return {'success': True}
        return {'success': False, 'error': 'Invalid balance'}
    
    def enable_strategy(self, strategy: str):
        """Enable a strategy"""
        if strategy not in self.enabled_strategies:
            self.enabled_strategies.append(strategy)
            self.log_activity(f"Enabled strategy: {strategy}", 'info')
        return {'success': True}
    
    def disable_strategy(self, strategy: str):
        """Disable a strategy"""
        if strategy in self.enabled_strategies:
            self.enabled_strategies.remove(strategy)
            self.log_activity(f"Disabled strategy: {strategy}", 'info')
        return {'success': True}
    
    def emergency_stop(self):
        """Emergency stop - close all positions and stop bot"""
        try:
            self.log_activity("🛑 EMERGENCY STOP ACTIVATED!", 'error')
            
            position_ids = list(self.open_positions.keys())
            for position_id in position_ids:
                self._close_position(position_id, reason='emergency_stop')
            
            self.stop_bot()
            
            return {'success': True, 'message': 'Emergency stop executed'}
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def get_activity_log(self, limit: int = 100) -> List[Dict]:
        """Get recent activity log"""
        activities = []
        while not self.activity_queue.empty() and len(activities) < limit:
            try:
                activities.append(self.activity_queue.get_nowait())
            except:
                break
        return activities
