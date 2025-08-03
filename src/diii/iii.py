import asyncio
import logging
import time
import os
from typing import List

import serial
import serial.tools.list_ports

from diii.exceptions import DeviceNotFoundError
from diii.osc import osc_client_manager


logger = logging.getLogger(__name__)

def find_serial_port(hwid):
    for portinfo in serial.tools.list_ports.comports():
        if hwid in portinfo.hwid: # must match VID:PID
            if os.name == "nt": # windows doesn't know the name of the device
                return portinfo
            if "iii" in portinfo.product: # more precise detection for linux/macos
                return portinfo
    raise DeviceNotFoundError(f"can't find iii device")

class Deviceiii:
    def __init__(self, serial=None):
        self.serial = None
        self.is_connected = False
        self.event_handlers = {}

    def find_device(self):
        portinfo = find_serial_port('USB VID:PID=CAFE:1101')
        try:
            return serial.Serial(
                portinfo.device,
                baudrate=115200,
                timeout=0.1,
            )
        except serial.SerialException as e:
            raise DeviceNotFoundError("can't open serial port", e)

    def __enter__(self):
        return self

    def __exit__(self, exc, exc_type, traceback):
        if self.is_connected:
            self.disconnect()

    def connect(self):
        self.serial = self.find_device()
        logger.info(f'connected to device on {self.serial.port}')

    def disconnect(self):
        if self.serial is not None:
            self.serial.close()

    def raise_event(self, event, *args, **kwargs):
        try:
            handlers = self.event_handlers[event]
        except KeyError:
            pass
        else:
            for handler in handlers:
                try:
                    handler(*args, **kwargs)
                except Exception as exc:
                    logger.error(f'error in command handler "{event}" ({handler}): {exc}')

    def replace_handlers(self, handlers):
        self.event_handlers = handlers

    def reconnect(self, err_event=False):
        try:
            self.connect()
            self.is_connected = True
            self.raise_event('connect')
        except Exception as exc:
            if self.is_connected or err_event:
                self.is_connected = False
                self.raise_event('connect_err', exc)

    def writebin(self, b):
        if len(b) % 64 == 0:
            b += b'\n'
        logger.debug(f'-> {b}')
        self.serial.write(b)

    def write(self, s):
        self.writebin(s.encode('utf-8'))

    def writeline(self, line):
        self.write(line + '\r\n')

    def writefile(self, fname):
        with open(fname) as f:
            logger.info(f'opened file: {f}')
            for line in f.readlines():
                self.writeline(line.rstrip())
                time.sleep(0.001)

    def _upload(self, fname, event, end):
        self.raise_event(event, fname)
        self.writeline('^^s')
        time.sleep(0.1)
        self.writefile(fname)
        time.sleep(0.1)
        self.writeline(end)
        time.sleep(0.1)
        self.writeline('^^z')

    def execute(self, fname):
        self._upload(fname, 'running', '^^e')

    def upload(self, fname):
        self._upload(fname, 'uploading', '^^w')

    def readbin(self, count):
        b = self.serial.read(count)
        if len(b) > 0:
            logger.debug(f'<- {b}')
        return b

    def read(self, count):
        return self.readbin(count).decode('utf-8')

    async def read_forever(self):
        while True:
            sleeptime = 0.001
            try:
                r = self.read(10000)
                if len(r) > 0:
                    lines = r.split('\n\r')
                    for line in lines:
                        self.process_line(line)
            except Exception as exc:
                if self.is_connected:
                    logger.error(f'lost connection: {exc}')
                sleeptime = 0.1
                self.reconnect()
            await asyncio.sleep(sleeptime)

    def process_line(self, line):
        if "^^" in line:
            cmds = line.split('^^')
            for cmd in cmds:
                t3 = cmd.rstrip().partition('(')
                if not any(t3):
                    continue
                evt = t3[0]
                args = t3[2].rstrip(')').split(',')
                
                # Handle OSC commands
                if evt.startswith('osc_'):
                    self.handle_osc_command(evt, args)
                else:
                    self.raise_event('iii_event', line, evt, args)
        elif len(line) > 0:
            self.raise_event('iii_output', line)
            
    def handle_osc_command(self, evt: str, args: List[str]):
        """Handle OSC-specific commands"""
        try:
            if evt == 'osc_tx_setup_dest':
                if len(args) >= 3:
                    dest_index = int(args[0])
                    host = args[1].strip()
                    port = int(args[2])
                    osc_client_manager.setup_destination(dest_index, host, port)
                    logger.info(f"OSC destination {dest_index} setup: {host}:{port}")
                    
            elif evt == 'osc_tx_setup_path':
                if len(args) >= 3:
                    path_index = int(args[0])
                    format_str = args[1].strip()
                    path = args[2].strip()
                    osc_client_manager.setup_path(path_index, format_str, path)
                    logger.info(f"OSC path {path_index} setup: {path} ({format_str})")
                    
            elif evt == 'osc_rx_register':
                if len(args) >= 3:
                    function = args[0].strip()
                    path = args[1].strip()
                    format_str = args[2].strip()
                    # Note: Handler registration is now handled by the server
                    logger.info(f"OSC handler registration: {path} -> {function} ({format_str})")
                    
            elif evt == 'osc_tx':
                if len(args) >= 2:
                    dest_index = int(args[0])
                    # Parse data array - this is a simplified version
                    data_str = ','.join(args[1:])
                    logger.info(f"OSC transmit to dest {dest_index}: {data_str}")
                    
                    # Try to send actual OSC message if we have a path
                    path = osc_client_manager.get_path(1)  # Default to path index 1
                    if path:
                        osc_client_manager.send_message(dest_index, path.path, data_str)
                    
            elif evt == 'osc_tx_dest':
                if len(args) >= 3:
                    dest_index = int(args[0])
                    path_index = int(args[1])
                    data_str = ','.join(args[2:])
                    logger.info(f"OSC transmit to dest {dest_index}, path {path_index}: {data_str}")
                    
                    # Try to send actual OSC message
                    path = osc_client_manager.get_path(path_index)
                    if path:
                        osc_client_manager.send_message(dest_index, path.path, data_str)
                    
        except (ValueError, IndexError) as e:
            logger.error(f"Error parsing OSC command {evt}: {e}")
            logger.error(f"Args: {args}")
