#!/usr/bin/env python3
"""
Test script for sending OSC messages to diii

This script demonstrates how external applications can send OSC messages
to the diii OSC server running on localhost:6667.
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
    """Send test OSC messages to diii"""
    
    # Create OSC client
    client = udp_client.SimpleUDPClient("localhost", 6667)
    
    print("Sending test OSC messages to diii (localhost:6667)")
    print("Make sure diii is running first!")
    print()
    
    # Test messages
    test_messages = [
        ("/test/message", ["hello", "from", "external", "app"]),
        ("/param/a", [42, 3.14, "test"]),
        ("/control/volume", [0.8]),
        ("/control/pan", [0.5]),
        ("/trigger/note", [60, 127, 1000]),  # note, velocity, duration
    ]
    
    for i, (path, args) in enumerate(test_messages, 1):
        print(f"Message {i}: {path} {args}")
        client.send_message(path, args)
        time.sleep(0.5)  # Small delay between messages
    
    print("\nAll test messages sent!")
    print("Check the diii console for received messages.")


if __name__ == "__main__":
    main() 