#!/usr/bin/env python3
"""
Simple OSC test to verify server functionality
"""

import time
import sys

try:
    from pythonosc import udp_client
except ImportError:
    print("Error: python-osc package not found.")
    print("Install it with: pip install python-osc")
    sys.exit(1)


def main():
    """Send a simple OSC message to test"""
    
    # Create OSC client
    client = udp_client.SimpleUDPClient("localhost", 6667)
    
    print("Sending simple OSC test message...")
    
    # Send a simple message
    client.send_message("/test", ["hello"])
    
    print("Message sent to localhost:6667")
    print("Check diii console for reception.")


if __name__ == "__main__":
    main() 