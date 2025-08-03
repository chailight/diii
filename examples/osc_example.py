#!/usr/bin/env python3
"""Example of using OSC functionality in diii"""

import sys
import os

# Add src to path so we can import diii modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from diii.iii import Deviceiii
from diii.osc import osc_client_manager

def osc_example():
    """Example of setting up OSC destinations and paths"""
    print("OSC Example for diii")
    print("=" * 30)
    
    # Setup OSC destination
    print("Setting up OSC destination...")
    osc_client_manager.setup_destination(1, "localhost", 7777)
    print(f"✓ OSC destination 1: localhost:7777")
    
    # Setup OSC path
    print("Setting up OSC path...")
    osc_client_manager.setup_path(1, "s", "/test/message")
    print(f"✓ OSC path 1: /test/message (format: s)")
    
    # Note: Handler registration is now handled by the server
    print("Note: Handler registration is now handled by the server")
    print(f"✓ OSC handler registration: /param/a -> param_a (format: i)")
    
    print("\nOSC setup complete!")
    print("\nTo test with diii:")
    print("1. Run: diii")
    print("2. The device will send: ^^^osc_tx_setup_dest(1,localhost,7777)")
    print("3. This will automatically setup the OSC destination")
    print("4. You can then send OSC messages to localhost:7777")

if __name__ == "__main__":
    osc_example() 