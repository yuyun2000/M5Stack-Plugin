# Atomic Speaker Base

The following products are supported:

    Atomic Speaker Base

Below is the detailed support for Speaker on the host:

    Controller        NS4168   SDCard
     Atom Echo        O      O
     Atom Lite        S      S
     Atom Matrix      O      S
     AtomS3           O      S
     AtomS3 Lite      S      S
     AtomS3R          S      S
     AtomS3R-CAM      S      S
     AtomS3R-Ext      S      S

S: Supported.

O: Optional, It conflicts with some internal resource of the host.

Before running either example, download
as `/flash/res/audio/66.wav` on the board and another as `/sd/66.wav`
in the root directory of the microSD card. Insert the card before
powering on the board.

Micropython Example:

```python
import os, sys, io
import M5
from M5 import *
from base import SpeakerBase
from hardware import sdcard

base_spk = None

def setup():
    global base_spk

    M5.begin()
    base_spk = SpeakerBase(1, 5, 39, 38)
    sdcard.SDCard(slot=3, width=1, sck=7, miso=8, mosi=6, cs=None, freq=20000000)
    base_spk.playWavFile("/flash/res/audio/66.wav")
    base_spk.playWavFile("/sd/66.wav")

def loop():
    global base_spk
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

## class SpeakerBase

## Constructors

### `class SpeakerBase(_id, sck, ws, sd)`

    Create an SpeakerBase object.

    - Parameter `_id` (`int`): The I2S port number.
    - Parameter `sck` (`int`): The I2S SCK pin.
    - Parameter `ws` (`int`): The I2S WS pin.
    - Parameter `sd` (`int`): The I2S DI pin.

```python
from base import SpeakerBase

# atoms3 lite / atoms3 / atoms3r / atoms3r-cam / atoms3-ext
spk = SpeakerBase(1, 5, 39, 38)

# atom lite / atom matrix / atom echo
spk = SpeakerBase(1, 22, 21, 25)
```
    SpeakerBase class inherits M5.Speaker class, See `hardware.Speaker.Methods <hardware.Speaker.Methods>` for more details.

## SDCard

The examples mount the card using `hardware.SDCard`, then play the
WAV file from flash first and the copy on the card second. See
and built-in microSD pin assignments.
