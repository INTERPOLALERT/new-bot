# 🚀 DEX Trading Bot v4.0 - PRODUCTION READY

## ✨ Welcome to v4.0 - The Complete Live Trading System!

This is the **fully functional, production-ready** version with:
- ✅ **Real DEX integration** (PulseX, Uniswap, PancakeSwap, SushiSwap)
- ✅ **Actual blockchain transactions** (no more simulation-only)
- ✅ **Multi-chain token scanner** (see ALL your balances)
- ✅ **Complete state persistence** (never lose your progress)
- ✅ **Fixed all v3 bugs** (dictionary iteration, balance detection, etc.)
- ✅ **PulseChain optimized** (your primary trading network)

---

## 🎯 WHAT'S NEW IN V4

### **🔥 CRITICAL FIXES:**
1. ✅ **Fixed "dictionary changed size during iteration"** bug
2. ✅ **Real swap execution** - No more "Simulated execution failed"
3. ✅ **Wallet balance detection** - Shows ALL tokens across ALL chains
4. ✅ **Backend modules path** - Automatic src/ folder handling
5. ✅ **Error handling** - Better recovery from failures

### **🆕 NEW FEATURES:**
1. **Real DEX Router System** - Execute actual swaps on-chain
2. **Token Scanner** - Automatically detect all your tokens
3. **State Manager** - Save everything (trades, positions, settings)
4. **Slippage Protection** - Dynamic calculation based on liquidity
5. **Route Optimizer** - Find best multi-hop paths
6. **Transaction Manager** - Proper nonce handling & EIP-1559
7. **Enhanced GUI** - Live balance updates, save indicators

### **🌐 NETWORKS SUPPORTED:**
- **PulseChain** (PRIMARY - Your main trading network)
- Ethereum
- BSC (Binance Smart Chain)
- Polygon
- Arbitrum
- Optimism
- Avalanche
- Base

### **🔄 DEXs INTEGRATED:**
- **PulseX V1 & V2** (Uniswap V2 forks)
- Uniswap V2 & V3
- PancakeSwap V2 & V3
- SushiSwap
- QuickSwap (Polygon)
- TraderJoe (Avalanche)
- And more...

---

## 📦 QUICK START

### **Prerequisites:**
- ✅ Windows 11 (Home Edition compatible)
- ✅ Python 3.13 (or 3.9+)
- ✅ Internet connection

### **Installation (3 Easy Steps):**

#### **Step 1: Install Dependencies**
```batch
# Double-click this file:
install_v4_global.bat

# OR manually:
pip install -r requirements_v4.txt
```

#### **Step 2: Copy Backend Modules**
```batch
# Double-click this file (IMPORTANT SAFETY STEP):
backend_modules_v4.bat
```

#### **Step 3: Start the Bot**
```batch
# Double-click this file:
START_V4.bat

# OR manually:
python main_integrated_v4.py
```

**That's it! The bot should now launch with the GUI.**

---

## 🔧 CONFIGURATION

### **API Keys (Already Configured):**
Your API keys are already set up in the code:
- ✅ CoinMarketCap: Configured
- ✅ Moralis: Configured
- ✅ Etherscan: Configured
- ✅ CoinGecko: Configured

**Optional:** For extra security, you can move them to `.env` file:
1. Copy `.env.example` to `.env`
2. Keys are pre-filled, just save it
3. Bot will use .env if it exists, otherwise uses hardcoded keys

### **Network Settings:**
Edit `networks_v4.json` to customize:
- RPC endpoints
- DEX router addresses
- Common token addresses

Default network is **PulseChain** (as you requested).

---

## 💰 WALLET CONNECTION

### **Method 1: Private Key**
1. Go to "Wallet" tab
2. Enter your 64-character private key (with or without 0x)
3. Click "Connect with Private Key"

### **Method 2: Seed Phrase**
1. Go to "Wallet" tab
2. Enter your 12 or 24-word seed phrase
3. Click "Connect with Seed Phrase"

**⚠️ SECURITY:**
- Keys are NEVER logged or saved unencrypted
- Only used for signing transactions
- Consider using a separate wallet for trading

---

## 📊 TRADING MODES

### **1. Simulation Mode (DEFAULT - Safe Testing)**
- Uses fake balance (default $10,000)
- No real money involved
- Perfect for testing strategies
- Realistic price data

### **2. Paper Trading Mode (Advanced Testing)**
- Uses fake balance with real market data
- Tracks performance as if trading live
- No blockchain transactions
- Great for strategy validation

### **3. Live Mode (REAL TRADING - Use Carefully!)**
- Uses your actual wallet balance
- Executes real blockchain transactions
- COSTS REAL MONEY (trading fees + gas)
- **Start with small amounts ($1-10)**

---

## 🎮 HOW TO USE

### **Setting Your Balance:**
1. Go to **Dashboard** tab
2. Find "Trading Balance (USD)" field
3. Enter any amount starting from $1
4. Click **Apply**
5. Bot will now respect this balance limit

### **Enabling Strategies:**
1. Go to **Strategies** tab
2. Check the strategies you want to use:
   - **Arbitrage** (Recommended for beginners)
   - **Yield Farming**
   - **Liquidity Sniping** (Advanced)
   - **Whale Tracking**
   - **Grid Trading**
   - **Market Making**
   - **Flash Loans** (Advanced)
3. Click ⚙️ **Settings** for each to customize

### **Starting Trading:**
1. Set your balance
2. Enable desired strategies
3. Select network (default: PulseChain)
4. Click **🚀 START BOT**
5. Monitor the Activity Feed

### **Viewing Balances:**
After connecting wallet, balances auto-refresh:
- Native token (PLS, ETH, BNB, etc.)
- All ERC20 tokens you hold
- USD value estimates
- Multi-chain aggregation

---

## 🛡️ SAFETY FEATURES

### **Built-in Protections:**
- ✅ **Token Validation** - Honeypot detection before trading
- ✅ **Slippage Protection** - Automatic revert if price moves too much
- ✅ **Position Size Limits** - Can't exceed max % of portfolio
- ✅ **Daily Loss Limits** - Stops trading if losses exceed threshold
- ✅ **Stop Loss / Take Profit** - Automatic position management
- ✅ **Gas Limit Checks** - Won't execute if gas too expensive
- ✅ **Balance Verification** - Can't trade more than you have
- ✅ **Emergency Stop Button** - Instant halt + close all positions

### **Risk Management Settings:**
Go to **Settings** tab to adjust:
- Max Position Size (default: 5%)
- Stop Loss (default: 5%)
- Take Profit (default: 10%)
- Daily Loss Limit (default: 10%)

---

## 📁 FILE STRUCTURE

```
dex_bot_v4/
│
├── Core Files
│   ├── main_integrated_v4.py      # Entry point
│   ├── main_v4.py                 # Main bot logic
│   ├── gui_v4.py                  # User interface
│
├── Backend Modules (src/ folder)
│   ├── wallet_manager_v4.py       # Wallet & transactions
│   ├── dex_router_v4.py           # DEX integration
│   ├── swap_executor_v4.py        # Swap execution
│   ├── token_scanner_v4.py        # Balance detection
│   ├── state_manager_v4.py        # Save/load system
│   ├── abi_manager_v4.py          # Contract ABIs
│   ├── slippage_calculator_v4.py  # Slippage protection
│   ├── route_optimizer_v4.py      # Path finding
│   ├── transaction_manager_v4.py  # Nonce & gas
│   └── ... (other backend modules)
│
├── Configuration
│   ├── networks_v4.json           # Network configs
│   ├── config_v4.yaml             # User settings
│   ├── .env.example               # API keys template
│   └── requirements_v4.txt        # Python packages
│
├── Batch Files
│   ├── START_V4.bat               # Quick start
│   ├── install_v4_global.bat      # Install dependencies
│   ├── backend_modules_v4.bat     # Copy modules to src/
│   ├── fixed_web_v4.bat           # Fix Web3 issues
│   └── setup_v4.bat               # One-click setup
│
└── Documentation
    ├── README_V4.md               # This file
    ├── CHANGELOG_V4.md            # What changed
    └── TRADING_GUIDE_V4.md        # Detailed trading guide
```

---

## 🔄 STATE PERSISTENCE (NEW IN V4!)

### **Auto-Save System:**
Your bot state is automatically saved:
- ✅ After every trade
- ✅ On position open/close
- ✅ Every 60 seconds
- ✅ When closing the app
- ✅ Before emergency stop

### **What Gets Saved:**
- All open positions
- Recent closed positions
- Strategy settings
- Risk parameters
- Performance metrics
- Wallet balances (not keys!)

### **Recovery:**
If the bot crashes:
1. Restart the bot
2. It will automatically restore your last state
3. Open positions will be reloaded with current prices
4. You can continue from where you left off

**Save Location:** `data/state_v4.json` + SQLite backup

---

## 🐛 TROUBLESHOOTING

### **"Module not found" errors:**
```batch
# Run this to copy all modules to src/:
backend_modules_v4.bat
```

### **"Web3 import error":**
```batch
# Run this to fix Web3:
fixed_web_v4.bat

# OR manually:
pip uninstall web3 -y
pip install web3==7.14.0
```

### **"Dictionary changed size during iteration":**
✅ **FIXED IN V4!** This error should no longer occur.

### **Wallet balance showing $0:**
1. Make sure wallet is connected (green indicator)
2. Wait 10-20 seconds for token scan to complete
3. Check if you're on the correct network
4. Try switching networks and back

### **Trades failing:**
1. Check your wallet has sufficient balance
2. Verify network is selected correctly
3. Ensure token has enough liquidity
4. Check gas price isn't too high

---

## 📈 PERFORMANCE TIPS

### **For PulseChain (Your Primary Network):**
- ✅ Gas is ~1000x cheaper than Ethereum
- ✅ Can profitably trade smaller amounts
- ✅ Focus on HEX/PLSX pairs (high volume)
- ✅ Use slippage of 0.5-1% (low gas makes it feasible)

### **Strategy Recommendations:**
1. **Start with Arbitrage:** Lowest risk, consistent small profits
2. **Add Yield Farming:** Passive income while holding
3. **Try Grid Trading:** Works well in sideways markets
4. **Advanced: Flash Loans:** High profit potential, high complexity

### **Capital Allocation:**
- Week 1: $1-10 (learning phase)
- Week 2-4: $10-50 (validation phase)
- Month 2+: Scale based on proven performance

---

## 🎯 PULSECHAIN FOCUS

Since most of your trading will be on PulseChain:

### **PulseChain Advantages:**
- ⚡ **Super low gas** (~$0.01 per transaction)
- 🚀 **Fast blocks** (10 seconds)
- 💰 **Trade profitably with small amounts**
- 🔄 **PulseX V1 & V2 fully integrated**

### **Common PulseChain Tokens (Pre-configured):**
- PLS (native)
- WPLS (wrapped PLS)
- HEX
- PLSX
- INC
- DAI (from Ethereum bridge)
- USDC (from Ethereum bridge)
- USDT (from Ethereum bridge)

### **PulseX Trading Tips:**
- Use V2 router for most trades (better liquidity)
- HEX pairs have deepest liquidity
- Bridge tokens maintain same addresses as Ethereum
- Take advantage of low gas for frequent trading

---

## ⚙️ ADVANCED CONFIGURATION

### **Custom RPC Endpoints:**
Edit `networks_v4.json`:
```json
"pulsechain": {
  "rpcs": [
    "https://rpc.pulsechain.com",        # Primary
    "https://rpc-pulsechain.g4mm4.io",   # Fallback 1
    "https://pulsechain.publicnode.com"  # Fallback 2
  ]
}
```

### **Adding Custom Tokens:**
In GUI:
1. Go to Wallet tab
2. Click "Add Token"
3. Enter contract address
4. Bot will fetch name, symbol, decimals automatically

### **Strategy Customization:**
Each strategy has configurable parameters:
- Min profit threshold
- Max position size
- Risk level
- Timing parameters

Access via **Strategies** tab → **⚙️ Settings** button

---

## 📊 MONITORING & ANALYTICS

### **Real-Time Metrics:**
- Total P&L
- Today's P&L
- Open Positions
- Win Rate
- Best/Worst Trade
- Average Hold Time

### **Activity Feed:**
- All trades executed
- Errors encountered
- System notifications
- Balance updates
- Position changes

### **Export Data:**
1. Go to Positions tab
2. Click "Export"
3. Saves to CSV/JSON for analysis

---

## 🔐 SECURITY BEST PRACTICES

1. **Never share your private keys or seed phrase**
2. **Use a separate wallet for trading** (not your main holdings)
3. **Start with small amounts** ($1-10 for testing)
4. **Enable 2FA on exchanges** (if applicable)
5. **Keep your API keys secure** (don't commit .env to git)
6. **Run bot on a secure machine** (updated Windows, antivirus)
7. **Monitor bot activity regularly** (don't leave unattended)
8. **Set conservative risk limits** (5% position size, 10% daily loss)

---

## 🆘 SUPPORT & ISSUES

### **Common Issues & Fixes:**

| Issue | Solution |
|-------|----------|
| Module not found | Run `backend_modules_v4.bat` |
| Web3 import error | Run `fixed_web_v4.bat` |
| Balance not showing | Wait 20s after connecting, or switch networks |
| Trades not executing | Check wallet balance & network selection |
| High gas preventing trades | Lower gas limit in settings or wait for cheaper gas |
| Dictionary iteration error | Restart bot (fixed in v4) |

### **Getting Help:**
1. Check this README
2. Check TRADING_GUIDE_V4.md for detailed instructions
3. Review error messages in Activity Feed
4. Check logs folder for detailed error logs

---

## 📝 CHANGELOG

### **v4.0 - PRODUCTION RELEASE**
- ✅ Real DEX integration (PulseX, Uniswap, PancakeSwap, SushiSwap)
- ✅ Multi-chain token scanner (Moralis API)
- ✅ Complete state persistence
- ✅ Fixed dictionary iteration bug
- ✅ Fixed wallet balance detection
- ✅ Fixed backend modules path handling
- ✅ Added slippage protection
- ✅ Added route optimization
- ✅ Added transaction manager
- ✅ Enhanced GUI with live updates
- ✅ PulseChain optimized
- ✅ Web3 compatibility (both 6.11.3 and 7.14.0)
- ✅ Python 3.13 compatible
- ✅ Auto-save system
- ✅ Enhanced error handling
- ✅ Better gas estimation

### **v3.0 - INITIAL RELEASE**
- Basic simulation trading
- 8 strategies
- Multi-network support
- GUI interface

---

## 🚀 FUTURE ENHANCEMENTS (Planned)

- [ ] Mobile app companion
- [ ] Telegram bot notifications
- [ ] Advanced backtesting engine
- [ ] Machine learning price prediction
- [ ] Social trading features
- [ ] Portfolio rebalancing automation
- [ ] Tax report generation
- [ ] Multi-wallet support
- [ ] Custom strategy scripting

---

## ⚖️ DISCLAIMER

**IMPORTANT:** This software is provided "AS IS" without warranty of any kind.

- ⚠️ **Cryptocurrency trading involves significant risk**
- ⚠️ **You can lose all invested capital**
- ⚠️ **Past performance does not guarantee future results**
- ⚠️ **Always start with small amounts for testing**
- ⚠️ **Never invest more than you can afford to lose**
- ⚠️ **Do your own research before trading**
- ⚠️ **The developers are not responsible for any losses**

**USE AT YOUR OWN RISK!**

---

## 📜 LICENSE

This project is for educational and personal use only.

---

## 🙏 ACKNOWLEDGMENTS

- Uniswap for pioneering AMM technology
- PulseChain for the low-cost blockchain
- Web3.py for Python Ethereum integration
- CustomTkinter for the modern GUI
- All contributors and testers

---

## 📞 FINAL NOTES

**You're now ready to trade live!**

Remember:
1. ✅ Start in **Simulation Mode** first
2. ✅ Test thoroughly with **Paper Trading**
3. ✅ Begin **Live** trading with $1-10
4. ✅ Monitor closely for first week
5. ✅ Scale up gradually based on performance

**Happy Trading! 🚀📈💰**

---

*DEX Trading Bot v4.0 - Built with ❤️ for the crypto community*

*Last Updated: October 27, 2025*
