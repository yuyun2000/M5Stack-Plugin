# `requests2` --- Network Request Module

`requests2` is M5Stack's HTTP client for MicroPython. It is based on
`urequests` and adds streaming uploads and the `requests2.urlencode`
helper.

## HTTPS and certificates

`requests2` accepts `http://` and `https://` URLs. For `https://`, it
wraps the connection with MicroPython's `ssl` module.

> Warning: `requests2` calls `ssl.wrap_socket()` with the default
> `cert_reqs=ssl.CERT_NONE`. HTTPS encrypts the connection, but this
> client does not verify the server certificate or use the firmware CA
> bundle. For sensitive data, use a client that verifies the server
> certificate and hostname.
A server that requires a client certificate or has no compatible TLS cipher
suite may cause the handshake to fail with `OSError`.

Connect the device to the network before running these examples. The first
reads the response body as text. Always close the response when finished, even
if you only check the status code.

```python
import requests2

response = requests2.get("https://httpbin.org/get", timeout=10)
try:
    print(response.status_code)
    print(response.text)
finally:
    response.close()
```
To send JSON, pass an object with `json=`. The client sets
`Content-Type: application/json` automatically.

```python
import requests2

response = requests2.post(
    "https://httpbin.org/post",
    json={"temperature": 24.5, "humidity": 48},
    timeout=10,
)
try:
    print(response.status_code)
    if 200 <= response.status_code < 300:
        print(response.json())
finally:
    response.close()
```
For a form, `urlencode()` joins the `key=value` pairs with `&`.
Percent-encode special characters in keys and values before calling it.

```python
import requests2

body = requests2.urlencode({"name": "M5Stack", "value": 1})
response = requests2.post(
    "https://httpbin.org/post",
    data=body,
    headers={"Content-Type": "application/x-www-form-urlencoded"},
    timeout=10,
)
try:
    print(response.status_code)
finally:
    response.close()
```

## Timeouts

All request helpers accept `timeout` in seconds. The default, `None`,
leaves the socket in blocking mode. Set a positive timeout to limit how long
an individual socket operation can wait.

The client calls `getaddrinfo()` before `socket.settimeout()`. DNS
resolution is outside this timeout. Connecting and reading or writing data can
each take time. A TLS handshake can involve several reads and writes, so the
whole request can take longer than `timeout`.

On UiFlow2 ESP32 builds, a socket timeout typically raises `OSError` with
error number `116`. Compare the error code with `errno.ETIMEDOUT` because
its numeric value varies by platform.

```python
import errno
import requests2

response = None
try:
    response = requests2.get("https://httpbin.org/get", timeout=5)
    print(response.status_code)
except OSError as exc:
    if exc.args and exc.args[0] == errno.ETIMEDOUT:
        print("Request timed out")
    else:
        print("Request failed", exc)
finally:
    if response is not None:
        response.close()
```
> Important: Use the final URL directly, especially for webhooks. When `requests2`
> follows a redirect, the next request uses the defaults `timeout=None`
> and `parse_headers=True`. Even with `timeout=5` on the first request,
> the next connection can block indefinitely.
For an absolute `Location` URL, `301`, `302` and `303` switch the
request to `GET` and discard the body. `307` and `308` keep the method.
An upload stream may already be exhausted. The client does not resolve
relative locations such as `/next`.

The CoreS3 example below uses the default blocking mode. Add `timeout=5` to
its `requests2.get()` call to limit socket waits. Reading `http_req.text`
consumes the body and closes the connection.

MicroPython Example

```python
import os, sys, io
import M5
from M5 import *
import requests2

label0 = None
http_req = None

def setup():
    global label0, http_req

    M5.begin()
    Widgets.fillScreen(0x222222)
    label0 = Widgets.Label("label0", 6, 6, 1.0, 0xFFFFFF, 0x222222, Widgets.FONTS.DejaVu18)

    http_req = requests2.get(
        "https://httpbin.org/get", headers={"Content-Type": "application/json"}
    )
    label0.setText(str(http_req.text))

def loop():
    global label0, http_req
    M5.update()

if __name__ == "__main__":
    try:
        setup()
        while True:
            loop()
    except (Exception, KeyboardInterrupt) as e:
        try:
            from utility import print_error_msg

            print_error_msg(e)
        except ImportError:
            print("please update to latest firmware")
```

## Function

### `requests2.request(method, url, data=None, json=None, headers={}, stream=None, auth=None, timeout=None, parse_headers=True) -> Response`

    Send the request and return a `Response` after reading the status line
    and headers. The body is read on first access.

    - Parameter `method` (`str`): HTTP method, such as `GET`, `POST` or `HEAD`.
    - Parameter `url` (`str`): URL of the network request.
    - Parameter `data`: Request body. Use `bytes` for binary data or UTF-8 text and
        `str` for ASCII text. For form data, prepare the body with
        `requests2.urlencode`. Dictionaries and lists are not encoded
        automatically.
    - Parameter `json`: Object to serialize with `ujson.dumps()`. The client sets
        `Content-Type: application/json`. Use only one of `json` and
        `data`.
    - Parameter `headers` (`dict`): HTTP headers to send. If you use `json=`, omit the
        `Content-Type` header to avoid sending it twice.
    - Parameter `stream`: Reserved for compatibility. The client currently ignores
        it.
    - Parameter `auth` (`tuple`): (optional) `(username, password)` tuple for HTTP Basic
        authentication.
    - Parameter `timeout`: Socket timeout in seconds for the initial request. See
        `requests2-timeouts`.
    - Parameter `parse_headers`: Set to `False` to omit `Response.headers`.
        Redirects and chunked responses are still checked.

    For non-ASCII text, pass `data=text.encode("utf-8")` so
    `Content-Length` counts bytes. For JSON containing non-ASCII characters,
    pass `data=ujson.dumps(obj).encode("utf-8")` and set
    `Content-Type: application/json` in `headers`.

    For streaming uploads, an iterator without a length, such as a binary file
    opened with `open(path, "rb")` on MicroPython, uses chunked transfer.
    The server must accept chunked uploads. The caller must close the file.
    Use `with open(path, "rb") as f:` and pass `data=f` inside the block.

    A non-iterable file-like object with `readinto()` can raise
    `TypeError` when the client calculates its length from `seek()`. For
    small files, passing the file contents as `bytes` avoids this
    limitation.

### `requests2.head(url, **kw) -> Response`

    Send a `HEAD` request and return a `Response`.

    - Parameter `url` (`str`): URL of the network request.
    - Parameter `kw`: request optional parameters, including `timeout`.

### `requests2.get(url, **kw) -> Response`

    Send a `GET` request and return a `Response`.

    - Parameter `url` (`str`): URL of the network request.
    - Parameter `kw`: request optional parameters, including `timeout`.

### `requests2.post(url, **kw) -> Response`

    Send a `POST` request and return a `Response`.

    - Parameter `url` (`str`): URL of the network request.
    - Parameter `kw`: request optional parameters, including `timeout`.

### `requests2.put(url, **kw) -> Response`

    Send a `PUT` request and return a `Response`.

    - Parameter `url` (`str`): URL of the network request.
    - Parameter `kw`: request optional parameters, including `timeout`.

### `requests2.patch(url, **kw) -> Response`

    Send a `PATCH` request and return a `Response`.

    - Parameter `url` (`str`): URL of the network request.
    - Parameter `kw`: request optional parameters, including `timeout`.

### `requests2.delete(url, **kw) -> Response`

    Send a `DELETE` request and return a `Response`.

    - Parameter `url` (`str`): URL of the network request.
    - Parameter `kw`: request optional parameters, including `timeout`.

### `requests2.urlencode(query) -> str`

    Join a dictionary into a `key=value&key=value` string for an
    `application/x-www-form-urlencoded` request body.

    - Parameter `query` (`dict`): keys and values to encode. `bytes` and `bytearray`
        keys and values are decoded as UTF-8; other values are converted with
        `str()`.

    This helper does not percent-encode keys or values. Encode spaces, `&`,
    `=`, `%`, `+`, non-ASCII characters and other reserved characters
    before calling `urlencode()`.

## class Response

## Methods

### `Response.headers`

    Response headers as a dictionary. This attribute is absent if the request
    that produced the response used `parse_headers=False`.

### `Response.status_code`

    Return the status code of the response.

### `Response.close() -> None`

    Close the connection and clear the cached body. Read any data you need
    before calling `close()`.

### `Response.content`

    Read the entire body as `bytes`, cache it and close the connection.
    Accessing `text` or calling `json()` uses the same cached body.

### `Response.text`

    Decode the body using `response.encoding`, which defaults to UTF-8.

### `Response.json()`

    Parse the body with `ujson.loads()`. A JSON object returns a `dict`
    and an array returns a `list`. A JSON scalar returns a string, number,
    boolean or `None`. Invalid JSON raises `ValueError`.

## Troubleshooting requests

Check `response.status_code` for HTTP errors such as `400` or `403`.
Read `response.text` for details before closing the response. DNS,
connection and TLS failures can raise `OSError` before a response is
available.

| Exception | Likely cause | What to check |
| --- | --- | --- |
| `OSError: [Errno -2] Name or service not known` | The host name could not be resolved. | Check the network connection, host name and DNS settings. For Wi-Fi, call `isconnected()` on the active WLAN interface. |
| `OSError: [Errno 113] ECONNABORTED` or `[Errno 104] ECONNRESET` | The connection was aborted or reset. | Check the URL and port. The client sends HTTP/1.0 with `Connection: close`. Confirm that the server accepts this request format. |
| `OSError: [Errno 116] ETIMEDOUT` (ESP32) | The server is unreachable or too slow, or the TLS handshake did not finish. | Check connectivity and the final URL. Increase `timeout` for slow operations. Before retrying a `POST`, check whether the server already processed it. |
| `ValueError: Unsupported Transfer-Encoding: chunked` | The server returned a chunked response, which the client does not decode. | Use an endpoint that returns an unchunked response, for example one with `Content-Length`. |
| `ValueError: HTTP error: BadStatusLine` | The peer did not return an HTTP status line. | Check the URL, scheme and port. A captive portal or a service that does not speak HTTP may have replied. |
| `ValueError: Unsupported protocol: ...` | The URL uses an unsupported scheme. | Use a complete `http://` or `https://` URL. A missing scheme or relative redirect can also cause a URL parsing error. |
| `NotImplementedError: Redirect ... not yet supported` | A non-2xx response includes `Location` with a status other than 301, 302, 303, 307 or 308. | Request the final URL directly. |

For `ECONNABORTED`, compare the request with a test from a PC using the same
URL, method and body. For webhooks, confirm that the final URL accepts
`POST` and check the service rate limits.
