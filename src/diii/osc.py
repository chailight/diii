""" OSC client support for diii """

import logging
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)

try:
    from pythonosc import udp_client
    OSC_AVAILABLE = True
except ImportError:
    OSC_AVAILABLE = False
    logger.warning("python-osc not available. OSC functionality will be limited.")


@dataclass
class OSCDestination:
    """Represents an OSC destination with host and port"""
    host: str
    port: int


@dataclass
class OSCPath:
    """Represents an OSC path with format"""
    format: str
    path: str


class OSCClientManager:
    """Manages OSC clients for sending messages"""
    
    def __init__(self):
        self.destinations: Dict[int, OSCDestination] = {}
        self.paths: Dict[int, OSCPath] = {}
        self.clients: Dict[int, Optional[udp_client.SimpleUDPClient]] = {}
        
    def setup_destination(self, dest_index: int, host: str, port: int) -> None:
        """Setup an OSC destination"""
        self.destinations[dest_index] = OSCDestination(host, port)
        
        # Create OSC client if available
        if OSC_AVAILABLE:
            try:
                client = udp_client.SimpleUDPClient(host, port)
                self.clients[dest_index] = client
                logger.info(f"OSC destination {dest_index} setup: {host}:{port}")
            except Exception as e:
                logger.error(f"Failed to create OSC client for {host}:{port}: {e}")
                self.clients[dest_index] = None
        else:
            logger.info(f"OSC destination {dest_index} setup: {host}:{port} (OSC not available)")
        
    def setup_path(self, path_index: int, format_str: str, path: str) -> None:
        """Setup an OSC path"""
        self.paths[path_index] = OSCPath(format_str, path)
        logger.info(f"OSC path {path_index} setup: {path} ({format_str})")
        
    def send_message(self, dest_index: int, path: str, *args) -> bool:
        """Send an OSC message to a destination"""
        if not OSC_AVAILABLE:
            logger.warning("OSC not available, cannot send message")
            return False
            
        client = self.clients.get(dest_index)
        if client is None:
            logger.error(f"No OSC client for destination {dest_index}")
            return False
            
        try:
            client.send_message(path, args)
            logger.debug(f"OSC message sent to {dest_index}: {path} {args}")
            return True
        except Exception as e:
            logger.error(f"Failed to send OSC message: {e}")
            return False
        
    def get_destination(self, dest_index: int) -> Optional[OSCDestination]:
        """Get destination by index"""
        return self.destinations.get(dest_index)
        
    def get_path(self, path_index: int) -> Optional[OSCPath]:
        """Get path by index"""
        return self.paths.get(path_index)


# Global OSC client manager instance
osc_client_manager = OSCClientManager() 