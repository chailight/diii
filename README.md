# diii

A basic REPL for iii devices

A fork of [druid](https://github.com/monome/druid) (which is for [crow](https://github.com/monome/crow))

## Setup

Requirements:
- Python 3.6+
  - Windows & OS X: https://www.python.org/downloads/
  - Linux: `sudo apt-get install python3 python3-pip` or equivalent
- `pip` and `setuptools`
- `pyserial` and `prompt_toolkit`

Note: you might need to use `python` and `pip` instead of `python3` and `pip3` depending on your platform. If `python3` is not found, check that you have python >= 3.6 with `python --version`.

Install and run:
```bash
# Install diii
pip3 install monome-diii
# Run diii :)
diii
```

## diii

Start by running `diii`

- type q (enter) to quit.
- type h (enter) for a list of special commands.

- will reconnect to device after a disconnect / restart
- scrollable console history

Example:

```
  q to quit. h for help

> x=6

> print(x)
6

> q
```

Diagnostic logs are written to `diii.log`.

## OSC support

diii supports routing OSC (Open Sound Control) messages between connected iii devices and any other application on the network which can send or receive OSC.

### Outgoing OSC (from iii device)

diii can receive commands from the iii device to send OSC messages to external applications:

**Setup destinations:**
```
^^^osc_tx_setup_dest(1,localhost,7777)
```
Creates a table to remember which host/port correspond to each index.

**Setup paths:**
```
^^^osc_tx_setup_path(path_index, format, path)
```
Stores format and path information (which can be long and less desirable to repeatedly transmit over serial).

**Send messages:**
```
^^^osc_tx(1,{4,0,"ok"})
```
Sends an OSC message to destination 1.

```
^^^osc_tx_dest(dest_index, path_index, data)
```
Same but with specific destination and path indices.

### Incoming OSC (to iii device)

diii also includes an OSC server that listens for incoming messages from external applications:

- **Port**: 6667 (UDP)
- **Host**: localhost

External applications can send OSC messages to `localhost:6667` and they will appear in the diii console. For example:

```bash
# Using oscsend
oscsend localhost 6667 /test/message s "hello"

# Using Python
from pythonosc import udp_client
client = udp_client.SimpleUDPClient("localhost", 6667)
client.send_message("/test/message", ["hello", "world"])
```

**Register handlers:**
```
^^^osc_rx_register(function, path, format)
```
Sets up a table in diii to match incoming OSC commands against. If an OSC command matching `/param/a` arrives with data 4, diii sends serial `param_a(4)` which is executed as lua on the device.

For detailed OSC documentation, see [examples/README_OSC.md](examples/README_OSC.md).




## Command Line Interface

Sometimes you don't need the repl, but just want to upload/download scripts to/from device. You can do so directly from the command line with the `upload` and `download` commands.

### Upload

```
diii upload script.lua
```

Uploads the provided lua file `script.lua` to device and stores it in flash to be executed on boot.

### Download

```
diii download > feathers.lua
```

Grabs the script currently stored on device, and pastes the result into a new file `feathers.lua`.

