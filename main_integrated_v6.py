"""
DEX Trading Bot v4.0 - Main Entry Point
Integrated launcher with path fixing and GUI startup
"""

import sys
import os
from pathlib import Path

# CRITICAL FIX: Ensure proper Python path setup
def setup_python_path():
    """Setup Python path to find all modules"""
    # Get current directory
    current_dir = Path(__file__).parent
    
    # Add current directory to path
    if str(current_dir) not in sys.path:
        sys.path.insert(0, str(current_dir))
    
    # Add src directory to path
    src_dir = current_dir / 'src'
    if src_dir.exists() and str(src_dir) not in sys.path:
        sys.path.insert(0, str(src_dir))
    
    print(f"✓ Python path configured")
    print(f"  - Main dir: {current_dir}")
    print(f"  - Src dir: {src_dir}")

# Setup path before any imports
setup_python_path()

# Now import the main application
try:
    from main_v6 import TradingBotV6
    print("✓ Main bot module loaded")
except ImportError as e:
    print(f"❌ Error loading main_v6.py: {e}")
    print("\n🔧 Troubleshooting:")
    print("1. Make sure main_v6.py exists in the current directory")
    print("2. Run: backend_modules_v6.bat")
    print("3. Run: install_v6_global.bat")
    input("\nPress Enter to exit...")
    sys.exit(1)

try:
    from gui_v6 import TradingBotGUI
    print("✓ GUI module loaded")
except ImportError as e:
    print(f"❌ Error loading gui_v6.py: {e}")
    print("\n🔧 Troubleshooting:")
    print("1. Make sure gui_v6.py exists in the current directory")
    print("2. Install CustomTkinter: pip install customtkinter")
    input("\nPress Enter to exit...")
    sys.exit(1)

def main():
    """Main entry point"""
    print("\n" + "="*60)
    print("   DEX TRADING BOT V4.0 - PRODUCTION READY")
    print("="*60)
    print()
    
    try:
        # Create and run the GUI application
        print("🚀 Starting GUI...")
        app = TradingBotGUI()
        app.mainloop()
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Bot stopped by user (Ctrl+C)")
        
    except Exception as e:
        print(f"\n\n❌ Fatal error: {e}")
        print("\n🔧 Troubleshooting:")
        print("1. Check logs/ folder for detailed error logs")
        print("2. Run: SETUP_v6.bat to verify installation")
        print("3. Make sure all v4 files are present")
        
        import traceback
        print("\nFull error trace:")
        traceback.print_exc()
        
        input("\nPress Enter to exit...")
        sys.exit(1)

if __name__ == "__main__":
    main()
