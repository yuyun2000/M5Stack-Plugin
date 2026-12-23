# Serial REPL device queries

UiFlow2 extends MicroPython's serial REPL with two native queries.
Interrupt the running program with `Ctrl-C` (`0x03`) and wait for an empty
friendly prompt (`>>> `) or raw prompt (`>`) before issuing either query.
No Python source, newline or `Ctrl-D` is required.

## Device identity: Ctrl-G

Send one byte, `Ctrl-G` (`0x07`). The response is a CRLF, one JSON line,
another CRLF, and the original prompt. For example, on StickS3:
```
{"bid":26,"mac":"AABBCCDDEEFF","fw":"V2.5.5"}
>>>
```
- `bid` is the firmware's compiled board ID, matching `M5.getBoard()`.
- `mac` is the default eFuse MAC, formatted as 12 uppercase hexadecimal
  digits, matching `machine.unique_id()` and the launcher. A hardware read
  failure returns an empty string.
- `fw` is the version in the running application's ESP-IDF descriptor.

This query works offline and does not read or return the access code.

## Connection information: Ctrl-O

Send one byte, `Ctrl-O` (`0x0F`). The response contains connection status and the access code:
```
{"wifi":{"status":"connected"},"server":{"status":"connected"},"access_code":"ABC123"}
>>>
```
`wifi` and `server` are objects whose `status` value is the string
`"connected"` or `"disconnected"`. The objects can be extended with
additional connection information without changing their existing fields.
Only connection status is returned today; configuration state, SSID and IP
are not inferred or reported.

Wi-Fi status matches the station's connected/IP-ready state. Server status
is driven by MQTT connected/disconnected events, not merely an attempt to
start a client. Ethernet-equipped boards may report Wi-Fi as disconnected
while the server is connected.

`access_code` is the most recently received code from the UiFlow2 server.
It is empty while disconnected or before the first code has been received.
After reconnecting, the cached code can be returned while waiting for the next
server response. Querying does not connect to the server or generate a new code.

## REPL behavior

Both queries preserve the REPL mode and globals. They do not reset the device,
resume an interrupted program, or emit the `OK`/`0x04` envelope used for
executing Python. A serialization allocation failure returns
`{"error":"no_memory"}` and restores the prompt.

Queries only apply at an empty top-level prompt. They are not processed inside
a compound statement, friendly paste mode, raw paste mode, or a raw source upload
that has already started. Existing reset, run and paste controls retain their
behavior. Normal application output and background logs share the serial port;
callers should identify the expected JSON fields and final prompt.

## Existing controls

- `Ctrl-A` (`0x01`): enter raw REPL from an empty friendly prompt.
- `Ctrl-B` (`0x02`): return to friendly REPL.
- `Ctrl-C` (`0x03`): interrupt execution or cancel input.
- `Ctrl-D` (`0x04`): execute buffered raw source, or soft-reset on empty input.
- `Ctrl-E` (`0x05`): enter friendly paste mode at an empty friendly prompt.

These are UiFlow2 extensions. Older firmware may ignore a query or return the
earlier combined `Ctrl-G` response containing `access_code` and `mac`.
Clients should use a timeout and check the returned fields.
