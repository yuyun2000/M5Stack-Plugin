
# class Recorder

The recorder can record audio from the microphone and encode the audio into wav or amr format.

## class audio.Recorder

## Constructors

### `class audio.Recorder(sample=8000, bits=16, stereo=False)`

    Create a Recorder object.

    - Parameter `sample` (`int`): The sample rate of the audio data. The range is 8000-96000.
    - Parameter `bits` (`int`): The bits of the audio data. Only `16` is supported.
    - Parameter `stereo` (`bool`): Whether to record stereo.

## Methods

### `Recorder.record(uri: str, time: int, sync=True)`

    Record audio from the microphone to a file.

    - Parameter `uri` (`str`): The uri of the audio file. e.g. "file://flash/test.amr", "file://sd/test.wav".
        The suffix selects the format; `.wav` and `.amr` are supported.
    - Parameter `time` (`int`): The duration of the recording, The unit is seconds.
    - Parameter `sync` (`bool`): Whether to record synchronously.

    With `sync=True` the call blocks for `time` seconds. With
    `sync=False` the call returns immediately: if `time` is greater than
    `0`, recording stops after `time` seconds; if `time` is `0`,
    recording continues until `Recorder.stop` is called. There is no
    completion callback, so poll `Recorder.is_recording` to detect that
    recording has stopped.

    - Returns: `True` if the recording pipeline started, `False` otherwise.
    - Return type: bool

### `Recorder.create_pcm_buf(time) -> bytearray`

    Create a buffer to store the audio data. The audio data is in PCM format.

    The length of the data buffer is :math:`sample * bits / 8 * channels * time`,
    where `channels` is 1 for mono and 2 for stereo.

    - Parameter `time` (`int`): The duration of the recording, The unit is seconds.

    - Returns: The buffer to store the audio data.
    - Return type: bytearray

### `Recorder.record_into(buf, sync=True)`

    Record raw audio from the microphone into a buffer.

    The sample rate, bit depth and channel count come from the constructor or
    `Recorder.config`, and recording continues until `buf` is full.

    - Parameter `buf` (`bytearray`): A writable buffer for PCM data. Use
        `Recorder.create_pcm_buf` to allocate a suitable buffer.
    - Parameter `sync` (`bool`): Whether to record synchronously. With `False`,
        the call returns immediately. Keep a reference to `buf` and do
        not overwrite or resize it until `Recorder.is_recording`
        returns `False`.

    - Returns: `True` if the recording pipeline started, `False` otherwise.
    - Return type: bool

### `Recorder.pause()`

    Pause the Recorder.

### `Recorder.resume()`

    Resume the Recorder.

### `Recorder.stop()`

    Stop the Recorder.

### `Recorder.rms() -> float`

    Get the root mean square of the audio data.

    This method first stops any recording in progress, then captures a short
    sample to measure.

    - Returns: The root mean square of the audio data. The unit is dB.
    - Return type: float

### `Recorder.volume() -> int`

    Get the volume of the audio data.

    This method first stops any recording in progress, then captures a short
    sample to measure.

    - Returns: The volume of the audio data. The range is 0-100.
    - Return type: int

### `Recorder.is_recording() -> bool`

    Check whether the recording pipeline exists.

    `is_running()` is an alias for this method. Pausing a recording
    keeps the pipeline in place, so the result can still be `True`
    while recording is paused.

    - Returns: `True` if the recording pipeline exists, `False` otherwise.
    - Return type: bool

### `Recorder.config(sample=8000, bits=16, stereo=False)`

    Configure the Recorder for the following recordings.

    - Parameter `sample` (`int`): The sample rate of the audio data. The range is 8000-96000.
    - Parameter `bits` (`int`): The bits of the audio data. Only `16` is supported.
    - Parameter `stereo` (`bool`): Whether to record stereo.

    The new settings apply to later `Recorder.record` and
    `Recorder.record_into` calls. A recording that is already running
    keeps its current settings.

    - Returns: `None`
