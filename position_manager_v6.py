"""
Position Manager v4.0 - Position Management
Tracks and manages open/closed positions
"""

import sys
from pathlib import Path

# CRITICAL FIX: Add src to path
src_path = Path(__file__).parent / 'src'
if src_path.exists() and str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))

from typing import Dict, List
from datetime import datetime

class PositionManager:
    """Manage trading positions"""
    
    def __init__(self):
        self.open_positions = {}
        self.closed_positions = []
        self.position_history = []
    
    def add_position(self, position: Dict) -> Dict:
        """Add a new position"""
        try:
            position_id = position.get('id')
            if not position_id:
                return {'success': False, 'error': 'Position ID missing'}
            
            self.open_positions[position_id] = position
            self.position_history.append({
                'action': 'open',
                'position_id': position_id,
                'timestamp': datetime.now().isoformat(),
                'data': position.copy()
            })
            
            return {'success': True, 'position_id': position_id}
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def update_position(self, position_id: str, updates: Dict) -> Dict:
        """Update an existing position"""
        try:
            if position_id not in self.open_positions:
                return {'success': False, 'error': 'Position not found'}
            
            self.open_positions[position_id].update(updates)
            
            return {'success': True}
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def close_position(self, position_id: str, close_price: float, reason: str = 'manual') -> Dict:
        """Close a position"""
        try:
            if position_id not in self.open_positions:
                return {'success': False, 'error': 'Position not found'}
            
            position = self.open_positions[position_id]
            position['close_price'] = close_price
            position['close_reason'] = reason
            position['closed_at'] = datetime.now().isoformat()
            position['status'] = 'closed'
            
            # Calculate final P&L
            entry_price = position.get('entry_price', 0)
            amount = position.get('amount', 0)
            pnl = (close_price - entry_price) * amount
            position['final_pnl'] = pnl
            
            # Move to closed positions
            self.closed_positions.append(position)
            del self.open_positions[position_id]
            
            # Add to history
            self.position_history.append({
                'action': 'close',
                'position_id': position_id,
                'timestamp': datetime.now().isoformat(),
                'pnl': pnl,
                'reason': reason
            })
            
            return {'success': True, 'pnl': pnl}
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def get_position(self, position_id: str) -> Dict:
        """Get position details"""
        if position_id in self.open_positions:
            return {'found': True, 'position': self.open_positions[position_id]}
        
        for pos in self.closed_positions:
            if pos.get('id') == position_id:
                return {'found': True, 'position': pos}
        
        return {'found': False}
    
    def get_all_open_positions(self) -> List[Dict]:
        """Get all open positions"""
        return list(self.open_positions.values())
    
    def get_recent_closed_positions(self, limit: int = 10) -> List[Dict]:
        """Get recent closed positions"""
        return self.closed_positions[-limit:]
    
    def get_statistics(self) -> Dict:
        """Get position statistics"""
        total_closed = len(self.closed_positions)
        winning = sum(1 for p in self.closed_positions if p.get('final_pnl', 0) > 0)
        losing = sum(1 for p in self.closed_positions if p.get('final_pnl', 0) < 0)
        total_pnl = sum(p.get('final_pnl', 0) for p in self.closed_positions)
        
        win_rate = (winning / total_closed * 100) if total_closed > 0 else 0
        
        return {
            'total_open': len(self.open_positions),
            'total_closed': total_closed,
            'winning_trades': winning,
            'losing_trades': losing,
            'win_rate': win_rate,
            'total_pnl': total_pnl
        }
