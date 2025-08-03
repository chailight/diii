# OSC Support in diii

diii supports OSC (Open Sound Control) for routing messages between iii devices and other applications on the network.

## Architecture

The OSC functionality is split into two components:

- **`OSCClientManager`** (in `osc.py`): Handles outgoing OSC messages
- **`DiiiServer`** (in `server.py`): Handles incoming OSC messages and WebSocket connections

## Supported Commands

### Setup Commands

#### `^^^osc_tx_setup_dest(dest_index, host, port)`
Sets up an OSC destination with the specified host and port.

**Example:**
```
^^^osc_tx_setup_dest(1,localhost,7777)
```

#### `^^^osc_tx_setup_path(path_index, format, path)`
Sets up an OSC path with format and path information.

**Example:**
```
^^^osc_tx_setup_path(1,s,/test/message)
```

#### `^^^osc_rx_register(function, path, format)`
Registers an OSC handler for incoming messages (note: all messages are automatically logged).

**Example:**
```
^^^osc_rx_register(param_a,/param/a,i)
```

### Transmit Commands

#### `^^^osc_tx(dest_index, data)`
Sends an OSC message to a destination.

**Example:**
```
^^^osc_tx(1,{4,0,"ok"})
```

#### `^^^osc_tx_dest(dest_index, path_index, data)`
Sends an OSC message to a destination using a specific path.

**Example:**
```
^^^osc_tx_dest(1,1,{4,0,"ok"})
```

## How It Works

1. **Command Parsing**: When the iii device sends a `^^^osc_*` command, it's parsed in `iii.py` in the `process_line` method.

2. **Client Management**: The `OSCClientManager` class in `osc.py` handles:
   - Destination setup and management
   - Path setup and management  
   - Message sending

3. **Server Management**: The `DiiiServer` class in `server.py` handles:
   - OSC server startup and management
   - Incoming message reception
   - WebSocket server management

4. **UI Feedback**: The REPL shows OSC commands with special formatting in the output.

## OSC Server for Incoming Messages

diii includes an OSC server that listens for incoming messages from external applications:

- **Port**: 6667 (UDP)
- **Host**: localhost
- **Protocol**: OSC (Open Sound Control)

### Receiving Messages

External applications can send OSC messages to diii on `localhost:6667`. The server will:

1. Parse incoming OSC messages
2. **Print all received messages to the diii console** (no registration required!)
3. Log the received messages

### Example External Application Usage

Using a tool like `oscsend` (from liblo):

```bash
# Send a simple message
oscsend localhost 6667 /test/message s "hello"

# Send with multiple arguments
oscsend localhost 6667 /param/a i 42 f 3.14 s "test"
```

Or using Python with python-osc:

```python
from pythonosc import udp_client

client = udp_client.SimpleUDPClient("localhost", 6667)
client.send_message("/test/message", ["hello", "world"])
```

## Dependencies

The OSC functionality requires the `python-osc` package, which is included in the setup.py dependencies.

## Example Usage

1. Start diii:
   ```bash
   diii
   ```

2. The device can send OSC setup commands:
   ```
   ^^^osc_tx_setup_dest(1,localhost,7777)
   ^^^osc_tx_setup_path(1,s,/test/message)
   ```

3. These commands will automatically:
   - Create an OSC client for localhost:7777
   - Store the path information
   - Enable message routing

## Implementation Details

### Files Modified

- **`src/diii/osc.py`**: OSC client management module
- **`src/diii/server.py`**: Unified server module (WebSocket + OSC)
- **`src/diii/iii.py`**: Added OSC command handling
- **`src/diii/repl.py`**: Added OSC event display
- **`setup.py`**: Added python-osc dependency

### Key Classes

- **`OSCDestination`**: Represents an OSC destination (host, port)
- **`OSCPath`**: Represents an OSC path (format, path)
- **`OSCClientManager`**: Manages OSC client functionality
- **`DiiiServer`**: Manages both WebSocket and OSC servers

### Ports Used

- **WebSocket Server**: `localhost:6666` - For WebSocket connections
- **OSC Server**: `localhost:6667` - For incoming OSC messages (UDP)

The implementation gracefully handles cases where the `python-osc` package is not available, falling back to logging-only mode. 