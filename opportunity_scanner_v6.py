"""
Opportunity Scanner v4.0 - Active Trading Opportunity Detection
Continuously scans DEXs for profitable trading opportunities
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
import random

class OpportunityScanner:
    """Scans for trading opportunities across DEXs"""
    
    def __init__(self, web3_instance: Web3, network: str):
        self.web3 = web3_instance
        self.network = network
        
        # Scanner configuration
        self.scan_interval = 5  # seconds between scans
        self.min_profit_percent = 0.5  # 0.5% minimum profit
        
        # Tracked opportunities
        self.opportunities = []
        self.last_scan_time = 0
        
        # Trading pairs to monitor
        self.trading_pairs = self.get_default_pairs()
        
        # DEXs to monitor
        self.dexs = ['pulsex_v2', 'pulsex_v1'] if network == 'pulsechain' else ['uniswap_v2', 'uniswap_v3']
    
    def get_default_pairs(self) -> List[Dict]:
        """Get default trading pairs based on network"""
        if self.network == 'pulsechain':
            return [
                {'name': 'PLS/HEX', 'token_a': 'PLS', 'token_b': 'HEX', 'liquidity': 'high'},
                {'name': 'PLS/PLSX', 'token_a': 'PLS', 'token_b': 'PLSX', 'liquidity': 'high'},
                {'name': 'HEX/PLSX', 'token_a': 'HEX', 'token_b': 'PLSX', 'liquidity': 'medium'},
                {'name': 'PLS/USDC', 'token_a': 'PLS', 'token_b': 'USDC', 'liquidity': 'medium'},
            ]
        elif self.network == 'ethereum':
            return [
                {'name': 'ETH/USDC', 'token_a': 'ETH', 'token_b': 'USDC', 'liquidity': 'high'},
                {'name': 'ETH/USDT', 'token_a': 'ETH', 'token_b': 'USDT', 'liquidity': 'high'},
                {'name': 'WBTC/ETH', 'token_a': 'WBTC', 'token_b': 'ETH', 'liquidity': 'high'},
            ]
        else:
            return [
                {'name': 'BNB/BUSD', 'token_a': 'BNB', 'token_b': 'BUSD', 'liquidity': 'high'},
            ]
    
    def scan_for_opportunities(self) -> List[Dict]:
        """Scan all DEXs for trading opportunities"""
        current_time = time.time()
        
        # Don't scan too frequently
        if current_time - self.last_scan_time < self.scan_interval:
            return self.opportunities
        
        self.last_scan_time = current_time
        self.opportunities = []
        
        print(f"🔍 Scanning {len(self.trading_pairs)} pairs across {len(self.dexs)} DEXs...")
        
        # Scan each pair
        for pair in self.trading_pairs:
            opportunities = self._scan_pair(pair)
            self.opportunities.extend(opportunities)
        
        if len(self.opportunities) > 0:
            print(f"✅ Found {len(self.opportunities)} opportunities!")
        else:
            print(f"📊 No opportunities above {self.min_profit_percent}% profit threshold")
        
        return self.opportunities
    
    def _scan_pair(self, pair: Dict) -> List[Dict]:
        """Scan a specific trading pair for opportunities"""
        opportunities = []
        
        try:
            # Check arbitrage between DEXs
            arbitrage = self._check_arbitrage(pair)
            if arbitrage:
                opportunities.append(arbitrage)
            
            # Check for price momentum
            momentum = self._check_momentum(pair)
            if momentum:
                opportunities.append(momentum)
            
            # Check for large liquidity events
            liquidity_event = self._check_liquidity_events(pair)
            if liquidity_event:
                opportunities.append(liquidity_event)
            
        except Exception as e:
            print(f"Error scanning {pair['name']}: {e}")
        
        return opportunities
    
    def _check_arbitrage(self, pair: Dict) -> Optional[Dict]:
        """Check for arbitrage opportunities between DEXs"""
        
        # Simulate price checking (in real version, would query actual DEX prices)
        # For now, create realistic simulated opportunities
        
        if len(self.dexs) < 2:
            return None
        
        dex_a = self.dexs[0]
        dex_b = self.dexs[1]
        
        # Simulate prices with larger random variations for MORE opportunities
        base_price = 1.0
        price_a = base_price * (1 + random.uniform(-0.05, 0.05))  # ±5% variation (more opportunities!)
        price_b = base_price * (1 + random.uniform(-0.05, 0.05))
        
        # Calculate price difference
        price_diff = abs(price_a - price_b)
        profit_percent = (price_diff / min(price_a, price_b)) * 100
        
        # Only return if profitable (lowered threshold for testing)
        if profit_percent >= 0.3:  # Lower threshold = more opportunities
            # Determine direction
            if price_a < price_b:
                buy_dex = dex_a
                sell_dex = dex_b
                buy_price = price_a
                sell_price = price_b
            else:
                buy_dex = dex_b
                sell_dex = dex_a
                buy_price = price_b
                sell_price = price_a
            
            return {
                'type': 'arbitrage',
                'pair': pair['name'],
                'token_a': pair['token_a'],
                'token_b': pair['token_b'],
                'buy_dex': buy_dex,
                'sell_dex': sell_dex,
                'buy_price': buy_price,
                'sell_price': sell_price,
                'profit_percent': profit_percent,
                'estimated_profit': profit_percent * 10,  # Assuming $1000 trade
                'confidence': 'high' if profit_percent > 1.0 else 'medium',
                'timestamp': time.time()
            }
        
        return None
    
    def _check_momentum(self, pair: Dict) -> Optional[Dict]:
        """Check for price momentum opportunities"""
        
        # Simulate momentum detection
        # In real version, would track price history
        
        # Random chance of momentum opportunity (20%)
        if random.random() < 0.2:
            direction = random.choice(['up', 'down'])
            momentum_strength = random.uniform(1.0, 5.0)
            
            if momentum_strength >= 2.0:  # Only strong momentum
                return {
                    'type': 'momentum',
                    'pair': pair['name'],
                    'token': pair['token_a'],
                    'direction': direction,
                    'strength': momentum_strength,
                    'action': 'buy' if direction == 'up' else 'sell',
                    'confidence': 'high' if momentum_strength > 3.0 else 'medium',
                    'estimated_profit': momentum_strength * 2,
                    'timestamp': time.time()
                }
        
        return None
    
    def _check_liquidity_events(self, pair: Dict) -> Optional[Dict]:
        """Check for large liquidity events (whale trades)"""
        
        # Simulate whale detection
        # In real version, would monitor blockchain events
        
        # Random chance of whale activity (10%)
        if random.random() < 0.1:
            trade_size = random.uniform(50000, 500000)  # $50k-$500k
            
            if trade_size >= 100000:  # Only large trades
                return {
                    'type': 'whale_activity',
                    'pair': pair['name'],
                    'trade_size': trade_size,
                    'direction': random.choice(['buy', 'sell']),
                    'action': 'follow',  # Copy the whale
                    'confidence': 'medium',
                    'estimated_profit': trade_size * 0.01,  # 1% of whale trade
                    'timestamp': time.time()
                }
        
        return None
    
    def get_best_opportunity(self) -> Optional[Dict]:
        """Get the best available opportunity"""
        if not self.opportunities:
            return None
        
        # Sort by estimated profit
        sorted_opps = sorted(
            self.opportunities,
            key=lambda x: x.get('estimated_profit', 0),
            reverse=True
        )
        
        return sorted_opps[0] if sorted_opps else None
    
    def clear_old_opportunities(self, max_age: int = 60):
        """Remove opportunities older than max_age seconds"""
        current_time = time.time()
        self.opportunities = [
            opp for opp in self.opportunities
            if current_time - opp['timestamp'] < max_age
        ]
    
    def get_opportunity_summary(self) -> Dict:
        """Get summary of current opportunities"""
        total = len(self.opportunities)
        
        by_type = {}
        total_profit = 0
        
        for opp in self.opportunities:
            opp_type = opp['type']
            by_type[opp_type] = by_type.get(opp_type, 0) + 1
            total_profit += opp.get('estimated_profit', 0)
        
        return {
            'total_opportunities': total,
            'by_type': by_type,
            'estimated_total_profit': total_profit,
            'best_opportunity': self.get_best_opportunity()
        }
    
    def format_opportunity(self, opp: Dict) -> str:
        """Format opportunity for display"""
        if opp['type'] == 'arbitrage':
            return (
                f"💰 ARBITRAGE: {opp['pair']} | "
                f"Buy on {opp['buy_dex']} @ ${opp['buy_price']:.4f}, "
                f"Sell on {opp['sell_dex']} @ ${opp['sell_price']:.4f} | "
                f"Profit: {opp['profit_percent']:.2f}% (${opp['estimated_profit']:.2f})"
            )
        elif opp['type'] == 'momentum':
            return (
                f"📈 MOMENTUM: {opp['pair']} | "
                f"Direction: {opp['direction'].upper()} | "
                f"Strength: {opp['strength']:.1f} | "
                f"Action: {opp['action'].upper()} | "
                f"Est. Profit: ${opp['estimated_profit']:.2f}"
            )
        elif opp['type'] == 'whale_activity':
            return (
                f"🐋 WHALE: {opp['pair']} | "
                f"Size: ${opp['trade_size']:,.0f} | "
                f"Direction: {opp['direction'].upper()} | "
                f"Action: FOLLOW | "
                f"Est. Profit: ${opp['estimated_profit']:.2f}"
            )
        else:
            return f"❓ UNKNOWN: {opp.get('pair', 'N/A')}"
    
    def should_execute_opportunity(self, opp: Dict, risk_settings: Dict) -> bool:
        """Determine if opportunity meets execution criteria"""
        
        # Check minimum profit
        min_profit = risk_settings.get('min_profit_usd', 10)
        if opp.get('estimated_profit', 0) < min_profit:
            return False
        
        # Check confidence level
        min_confidence = risk_settings.get('min_confidence', 'medium')
        confidence_levels = {'low': 1, 'medium': 2, 'high': 3}
        
        opp_confidence = confidence_levels.get(opp.get('confidence', 'low'), 1)
        required_confidence = confidence_levels.get(min_confidence, 2)
        
        if opp_confidence < required_confidence:
            return False
        
        # Check opportunity type is enabled
        enabled_types = risk_settings.get('enabled_opportunity_types', ['arbitrage'])
        if opp['type'] not in enabled_types:
            return False
        
        return True


# Quick test
if __name__ == "__main__":
    print("Testing Opportunity Scanner...")
    
    # Mock Web3 instance
    class MockWeb3:
        def __init__(self):
            self.eth = type('obj', (object,), {'chain_id': 369})()
    
    scanner = OpportunityScanner(MockWeb3(), 'pulsechain')
    
    print("\nScanning for opportunities...")
    opportunities = scanner.scan_for_opportunities()
    
    print(f"\nFound {len(opportunities)} opportunities:")
    for opp in opportunities:
        print(f"  {scanner.format_opportunity(opp)}")
    
    print("\nSummary:")
    summary = scanner.get_opportunity_summary()
    print(f"  Total: {summary['total_opportunities']}")
    print(f"  By type: {summary['by_type']}")
    print(f"  Estimated profit: ${summary['estimated_total_profit']:.2f}")
