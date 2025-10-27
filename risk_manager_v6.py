"""
Risk Manager v4.0 - Risk Management
Implements risk checks and position sizing
"""

import sys
from pathlib import Path

# CRITICAL FIX: Add src to path
src_path = Path(__file__).parent / 'src'
if src_path.exists() and str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))

from typing import Dict, Optional

class RiskManager:
    """Manage risk for trading bot"""
    
    def __init__(self):
        # Risk parameters
        self.max_position_size_percent = 0.05  # 5% max per trade
        self.max_daily_loss_percent = 0.10  # 10% max daily loss
        self.max_total_positions = 10
        self.stop_loss_percent = 0.05  # 5%
        self.take_profit_percent = 0.10  # 10%
        
        # Tracking
        self.daily_loss = 0.0
        self.daily_profit = 0.0
        self.total_exposure = 0.0
    
    def check_position_size(self, position_size: float, total_balance: float) -> Dict:
        """Check if position size is within limits"""
        max_size = total_balance * self.max_position_size_percent
        
        if position_size > max_size:
            return {
                'allowed': False,
                'reason': f'Position size ${position_size} exceeds max ${max_size:.2f}',
                'max_size': max_size
            }
        
        return {'allowed': True, 'max_size': max_size}
    
    def check_daily_loss(self) -> Dict:
        """Check if daily loss limit reached"""
        if self.daily_loss >= self.max_daily_loss_percent:
            return {
                'allowed': False,
                'reason': f'Daily loss limit reached: {self.daily_loss*100:.2f}%'
            }
        
        return {'allowed': True}
    
    def check_max_positions(self, current_positions: int) -> Dict:
        """Check if max positions reached"""
        if current_positions >= self.max_total_positions:
            return {
                'allowed': False,
                'reason': f'Max positions ({self.max_total_positions}) reached'
            }
        
        return {'allowed': True}
    
    def calculate_position_size(self, balance: float, risk_percent: float = 0.02) -> float:
        """Calculate optimal position size based on risk"""
        return balance * risk_percent
    
    def should_close_position(self, entry_price: float, current_price: float) -> Optional[str]:
        """Check if position should be closed (stop loss or take profit)"""
        pnl_percent = ((current_price - entry_price) / entry_price) * 100
        
        if pnl_percent <= -self.stop_loss_percent:
            return 'stop_loss'
        elif pnl_percent >= self.take_profit_percent:
            return 'take_profit'
        
        return None
