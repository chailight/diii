#!/usr/bin/env python3
"""
Standalone OSC server test
"""

import time
import sys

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
    """Test OSC server functionality"""
    
    # Create dispatcher
    disp = dispatcher.Dispatcher()
    
    # Add a default handler
    disp.set_default_handler(test_handler)
    
    # Start server
    server = osc_server.ThreadingOSCUDPServer(("localhost", 6668), disp)
    print("Starting test OSC server on localhost:6668...")
    
    # Start server in background thread
    import threading
    server_thread = threading.Thread(target=server.serve_forever)
    server_thread.daemon = True
    server_thread.start()
    
    print("Server started and running. Send messages to localhost:6668")
    print("Press Ctrl+C to stop the server...")
    
    try:
        # Keep the main thread alive
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nShutting down server...")
        server.shutdown()
        print("Server stopped.")


if __name__ == "__main__":
    main() 