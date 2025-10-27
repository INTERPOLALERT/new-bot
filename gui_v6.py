"""
DEX Trading Bot v6.0 - Professional GUI Interface
Based on proven v3 design with v6 enhancements
"""

import sys
from pathlib import Path

# CRITICAL FIX: Add src to path
src_path = Path(__file__).parent / 'src'
if src_path.exists() and str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))

import customtkinter as ctk
from customtkinter import CTkFont
import tkinter as tk
from tkinter import ttk, messagebox
from typing import Dict, Optional, List
import threading
import time
from datetime import datetime
import queue

try:
    from main_v6 import TradingBotV6
except ImportError:
    print("❌ main_v6.py not found!")
    TradingBotV6 = None

# Configure appearance
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class TradingBotGUI(ctk.CTk):
    """Main GUI application"""
    
    def __init__(self):
        super().__init__()
        
        # Window configuration
        self.title("DEX Trading Bot v6.0 - Production Ready")
        self.geometry("1400x900")
        
        # Initialize bot
        if TradingBotV6:
            self.bot = TradingBotV6(network='pulsechain')
        else:
            self.bot = None
        
        # GUI state
        self.update_thread = None
        self.running_updates = False
        
        # Build GUI
        self.build_gui()
        
        # Start update loop
        self.start_gui_updates()
    
    def build_gui(self):
        """Build the GUI interface"""
        
        # Main container
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # === TOP BAR ===
        self.build_top_bar()
        
        # === TAB VIEW ===
        self.tabview = ctk.CTkTabview(self, width=1360, height=800)
        self.tabview.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="nsew")
        
        # Add tabs
        self.tabview.add("Dashboard")
        self.tabview.add("Wallet")
        self.tabview.add("Strategies")
        self.tabview.add("Positions")
        self.tabview.add("Activity")
        self.tabview.add("Settings")
        
        # Build each tab
        self.build_dashboard_tab()
        self.build_wallet_tab()
        self.build_strategies_tab()
        self.build_positions_tab()
        self.build_activity_tab()
        self.build_settings_tab()
    
    def build_top_bar(self):
        """Build top control bar"""
        top_frame = ctk.CTkFrame(self, height=80)
        top_frame.grid(row=0, column=0, padx=20, pady=20, sticky="ew")
        top_frame.grid_columnconfigure((1, 2, 3, 4), weight=1)
        
        # Title
        title_label = ctk.CTkLabel(
            top_frame,
            text="🚀 DEX TRADING BOT v6.0",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.grid(row=0, column=0, padx=20, pady=10, sticky="w")
        
        # Status indicator
        self.status_label = ctk.CTkLabel(
            top_frame,
            text="● STOPPED",
            text_color="red",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.status_label.grid(row=0, column=1, padx=10)
        
        # Start/Stop button
        self.start_button = ctk.CTkButton(
            top_frame,
            text="🚀 START BOT",
            command=self.toggle_bot,
            fg_color="green",
            hover_color="darkgreen",
            width=150,
            height=40
        )
        self.start_button.grid(row=0, column=2, padx=10)
        
        # Emergency stop button
        self.emergency_button = ctk.CTkButton(
            top_frame,
            text="🛑 EMERGENCY STOP",
            command=self.emergency_stop,
            fg_color="red",
            hover_color="darkred",
            width=150,
            height=40
        )
        self.emergency_button.grid(row=0, column=3, padx=10)
        
        # Network selector
        self.network_selector = ctk.CTkOptionMenu(
            top_frame,
            values=["pulsechain", "ethereum", "bsc", "polygon"],
            command=self.change_network,
            width=150
        )
        self.network_selector.set("pulsechain")
        self.network_selector.grid(row=0, column=4, padx=10)
    
    def build_dashboard_tab(self):
        """Build dashboard tab"""
        tab = self.tabview.tab("Dashboard")
        
        # Main stats frame
        stats_frame = ctk.CTkFrame(tab)
        stats_frame.pack(fill="x", padx=20, pady=20)
        
        # Stats labels
        self.balance_label = ctk.CTkLabel(stats_frame, text="Balance: $0.00", font=ctk.CTkFont(size=20))
        self.balance_label.pack(pady=10)
        
        self.profit_label = ctk.CTkLabel(stats_frame, text="Total P&L: $0.00", font=ctk.CTkFont(size=18))
        self.profit_label.pack(pady=5)
        
        self.trades_label = ctk.CTkLabel(stats_frame, text="Trades: 0 (0 winning, 0 losing)", font=ctk.CTkFont(size=16))
        self.trades_label.pack(pady=5)
        
        # Trading mode and balance controls
        controls_frame = ctk.CTkFrame(tab)
        controls_frame.pack(fill="x", padx=20, pady=10)
        
        mode_label = ctk.CTkLabel(controls_frame, text="Trading Mode:", font=ctk.CTkFont(size=14))
        mode_label.grid(row=0, column=0, padx=10, pady=10, sticky="w")
        
        self.mode_selector = ctk.CTkOptionMenu(
            controls_frame,
            values=["simulation", "paper", "live"],
            command=self.change_mode,
            width=150
        )
        self.mode_selector.set("simulation")
        self.mode_selector.grid(row=0, column=1, padx=10, pady=10)
        
        balance_label = ctk.CTkLabel(controls_frame, text="Trading Balance (USD):", font=ctk.CTkFont(size=14))
        balance_label.grid(row=1, column=0, padx=10, pady=10, sticky="w")
        
        self.balance_entry = ctk.CTkEntry(controls_frame, placeholder_text="1000", width=150)
        self.balance_entry.grid(row=1, column=1, padx=10, pady=10)
        
        apply_button = ctk.CTkButton(controls_frame, text="Apply", command=self.apply_balance, width=100)
        apply_button.grid(row=1, column=2, padx=10, pady=10)
    
    def build_wallet_tab(self):
        """Build wallet tab"""
        tab = self.tabview.tab("Wallet")
        
        # Wallet status
        self.wallet_status_label = ctk.CTkLabel(
            tab,
            text="Wallet: Not Connected",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="orange"
        )
        self.wallet_status_label.pack(pady=20)
        
        # Private key connection
        pk_frame = ctk.CTkFrame(tab)
        pk_frame.pack(fill="x", padx=20, pady=10)
        
        pk_label = ctk.CTkLabel(pk_frame, text="Private Key:", font=ctk.CTkFont(size=14))
        pk_label.pack(pady=5)
        
        self.pk_entry = ctk.CTkEntry(pk_frame, placeholder_text="Enter private key (64 hex characters)", width=500, show="*")
        self.pk_entry.pack(pady=5)
        
        pk_connect_button = ctk.CTkButton(pk_frame, text="Connect with Private Key", command=self.connect_private_key)
        pk_connect_button.pack(pady=10)
        
        # Seed phrase connection
        seed_frame = ctk.CTkFrame(tab)
        seed_frame.pack(fill="x", padx=20, pady=10)
        
        seed_label = ctk.CTkLabel(seed_frame, text="Seed Phrase:", font=ctk.CTkFont(size=14))
        seed_label.pack(pady=5)
        
        self.seed_entry = ctk.CTkEntry(seed_frame, placeholder_text="Enter 12 or 24 word seed phrase", width=500, show="*")
        self.seed_entry.pack(pady=5)
        
        seed_connect_button = ctk.CTkButton(seed_frame, text="Connect with Seed Phrase", command=self.connect_seed_phrase)
        seed_connect_button.pack(pady=10)
        
        # Wallet info display
        self.wallet_info_text = ctk.CTkTextbox(tab, width=700, height=300)
        self.wallet_info_text.pack(padx=20, pady=20)
        
        # Refresh button
        refresh_button = ctk.CTkButton(tab, text="🔄 Refresh Balances", command=self.refresh_wallet)
        refresh_button.pack(pady=10)
    
    def build_strategies_tab(self):
        """Build strategies tab"""
        tab = self.tabview.tab("Strategies")
        
        info_label = ctk.CTkLabel(tab, text="Enable/Disable Trading Strategies", font=ctk.CTkFont(size=18, weight="bold"))
        info_label.pack(pady=20)
        
        # Strategy checkboxes
        strategies = [
            "arbitrage",
            "yield_farming",
            "liquidity_sniping",
            "whale_tracking",
            "grid_trading",
            "market_making",
            "flash_loans"
        ]
        
        self.strategy_vars = {}
        
        for strategy in strategies:
            frame = ctk.CTkFrame(tab)
            frame.pack(fill="x", padx=20, pady=5)
            
            var = ctk.BooleanVar()
            checkbox = ctk.CTkCheckBox(
                frame,
                text=strategy.replace("_", " ").title(),
                variable=var,
                command=lambda s=strategy, v=var: self.toggle_strategy(s, v)
            )
            checkbox.pack(side="left", padx=20, pady=10)
            
            self.strategy_vars[strategy] = var
    
    def build_positions_tab(self):
        """Build positions tab"""
        tab = self.tabview.tab("Positions")
        
        # Open positions
        open_label = ctk.CTkLabel(tab, text="Open Positions", font=ctk.CTkFont(size=18, weight="bold"))
        open_label.pack(pady=10)
        
        self.open_positions_text = ctk.CTkTextbox(tab, width=1300, height=250)
        self.open_positions_text.pack(padx=20, pady=10)
        
        # Closed positions
        closed_label = ctk.CTkLabel(tab, text="Recent Closed Positions", font=ctk.CTkFont(size=18, weight="bold"))
        closed_label.pack(pady=10)
        
        self.closed_positions_text = ctk.CTkTextbox(tab, width=1300, height=250)
        self.closed_positions_text.pack(padx=20, pady=10)
    
    def build_activity_tab(self):
        """Build activity feed tab"""
        tab = self.tabview.tab("Activity")
        
        label = ctk.CTkLabel(tab, text="Activity Feed", font=ctk.CTkFont(size=18, weight="bold"))
        label.pack(pady=10)
        
        self.activity_text = ctk.CTkTextbox(tab, width=1300, height=650)
        self.activity_text.pack(padx=20, pady=10)
        
        # Clear button
        clear_button = ctk.CTkButton(tab, text="Clear Activity", command=self.clear_activity)
        clear_button.pack(pady=10)
    
    def build_settings_tab(self):
        """Build settings tab"""
        tab = self.tabview.tab("Settings")
        
        # Risk management settings
        risk_frame = ctk.CTkFrame(tab)
        risk_frame.pack(fill="x", padx=20, pady=20)
        
        risk_label = ctk.CTkLabel(risk_frame, text="Risk Management", font=ctk.CTkFont(size=16, weight="bold"))
        risk_label.pack(pady=10)
        
        # Stop loss
        sl_label = ctk.CTkLabel(risk_frame, text="Stop Loss (%)")
        sl_label.pack(pady=5)
        self.sl_entry = ctk.CTkEntry(risk_frame, placeholder_text="5")
        self.sl_entry.pack(pady=5)
        
        # Take profit
        tp_label = ctk.CTkLabel(risk_frame, text="Take Profit (%)")
        tp_label.pack(pady=5)
        self.tp_entry = ctk.CTkEntry(risk_frame, placeholder_text="10")
        self.tp_entry.pack(pady=5)
        
        # Apply button
        apply_risk_button = ctk.CTkButton(risk_frame, text="Apply Settings", command=self.apply_risk_settings)
        apply_risk_button.pack(pady=20)
    
    # === EVENT HANDLERS ===
    
    def toggle_bot(self):
        """Start/Stop the bot"""
        if not self.bot:
            self.log_activity("❌ Bot not initialized!")
            return
        
        if not self.bot.running:
            result = self.bot.start_bot()
            if result['success']:
                self.start_button.configure(text="⏸️ STOP BOT", fg_color="orange")
                self.status_label.configure(text="● RUNNING", text_color="green")
                self.log_activity("✅ Bot started successfully!")
            else:
                self.log_activity(f"❌ Failed to start: {result.get('error')}")
        else:
            result = self.bot.stop_bot()
            if result['success']:
                self.start_button.configure(text="🚀 START BOT", fg_color="green")
                self.status_label.configure(text="● STOPPED", text_color="red")
                self.log_activity("⏹️ Bot stopped")
    
    def emergency_stop(self):
        """Emergency stop"""
        if self.bot:
            result = self.bot.emergency_stop()
            if result['success']:
                self.log_activity("🛑 EMERGENCY STOP EXECUTED!")
                self.status_label.configure(text="● STOPPED", text_color="red")
                self.start_button.configure(text="🚀 START BOT", fg_color="green")
    
    def change_network(self, network: str):
        """Change network"""
        self.log_activity(f"🌐 Network changed to: {network}")
        # Would need to reinitialize bot with new network
    
    def change_mode(self, mode: str):
        """Change trading mode"""
        if self.bot:
            self.bot.set_mode(mode)
            self.log_activity(f"⚙️ Mode changed to: {mode}")
    
    def apply_balance(self):
        """Apply trading balance"""
        try:
            balance = float(self.balance_entry.get())
            if self.bot:
                self.bot.set_balance(balance)
                self.log_activity(f"💰 Trading balance set to: ${balance}")
        except ValueError:
            self.log_activity("❌ Invalid balance amount")
    
    def connect_private_key(self):
        """Connect wallet with private key"""
        pk = self.pk_entry.get()
        if self.bot and self.bot.backend and self.bot.backend.wallet_manager:
            result = self.bot.backend.wallet_manager.connect_with_private_key(
                pk, self.bot.web3, self.bot.network
            )
            if result['success']:
                self.wallet_status_label.configure(text=f"✅ Connected: {result['address'][:10]}...", text_color="green")
                self.log_activity(f"✅ Wallet connected: {result['address']}")
                self.update_wallet_display()
            else:
                self.log_activity(f"❌ Connection failed: {result.get('error')}")
    
    def connect_seed_phrase(self):
        """Connect wallet with seed phrase"""
        seed = self.seed_entry.get()
        if self.bot and self.bot.backend and self.bot.backend.wallet_manager:
            result = self.bot.backend.wallet_manager.connect_with_seed_phrase(
                seed, self.bot.web3, self.bot.network
            )
            if result['success']:
                self.wallet_status_label.configure(text=f"✅ Connected: {result['address'][:10]}...", text_color="green")
                self.log_activity(f"✅ Wallet connected: {result['address']}")
                self.update_wallet_display()
            else:
                self.log_activity(f"❌ Connection failed: {result.get('error')}")
    
    def refresh_wallet(self):
        """Refresh wallet balances"""
        self.log_activity("🔄 Refreshing wallet balances...")
        self.update_wallet_display()
    
    def update_wallet_display(self):
        """Update wallet info display"""
        if self.bot and self.bot.backend and self.bot.backend.wallet_manager:
            info = self.bot.backend.wallet_manager.get_wallet_info()
            
            self.wallet_info_text.delete("1.0", "end")
            self.wallet_info_text.insert("1.0", f"Connected: {info.get('connected')}\n")
            self.wallet_info_text.insert("end", f"Address: {info.get('address', 'N/A')}\n")
            self.wallet_info_text.insert("end", f"Network: {info.get('network', 'N/A')}\n")
            self.wallet_info_text.insert("end", f"Native Balance: {info.get('native_balance', 0):.6f}\n")
            self.wallet_info_text.insert("end", f"Total Value: ${info.get('total_value_usd', 0):.2f}\n")
    
    def toggle_strategy(self, strategy: str, var: ctk.BooleanVar):
        """Toggle strategy on/off"""
        if self.bot:
            if var.get():
                self.bot.enable_strategy(strategy)
                self.log_activity(f"✅ Enabled: {strategy}")
            else:
                self.bot.disable_strategy(strategy)
                self.log_activity(f"⏹️ Disabled: {strategy}")
    
    def apply_risk_settings(self):
        """Apply risk management settings"""
        try:
            sl = float(self.sl_entry.get())
            tp = float(self.tp_entry.get())
            if self.bot:
                self.bot.stop_loss_percent = sl / 100
                self.bot.take_profit_percent = tp / 100
                self.log_activity(f"✅ Risk settings applied: SL={sl}%, TP={tp}%")
        except ValueError:
            self.log_activity("❌ Invalid risk settings")
    
    def clear_activity(self):
        """Clear activity feed"""
        self.activity_text.delete("1.0", "end")
    
    def log_activity(self, message: str):
        """Log message to activity feed"""
        timestamp = time.strftime("%H:%M:%S")
        self.activity_text.insert("end", f"[{timestamp}] {message}\n")
        self.activity_text.see("end")
    
    # === GUI UPDATE LOOP ===
    
    def start_gui_updates(self):
        """Start GUI update thread"""
        self.running_updates = True
        self.update_thread = threading.Thread(target=self._update_loop, daemon=True)
        self.update_thread.start()
    
    def _update_loop(self):
        """Update GUI periodically"""
        while self.running_updates:
            try:
                self.after(0, self.update_gui_elements)
                time.sleep(2)
            except:
                pass
    
    def update_gui_elements(self):
        """Update GUI elements with latest data"""
        if not self.bot:
            return
        
        try:
            # Update status
            status = self.bot.get_status()
            
            # Update balance label
            if self.bot.mode == 'simulation':
                self.balance_label.configure(text=f"Balance: ${self.bot.simulation_balance:.2f} (Simulation)")
            elif self.bot.mode == 'paper':
                self.balance_label.configure(text=f"Balance: ${self.bot.paper_balance:.2f} (Paper)")
            else:
                self.balance_label.configure(text=f"Balance: ${self.bot.trading_balance:.2f} (Live)")
            
            # Update P&L
            self.profit_label.configure(text=f"Total P&L: ${status['total_profit']:.2f}")
            
            # Update trades
            self.trades_label.configure(
                text=f"Trades: {status['total_trades']} "
                f"({status['winning_trades']} winning, {status['losing_trades']} losing)"
            )
            
            # Update positions display
            self.update_positions_display()
            
        except Exception as e:
            pass
    
    def update_positions_display(self):
        """Update positions display"""
        if not self.bot:
            return
        
        try:
            # Open positions
            self.open_positions_text.delete("1.0", "end")
            if len(self.bot.open_positions) == 0:
                self.open_positions_text.insert("1.0", "No open positions")
            else:
                for pos_id, pos in self.bot.open_positions.items():
                    self.open_positions_text.insert("end", 
                        f"ID: {pos_id} | Token: {pos['token'][:10]}... | "
                        f"Amount: {pos['amount']:.4f} | P&L: ${pos['pnl']:.2f} ({pos['pnl_percent']:.2f}%)\n"
                    )
            
            # Closed positions (last 10)
            self.closed_positions_text.delete("1.0", "end")
            recent_closed = self.bot.closed_positions[-10:]
            if len(recent_closed) == 0:
                self.closed_positions_text.insert("1.0", "No closed positions")
            else:
                for pos in recent_closed:
                    self.closed_positions_text.insert("end",
                        f"ID: {pos['id']} | Token: {pos['token'][:10]}... | "
                        f"P&L: ${pos['pnl']:.2f} ({pos['pnl_percent']:.2f}%) | "
                        f"Reason: {pos.get('close_reason', 'unknown')}\n"
                    )
        except Exception as e:
            pass

# Run the app
if __name__ == "__main__":
    app = TradingBotGUI()
    app.mainloop()
