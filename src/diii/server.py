import asyncio
import logging
import threading
import time
import websockets
from websockets.exceptions import ConnectionClosedError
from typing import Optional, Callable

logger = logging.getLogger(__name__)

try:
    from pythonosc import dispatcher
    from pythonosc import osc_server
    OSC_AVAILABLE = True
except ImportError:
    OSC_AVAILABLE = False
    logger.warning("python-osc not available. OSC functionality will be limited.")


class DiiiServer:

    def __init__(self, repl, host, port, osc_host="localhost", osc_port=6667):
        self.repl = repl
        self.host = host
        self.port = port
        self.osc_host = osc_host
        self.osc_port = osc_port
        self.osc_server: Optional[osc_server.ThreadingOSCUDPServer] = None
        self.osc_dispatcher = dispatcher.Dispatcher() if OSC_AVAILABLE else None
        self.osc_server_thread: Optional[threading.Thread] = None

    async def handle(self, websocket, path):
        (host, *args) = websocket.remote_address
        #self.repl.output(f'\n <ws connected: {host}>')
        self.repl.handlers['iii_output'].append(
            lambda output: asyncio.ensure_future(
                self.handle_output(websocket, output)
            )
        )
        try:
            async for message in websocket:
                self.repl.output(f'\n> {message}\n')
                self.repl.iii.writeline(message)
        except ConnectionClosedError as e:
            #self.repl.output(f'\n <ws disconnected: {host} ({e.code} {e.reason or "no reason"})>')
            pass
        else:
            #self.repl.output(f'\n <ws disconnected: {host}>')
            pass

    async def listen(self):
        # Start OSC server first
        self.start_osc_server()
        
        # Start WebSocket server
        self.repl.output(f'  <listening at ws://{self.host}:{self.port}>\n')
        await websockets.serve(self.handle, self.host, self.port)

    def start_osc_server(self):
        """Start the OSC server"""
        if not OSC_AVAILABLE:
            logger.warning("OSC not available, cannot start server")
            return
            
        try:
            # Add a default handler for all messages
            def default_handler(address, *args):
                msg = f"OSC received on {address}: {args}"
                logger.info(msg)
                self.repl.output(f"  <OSC> {address}: {args}\n")
                
            self.osc_dispatcher.set_default_handler(default_handler)
            
            # Start the OSC server
            self.osc_server = osc_server.ThreadingOSCUDPServer(
                (self.osc_host, self.osc_port), 
                self.osc_dispatcher
            )
            self.osc_server_thread = threading.Thread(target=self.osc_server.serve_forever)
            self.osc_server_thread.daemon = True
            self.osc_server_thread.start()
            
            # Wait a moment for the server to start
            time.sleep(0.1)
            logger.info(f"OSC server started on {self.osc_host}:{self.osc_port}")
            self.repl.output(f'  <listening for OSC at {self.osc_host}:{self.osc_port}>\n')
        except Exception as e:
            logger.error(f"Failed to start OSC server: {e}")

    async def handle_output(self, websocket, output):
        await websocket.send(output)
