
# class Player

All `Player` objects in a program share one underlying ADF player. Only one
audio stream can play at a time: calling `play()` on any instance stops the
current stream. A playback sends its state events to the callback owned by the
`Player` object that started it.

> Note: The `audio` module is only included in firmware built with the ADF audio
> stack. On boards without it, `from audio import Player` raises
> `ImportError`.
## class audio.Player

## Constructors

### `class audio.Player(state_callback)`

    Create a Player.

    - Parameter `state_callback` (`callable`): Called when the player state changes, or
        `None` to disable notifications. The callback receives one argument,
        a `dict` with the keys `status` (one of the `STATUS_*`
        constants), `err_msg` (the error code when `status` is
        `STATUS_ERROR`) and `media_src`. The callback is scheduled by the
        MicroPython VM, so it runs from the interpreter loop rather than the
        audio task; keep it short.

    The argument is required. Pass `None` when you do not need notifications,
    for example when playing with `sync=True`.

## Methods

### `Player.play(uri, pos=0, volume=-1, sync=True, verify=None)`

    Play the audio file.

    - Parameter `uri` (`str`): The uri of the audio file. e.g. "file:///flash/test.mp3", "file:///sd/test.mp3", "https://dl.espressif.com/dl/audio/ff-16b-2c-44100hz.mp3"
    - Parameter `pos` (`int`): The position to start playing, in byte.
    - Parameter `volume` (`int`): The volume of the player, 0-100. -1 means the default volume.
    - Parameter `sync` (`bool`): Whether to play synchronously.
    - Parameter `verify` (`str`): ssl verify, default is None.

    - Returns: An audio error code. `audio.AUDIO_OK` (`0`) indicates success.

    With `sync=True`, `play()` blocks until playback ends. Check its
    return code for the result. Synchronous playback does not send state
    events to the callback.

    With `sync=False`, the return code tells you whether playback
    started. On success, use the callback or poll `Player.get_state`.
    Only `Player.STATUS_FINISHED` means the stream reached its end.
    Handle `Player.STATUS_STOPPED` and `Player.STATUS_ERROR` separately.

    Upload a short MP3 file to `/flash/res/audio/test.mp3` before
    running either example. Both examples wait up to 30 seconds after
    `play()` returns, including time spent paused. Increase
    `TIMEOUT_MS` for longer files.

    Use a callback to save the final status and error code. The main
    loop waits for the result and reports it.

```python
import time
import M5
import audio
from audio import Player

M5.begin()
TIMEOUT_MS = 30000
result = None

def on_state(state):
    global result
    status = state["status"]
    if status in (Player.STATUS_FINISHED, Player.STATUS_STOPPED, Player.STATUS_ERROR):
        result = (status, state["err_msg"])

player = Player(on_state)
rc = player.play("file://flash/res/audio/test.mp3", sync=False)
if rc != audio.AUDIO_OK:
    print("Playback failed to start:", rc)
else:
    start = time.ticks_ms()
    while result is None and time.ticks_diff(time.ticks_ms(), start) < TIMEOUT_MS:
        time.sleep_ms(50)

    if result is None:
        player.stop()
        print("Playback timed out")
    else:
        status, err_msg = result
        if status == Player.STATUS_FINISHED:
            print("Playback finished")
        elif status == Player.STATUS_STOPPED:
            print("Playback stopped")
        else:
            print("Playback error:", err_msg)
```
    To wait without a callback, pass `None` to `Player` and poll
    `Player.get_state`. Playback may resume after a pause.

```python
import time
import M5
import audio
from audio import Player

M5.begin()
TIMEOUT_MS = 30000
player = Player(None)
rc = player.play("file://flash/res/audio/test.mp3", sync=False)
if rc != audio.AUDIO_OK:
    print("Playback failed to start:", rc)
else:
    start = time.ticks_ms()
    while True:
        state = player.get_state()
        status = state["status"]
        if status == Player.STATUS_FINISHED:
            print("Playback finished")
            break
        if status == Player.STATUS_STOPPED:
            print("Playback stopped")
            break
        if status == Player.STATUS_ERROR:
            print("Playback error:", state["err_msg"])
            break
        if time.ticks_diff(time.ticks_ms(), start) >= TIMEOUT_MS:
            player.stop()
            print("Playback timed out")
            break
        time.sleep_ms(50)
```
### `Player.play_raw(data, sample=16000, stereo=False, bits=16, pos=0, volume=-1, sync=True)`

    Play a raw PCM buffer.

    - Parameter `data` (`bytes`): PCM samples stored as signed integers in little-endian
        byte order. Mono by default; with `stereo=True` the samples are
        interleaved left and right.
    - Parameter `sample` (`int`): Source sample rate in Hz. The valid range is `8000` to
        `96000`; the pipeline resamples the data to 48 kHz for the I2S output.
    - Parameter `stereo` (`bool`): Whether the samples are interleaved stereo.
    - Parameter `bits` (`int`): Bits per sample, `16` by default. The I2S output is
        always 16-bit; use `16` unless you have verified another width on
        your board.
    - Parameter `pos` (`int`): The byte offset in `data` to start from.
    - Parameter `volume` (`int`): The volume of the player, 0-100. -1 means the default volume.
    - Parameter `sync` (`bool`): Whether to play synchronously.

    The method does not validate `sample` or `bits`. A sample rate outside
    8000-96000 is rejected by the resampler and playback usually ends up
    silent, so convert the data to a supported rate first.

    With `sync=False` the player keeps a pointer to `data` and returns
    immediately. Keep the buffer unchanged and alive until playback finishes.

### `Player.play_tone(freq, time, volume=-1, sync=False)`

    Play a tone. By default, the tone plays asynchronously (`sync=False`).

    - Parameter `freq` (`int`): Tone frequency in Hz.
    - Parameter `time` (`float`): Tone duration in seconds.
    - Parameter `volume` (`int`): The volume of the player, 0-100. -1 means the default volume.
    - Parameter `sync` (`bool`): Whether to play synchronously.

### `Player.get_state()`

    Get the current playback state.

    Each `Player` instance reuses the same dictionary for its callback
    and `get_state()`. To keep a snapshot, copy the fields you need
    before the next update.

    - Returns: A `dict` with the keys `status`, `err_msg` and
        `media_src`. `status` is one of the `STATUS_*` constants.
    - Return type: dict

### `Player.is_playing() -> bool`

    Check whether playback is currently running.

    - Returns: `True` only when the status is `STATUS_RUNNING`. A paused,
        stopped, finished, failed or unknown state returns `False`.
        A failed state query also returns `False`.
    - Return type: bool

### `Player.pause()`

    Pause the player.

### `Player.resume()`

    Resume the player.

### `Player.stop()`

    Stop the player.

### `Player.pos()`

    Get the current decoding position.

    - Returns: The byte offset in the audio stream, or `None` if the
        position is unavailable.

### `Player.set_vol(volume)`

    Set the volume of the player.

    - Parameter `volume` (`int`): The volume of the player, 0-100.

### `Player.get_vol()`

    Get the volume of the player.

    - Returns: The volume of the player.

## Status constants

These constants are attributes of `Player`, for example
`Player.STATUS_FINISHED`. The same values are used for the `status` key of
the callback dictionary and of `Player.get_state`.

### `Player.STATUS_UNKNOWN`

    No playback has started yet (value `0`).

### `Player.STATUS_RUNNING`

    Audio is playing (value `1`).

### `Player.STATUS_PAUSED`

    Playback is paused (value `2`).

### `Player.STATUS_STOPPED`

    Playback was stopped explicitly with `Player.stop` (value `3`).

### `Player.STATUS_FINISHED`

    Playback reached the end of the stream (value `4`).

### `Player.STATUS_ERROR`

    Playback failed (`status` is `5`). The `err_msg` field contains
    the error code for this failure.
