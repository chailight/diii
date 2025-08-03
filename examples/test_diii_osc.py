#!/usr/bin/env python3
"""
Test that replicates diii's OSC server setup
"""

import time
import sys
import threading

try:
    from pythonosc import dispatcher
    from pythonosc import osc_server
    from pythonosc import udp_client
except ImportError:
    print("Error: python-osc package not found.")
    print("Install it with: pip install python-osc")
    sys.exit(1)


def test_handler(address, *args):
    """Test handler for OSC messages"""
    print(f"Received OSC message: {address} {args}")


def main():
    """Test OSC server setup like diii"""
    
    print("DEBUG: Starting OSC server test...")
    
    # Create dispatcher
    disp = dispatcher.Dispatcher()
    
    # Add a default handler
    def default_handler(address, *args):
        msg = f"OSC received on {address}: {args}"
        print(f"DEBUG: {msg}")
        
    disp.set_default_handler(default_handler)
    
    # Start server
    server = osc_server.ThreadingOSCUDPServer(("localhost", 6669), disp)
    print("DEBUG: Starting server on localhost:6669...")
    
    # Start server in background thread
    server_thread = threading.Thread(target=server.serve_forever)
    server_thread.daemon = True
    server_thread.start()
    
    print("DEBUG: Server thread started")
    time.sleep(1)
    
    # Send test message
    client = udp_client.SimpleUDPClient("localhost", 6669)
    print("DEBUG: Sending test message...")
    client.send_message("/test", ["hello"])
    
    print("DEBUG: Test message sent. Waiting...")
    time.sleep(2)
    
    print("DEBUG: Test complete.")


if __name__ == "__main__":
    main() 