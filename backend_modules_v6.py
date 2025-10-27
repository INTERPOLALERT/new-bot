"""
Backend Modules v4.0 - Aggregator and Loader
Centralizes imports and initialization of all backend modules
"""

import sys
from pathlib import Path

# CRITICAL FIX: Add src to path
src_path = Path(__file__).parent / 'src'
if src_path.exists() and str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))

# Core imports
from web3 import Web3
from typing import Dict, Optional
import json

# Import all backend modules
try:
    from wallet_manager_v6 import WalletManager
    WALLET_MANAGER_AVAILABLE = True
except ImportError as e:
    print(f"⚠️  wallet_manager_v6.py not available: {e}")
    WalletManager = None
    WALLET_MANAGER_AVAILABLE = False

try:
    from dex_router_v6 import DEXRouter
    DEX_ROUTER_AVAILABLE = True
except ImportError as e:
    print(f"⚠️  dex_router_v6.py not available: {e}")
    DEXRouter = None
    DEX_ROUTER_AVAILABLE = False

try:
    from swap_executor_v6 import SwapExecutor
    SWAP_EXECUTOR_AVAILABLE = True
except ImportError as e:
    print(f"⚠️  swap_executor_v6.py not available: {e}")
    SwapExecutor = None
    SWAP_EXECUTOR_AVAILABLE = False

try:
    from token_scanner_v6 import TokenScanner
    TOKEN_SCANNER_AVAILABLE = True
except ImportError as e:
    print(f"⚠️  token_scanner_v6.py not available: {e}")
    TokenScanner = None
    TOKEN_SCANNER_AVAILABLE = False

try:
    from state_manager_v6 import StateManager
    STATE_MANAGER_AVAILABLE = True
except ImportError as e:
    print(f"⚠️  state_manager_v6.py not available: {e}")
    StateManager = None
    STATE_MANAGER_AVAILABLE = False

try:
    from abi_manager_v6 import abi_manager
    ABI_MANAGER_AVAILABLE = True
except ImportError as e:
    print(f"⚠️  abi_manager_v6.py not available: {e}")
    abi_manager = None
    ABI_MANAGER_AVAILABLE = False

try:
    from slippage_calculator_v6 import SlippageCalculator
    SLIPPAGE_CALCULATOR_AVAILABLE = True
except ImportError as e:
    print(f"⚠️  slippage_calculator_v6.py not available: {e}")
    SlippageCalculator = None
    SLIPPAGE_CALCULATOR_AVAILABLE = False

try:
    from transaction_manager_v6 import TransactionManager
    TRANSACTION_MANAGER_AVAILABLE = True
except ImportError as e:
    print(f"⚠️  transaction_manager_v6.py not available: {e}")
    TransactionManager = None
    TRANSACTION_MANAGER_AVAILABLE = False

try:
    from route_optimizer_v6 import RouteOptimizer
    ROUTE_OPTIMIZER_AVAILABLE = True
except ImportError as e:
    print(f"⚠️  route_optimizer_v6.py not available: {e}")
    RouteOptimizer = None
    ROUTE_OPTIMIZER_AVAILABLE = False

# Optional modules (these can be missing without breaking the bot)
try:
    from api_manager_v6 import APIManager
    API_MANAGER_AVAILABLE = True
except ImportError:
    APIManager = None
    API_MANAGER_AVAILABLE = False

try:
    from strategy_engine_v6 import StrategyEngine
    STRATEGY_ENGINE_AVAILABLE = True
except ImportError:
    StrategyEngine = None
    STRATEGY_ENGINE_AVAILABLE = False

try:
    from risk_manager_v6 import RiskManager
    RISK_MANAGER_AVAILABLE = True
except ImportError:
    RiskManager = None
    RISK_MANAGER_AVAILABLE = False

try:
    from position_manager_v6 import PositionManager
    POSITION_MANAGER_AVAILABLE = True
except ImportError:
    PositionManager = None
    POSITION_MANAGER_AVAILABLE = False

try:
    from token_validator_v6 import TokenValidator
    TOKEN_VALIDATOR_AVAILABLE = True
except ImportError:
    TokenValidator = None
    TOKEN_VALIDATOR_AVAILABLE = False


class BackendModules:
    """Central class to manage all backend modules"""
    
    def __init__(self, web3_instance: Web3 = None, network: str = 'pulsechain'):
        self.web3 = web3_instance
        self.network = network
        
        # Core modules
        self.wallet_manager = None
        self.dex_router = None
        self.swap_executor = None
        self.token_scanner = None
        self.state_manager = None
        self.slippage_calculator = None
        self.transaction_manager = None
        self.route_optimizer = None
        
        # Optional modules
        self.api_manager = None
        self.strategy_engine = None
        self.risk_manager = None
        self.position_manager = None
        self.token_validator = None
        
        # Initialize available modules
        self.initialize_modules()
    
    def initialize_modules(self):
        """Initialize all available modules"""
        try:
            # Core modules
            if WALLET_MANAGER_AVAILABLE:
                self.wallet_manager = WalletManager()
            
            if STATE_MANAGER_AVAILABLE:
                self.state_manager = StateManager()
            
            # Network-dependent modules (require Web3)
            if self.web3:
                if DEX_ROUTER_AVAILABLE:
                    self.dex_router = DEXRouter(self.web3, self.network)
                
                if SWAP_EXECUTOR_AVAILABLE:
                    self.swap_executor = SwapExecutor(self.web3, self.network, self.wallet_manager)
                
                if TOKEN_SCANNER_AVAILABLE:
                    self.token_scanner = TokenScanner(self.web3)
                
                if SLIPPAGE_CALCULATOR_AVAILABLE:
                    self.slippage_calculator = SlippageCalculator(self.web3, self.network)
                
                if TRANSACTION_MANAGER_AVAILABLE:
                    self.transaction_manager = TransactionManager(self.web3, self.network)
                
                if ROUTE_OPTIMIZER_AVAILABLE:
                    self.route_optimizer = RouteOptimizer(self.web3, self.network)
                
                # Optional modules
                if API_MANAGER_AVAILABLE:
                    self.api_manager = APIManager()
                
                if STRATEGY_ENGINE_AVAILABLE:
                    self.strategy_engine = StrategyEngine(self.web3, self.network)
                
                if RISK_MANAGER_AVAILABLE:
                    self.risk_manager = RiskManager()
                
                if POSITION_MANAGER_AVAILABLE:
                    self.position_manager = PositionManager()
                
                if TOKEN_VALIDATOR_AVAILABLE:
                    self.token_validator = TokenValidator(self.web3, self.network)
            
        except Exception as e:
            print(f"Error initializing modules: {e}")
    
    def get_module_status(self) -> Dict:
        """Get status of all modules"""
        return {
            'core_modules': {
                'wallet_manager': WALLET_MANAGER_AVAILABLE,
                'dex_router': DEX_ROUTER_AVAILABLE,
                'swap_executor': SWAP_EXECUTOR_AVAILABLE,
                'token_scanner': TOKEN_SCANNER_AVAILABLE,
                'state_manager': STATE_MANAGER_AVAILABLE,
                'abi_manager': ABI_MANAGER_AVAILABLE,
                'slippage_calculator': SLIPPAGE_CALCULATOR_AVAILABLE,
                'transaction_manager': TRANSACTION_MANAGER_AVAILABLE,
                'route_optimizer': ROUTE_OPTIMIZER_AVAILABLE
            },
            'optional_modules': {
                'api_manager': API_MANAGER_AVAILABLE,
                'strategy_engine': STRATEGY_ENGINE_AVAILABLE,
                'risk_manager': RISK_MANAGER_AVAILABLE,
                'position_manager': POSITION_MANAGER_AVAILABLE,
                'token_validator': TOKEN_VALIDATOR_AVAILABLE
            }
        }
    
    def check_critical_modules(self) -> bool:
        """Check if all critical modules are available"""
        critical = [
            WALLET_MANAGER_AVAILABLE,
            DEX_ROUTER_AVAILABLE,
            SWAP_EXECUTOR_AVAILABLE,
            ABI_MANAGER_AVAILABLE
        ]
        return all(critical)
    
    def get_missing_modules(self) -> list:
        """Get list of missing modules"""
        status = self.get_module_status()
        missing = []
        
        for category, modules in status.items():
            for module_name, available in modules.items():
                if not available:
                    missing.append(module_name)
        
        return missing


# Module availability check function
def check_module_availability():
    """Print status of all modules"""
    print("\n" + "="*60)
    print("BACKEND MODULES V4 - STATUS CHECK")
    print("="*60)
    
    print("\n✅ CORE MODULES:")
    print(f"  {'Wallet Manager:':<25} {'✅' if WALLET_MANAGER_AVAILABLE else '❌'}")
    print(f"  {'DEX Router:':<25} {'✅' if DEX_ROUTER_AVAILABLE else '❌'}")
    print(f"  {'Swap Executor:':<25} {'✅' if SWAP_EXECUTOR_AVAILABLE else '❌'}")
    print(f"  {'Token Scanner:':<25} {'✅' if TOKEN_SCANNER_AVAILABLE else '❌'}")
    print(f"  {'State Manager:':<25} {'✅' if STATE_MANAGER_AVAILABLE else '❌'}")
    print(f"  {'ABI Manager:':<25} {'✅' if ABI_MANAGER_AVAILABLE else '❌'}")
    print(f"  {'Slippage Calculator:':<25} {'✅' if SLIPPAGE_CALCULATOR_AVAILABLE else '❌'}")
    print(f"  {'Transaction Manager:':<25} {'✅' if TRANSACTION_MANAGER_AVAILABLE else '❌'}")
    print(f"  {'Route Optimizer:':<25} {'✅' if ROUTE_OPTIMIZER_AVAILABLE else '❌'}")
    
    print("\n⚙️  OPTIONAL MODULES:")
    print(f"  {'API Manager:':<25} {'✅' if API_MANAGER_AVAILABLE else '⚠️  (optional)'}")
    print(f"  {'Strategy Engine:':<25} {'✅' if STRATEGY_ENGINE_AVAILABLE else '⚠️  (optional)'}")
    print(f"  {'Risk Manager:':<25} {'✅' if RISK_MANAGER_AVAILABLE else '⚠️  (optional)'}")
    print(f"  {'Position Manager:':<25} {'✅' if POSITION_MANAGER_AVAILABLE else '⚠️  (optional)'}")
    print(f"  {'Token Validator:':<25} {'✅' if TOKEN_VALIDATOR_AVAILABLE else '⚠️  (optional)'}")
    
    print("\n" + "="*60)
    
    # Check if critical modules are available
    critical_ok = all([
        WALLET_MANAGER_AVAILABLE,
        DEX_ROUTER_AVAILABLE,
        SWAP_EXECUTOR_AVAILABLE,
        ABI_MANAGER_AVAILABLE
    ])
    
    if critical_ok:
        print("✅ All critical modules are available!")
    else:
        print("❌ Some critical modules are missing!")
        print("\n🔧 Run: backend_modules_v6.bat to fix")
    
    print("="*60 + "\n")
    
    return critical_ok


# Auto-check on import
if __name__ == "__main__":
    check_module_availability()
