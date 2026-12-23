# M5 BLE

M5 BLE is a library that M5Stack has developed by wrapping the Low Level BLE of
Micropython. It provides simpler and more user-friendly APIs.

M5 BLE requires Bluetooth support in the firmware. The standard UIFlow2
firmware includes Bluetooth on every M5Stack board except Unit PoE P4
(`M5STACK_Unit_PoEP4`), which is built with Bluetooth disabled. On a
firmware built without Bluetooth, `import bluetooth` fails, so
`from m5ble import M5BLE` raises `ImportError`.

Check availability at runtime:

```python
try:
    from m5ble import M5BLE
    print("M5 BLE available")
except ImportError:
    print("Bluetooth is not enabled in this firmware")
```
`bluetooth.BLE` is a singleton: all `M5BLE.Device` objects share the same
controller, and creating a new device reinitializes it, invalidating objects
created by the previous device. Create one `M5BLE.Device` and reuse it for
the lifetime of the application. M5 BLE installs its own event handler on the
controller, so do not use the raw `bluetooth.BLE` API on the same controller
while an `M5BLE.Device` is in use. For the raw API, see the MicroPython
`bluetooth module
<https://docs.micropython.org/en/latest/library/bluetooth.html>`_
documentation.

BLE Client example:
```
# client
import gc
import time
from m5ble import M5BLE

UUID_SERVICE1 = "6E400011-B5A3-F393-E0A9-E50E24DCCA9E"
UUID_SERVICE1_WR = "6E400012-B5A3-F393-E0A9-E50E24DCCA9E"
UUID_SERVICE1_RD = "6E400013-B5A3-F393-E0A9-E50E24DCCA9E"

UUID_SERVICE2 = "6E400021-B5A3-F393-E0A9-E50E24DCCA9E"
UUID_SERVICE2_WR = "6E400022-B5A3-F393-E0A9-E50E24DCCA9E"
UUID_SERVICE2_RD = "6E400023-B5A3-F393-E0A9-E50E24DCCA9E"

connected = False

def on_server_found(args):
    client, result = args
    name, addr_type, addr, adv_type, rssi, adv_data = result
    print(name, rssi)

def on_connected(client):
    global connected
    print(client._service_handle_map)
    connected = True
    ble.client.set_mtu(128)

def on_disconnected(args):
    global connected
    client, conn_handle, addr_type, addr = args
    connected = False

ble = M5BLE.Device(verbose=True)
ble.client.on_server_found(on_server_found)
ble.client.on_connected(on_connected)
ble.client.on_disconnected(on_disconnected)
ble.client.scan(target_name_prefix="M5")

try:
    while True:
        if connected:
            ble.client.write("Hello Service 1", UUID_SERVICE1_WR, UUID_SERVICE1)
            ble.client.write("Hello Service 2", UUID_SERVICE2_WR, UUID_SERVICE2)
            time.sleep(0.1)
            print(ble.client.read(UUID_SERVICE1_RD, UUID_SERVICE1))
            print(ble.client.read(UUID_SERVICE2_RD, UUID_SERVICE2))
        time.sleep(1)
except KeyboardInterrupt:
    gc.collect()
    print("\nExiting...")
```
BLE Server example:
```
# server
from m5ble import M5BLE

UUID_SERVICE1 = "6E400011-B5A3-F393-E0A9-E50E24DCCA9E"
UUID_SERVICE1_WR = "6E400012-B5A3-F393-E0A9-E50E24DCCA9E"
UUID_SERVICE1_RD = "6E400013-B5A3-F393-E0A9-E50E24DCCA9E"

UUID_SERVICE2 = "6E400021-B5A3-F393-E0A9-E50E24DCCA9E"
UUID_SERVICE2_WR = "6E400022-B5A3-F393-E0A9-E50E24DCCA9E"
UUID_SERVICE2_RD = "6E400023-B5A3-F393-E0A9-E50E24DCCA9E"

def onReceive(args):
    server, client = args
    print("onReceive")
    if client.any(UUID_SERVICE1_WR):
        client.write(client.read(UUID_SERVICE1_WR), UUID_SERVICE1_RD)
    if client.any(UUID_SERVICE2_WR):
        client.write(client.read(UUID_SERVICE2_WR), UUID_SERVICE2_RD)

ble = M5BLE.Device(verbose=True)
ble.server.add_service(UUID_SERVICE1, [
    ble.server.create_characteristic(UUID_SERVICE1_RD, notify=True, read=True),
    ble.server.create_characteristic(UUID_SERVICE1_WR, write=True),
])
ble.server.add_service(UUID_SERVICE2, [
    ble.server.create_characteristic(UUID_SERVICE2_RD, notify=True, read=True),
    ble.server.create_characteristic(UUID_SERVICE2_WR, write=True),
])
ble.server.on_receive(onReceive)
ble.server.start()
while True:
    pass
```

## M5BLE

## Constructor

### `class M5BLE.Device(name="M5UiFlow", buf_size=100, verbose=False)`

    Creates an M5BLE object and activates the BLE controller.

    - `name` The BLE broadcast name, used for device discovery and identification.
    - `buf_size` Reserved server buffer size. The server stores this value
      (default `100`) but does not use it to configure the BLE buffers or MTU.
    - `verbose` Pass `verbose=True` to print BLE events and debug messages.
      The second positional argument is `buf_size`.

    The constructor either returns a usable object or raises an exception; it
    never returns `None`.

    - `ImportError`: the firmware does not include Bluetooth support; this
      is raised when importing `m5ble`, before the constructor runs.
    - `OSError`: the Bluetooth controller failed to start, for example with
      `ETIMEDOUT` when the stack start times out.

    Check the result of the constructor before calling `deinit()`:

```python
from m5ble import M5BLE

ble = None
try:
    ble = M5BLE.Device(verbose=True)
    # Use ble.client or ble.server here.
except OSError as e:
    print("Bluetooth unavailable:", e)
finally:
    if ble is not None:
        ble.deinit()
```

## Device Methods

### `M5BLE.Device.get_mtu()`

    Retrieves the maximum transmission unit (MTU) for BLE connections, measured in bytes.

### `M5BLE.Device.deinit()`

    Deactivates the BLE controller and releases the resources it uses.

    Call this method only on an object returned by a successful
    `M5BLE.Device()` call. If construction raised an exception, no object
    exists: handle the failure in the constructor's `except` branch instead
    of calling `deinit()` in `finally`. `deinit()` is also called
    automatically when the device is used as a context manager.

    After `deinit()`, client and server operations such as `scan()` and
    `server.start()` raise `OSError` until a new `M5BLE.Device` is
    created. Calling `deinit()` again is harmless.

        from m5ble import M5BLE

        # deinit() runs automatically on leaving the with block.
        with M5BLE.Device() as ble:
            ble.server.start()
            while True:
                pass

## Client Methods

### `M5BLE.Device.client.on_connected(callback)`

    Sets the callback function for successful BLE connection.

    - `callback` Receives the client object as its only argument after
      service and characteristic discovery finishes.

### `M5BLE.Device.client.on_disconnected(callback)`

    Sets the callback function for BLE disconnection.

    - `callback` Receives a single tuple
      `(client, conn_handle, addr_type, addr)`.

### `M5BLE.Device.client.on_server_found(callback)`

    Registers a callback for each matching advertisement during a scan.

    - `callback` Receives a single tuple `(client, result)`.
      Each `result` is a tuple of
      `(name, addr_type, addr, adv_type, rssi, adv_data)`.

### `M5BLE.Device.client.on_scan_finished(callback)`

    Sets the callback function for the end of BLE scanning.

    - `callback` Receives a single tuple `(client, results)`.
      The list `results` contains the matching scan results in the same
      format as in `on_server_found()`.

### `M5BLE.Device.client.on_read_complete(callback)`

    Registers a callback for GATT read completion. The current firmware
    accepts the callback but does not invoke it.

    To receive notifications, register a callback with `on_notify()` and
    call `client.read(char_uuid, service_uuid)` to retrieve the buffered
    data. This call does not initiate a GATT read.

### `M5BLE.Device.client.on_notify(callback)`

    Sets the callback function for BLE notifications.

    - `callback` Receives the client object as its only argument when
      notification data is available.

### `M5BLE.Device.client.scan(timeout=2000, connect_on_found=True, target_name_prefix='M5UiFlow', target_uuid=None)`

    Starts an asynchronous scan and returns immediately. The client only
    processes connectable advertisements of type `ADV_IND` or `ADV_DIRECT_IND`.

    - `timeout` Scan timeout, in milliseconds, default is 2000ms.
    - `connect_on_found` With the default value `True`, the client stops
      scanning at the first match and then attempts to connect. Set this to
      `False` to collect multiple results without connecting.
    - `target_name_prefix` Matches the start of the advertised name.
      The default is `"M5UiFlow"`. Pass `None` or `""` to disable only the
      name filter.
    - `target_uuid` The current firmware stores this value but does not
      use it to filter scan results.

    Register callbacks with `on_server_found()` and `on_scan_finished()`
    before calling `scan()`. The first reports each match. The second
    reports the list of matches when scanning ends.

> Note: If no device is found, check that the peer sends connectable
> advertisements, that its name matches any prefix you set, and that
> `timeout` is long enough. Bluetooth and Wi-Fi share the 2.4 GHz
> radio, so heavy Wi-Fi traffic can reduce BLE throughput and cause scan
> results to be missed.

### `M5BLE.Device.client.connect(addr_type, addr)`

    Connects to a BLE device.

    - `addr_type` Device address type.
    - `addr` Device address.

### `M5BLE.Device.client.set_current_service_uuid(service_uuid)`

    Sets the UUID for the current service, allowing the omission of the service_uuid parameter when using any, read, write.

    - `service_uuid` UUID of the service.

### `M5BLE.Device.client.any(char_uuid, service_uuid=None)`

    Checks for data availability for reading, returns the byte size of the buffer if available.

    - `char_uuid` UUID of the characteristic.
    - `service_uuid` UUID of the service.

### `M5BLE.Device.client.read(char_uuid, service_uuid=None, sz=None)`

    Reads data from a BLE device.

    - `char_uuid` UUID of the characteristic.
    - `service_uuid` UUID of the service.
    - `sz` Number of bytes to read, None reads all available bytes.

### `M5BLE.Device.client.write(data, char_uuid, service_uuid=None)`

    Writes data to a BLE device.

    - `data` Data to be written.
    - `char_uuid` UUID of the characteristic.
    - `service_uuid` UUID of the service.

### `M5BLE.Device.client.close()`

    Closes the BLE connection.

### `M5BLE.Device.client.get_services()`

    Retrieves a list of BLE services.

### `M5BLE.Device.client.get_characteristics(service_uuid)`

    Retrieves a list of characteristics for a BLE service.

    - `service_uuid` UUID of the service.

### `M5BLE.Device.client.set_mtu(mtu)`

    Sets the maximum transmission unit (MTU) for BLE connections, in bytes.

    - `mtu` Size of the transmission unit, in bytes, ranging from 23-517. Note that not all devices support MTUs larger than 23.

## Server Methods

### `M5BLE.Device.server.clear_services()`

    Clears the added services.

### `M5BLE.Device.server.add_service(uuid, characteristics)`

    Adds a service

    - `uuid` UUID of the service
    - `characteristics` List of characteristics included in the service, created using create_characteristic

### `M5BLE.Device.server.create_characteristic(uuid, read, write, notify)`

    Creates a characteristic

    - `uuid` UUID of the characteristic
    - `read` Whether the characteristic is readable
    - `write`  Whether the characteristic is writable
    - `notify`  Whether the characteristic can notify

### `M5BLE.Device.server.start(interval_us)`

    Starts the BLE service

    - `interval_us` Broadcast interval time, in microseconds, default is 500000us.

### `M5BLE.Device.server.on_receive(callback)`

    Sets the callback function for receiving data on BLE.

    - `callback` Receives a single tuple `(server, client)`.
      The `client` object represents the connection to the remote device.

### `M5BLE.Device.server.on_connected(callback)`

    Sets the callback function for successful BLE device connection.

    - `callback` Receives a single tuple `(server, client)`.
      The `client` object represents the connection to the remote device.

### `M5BLE.Device.server.on_disconnected(callback)`

    Sets the callback function for BLE device disconnection.

    - `callback` Receives a single tuple `(server, client)`.
      The `client` object represents the connection to the remote device.

### `M5BLE.Device.server.get_client(index)`

        Retrieves a connected client

        - `index` Index of the client

### `M5BLE.Device.server.get_clients()`

    Retrieves a list of connected clients

## Server - connected_client_handle Methods

The `client` object in the `(server, client)` tuple passed to server
callbacks provides the following methods.

### `connected_client_handle.any(uuid)`

    Checks for data availability for reading, returns the byte size of the buffer if available.

    - `uuid` UUID of the characteristic.

### `connected_client_handle.read(uuid, sz=None)`

    Reads data from a BLE device.

    - `uuid` UUID of the characteristic.
    - `sz` Number of bytes to read, None reads all available bytes.

### `connected_client_handle.write(data, uuid)`

    Writes data to a BLE device.

    - `data` Data to be written.
    - `uuid` UUID of the characteristic.

### `connected_client_handle.close()`

    Disconnects the link
