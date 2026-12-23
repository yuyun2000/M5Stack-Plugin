# Atomic TFCard Base

`AtomicTFCardBase` mounts a microSD card in the Atomic TFCard Base
at `/sd`.

Support the following products:

    Atom TFCard      Atomic TFCard Base

## MicroPython Example

#### TFCard mount

The example lists `/sd` and checks for an entry named `sdcard_test`.
If a file or directory with that name already exists, the example
prints a message and skips the test. Otherwise, it creates the
directory, checks its type and removes the new empty directory after
one second.

```python
import os, sys, io
import M5
from M5 import *
from base import AtomicTFCardBase
import time

title0 = None
base_tfcard = None

def setup():
    global title0, base_tfcard

    M5.begin()
    title0 = Widgets.Title("TFCard e.g.", 3, 0xFFFFFF, 0x0000FF, Widgets.FONTS.DejaVu18)

    base_tfcard = AtomicTFCardBase(slot=3, width=1, sck=7, miso=8, mosi=6, freq=1000000)
    os.chdir("/sd")
    print((str("Current dir:") + str((os.getcwd()))))
    print(str("Files in /sd/: ") + str(os.listdir("/sd/")))
    if "sdcard_test" not in os.listdir("/sd/"):
        print("Creating 'sdcard_test' in /sd/")
        os.mkdir("/sd/sdcard_test")
        print(str("'sdcard_test' is a directory: ") + str(os.stat("/sd/sdcard_test")[0] == 0x4000))
        print(str("'sdcard_test' is a file: ") + str(os.stat("/sd/sdcard_test")[0] == 0x8000))
        print("Removing the new directory in 1 second")
        time.sleep(1)
        os.rmdir("/sd/sdcard_test")
        if "sdcard_test" not in os.listdir("/sd/"):
            print("Directory 'sdcard_test' deleted successfully")
    else:
        print("Skipping /sd/sdcard_test: the name is already in use")

def loop():
    global title0, base_tfcard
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

Example output:

    The list of entries in `/sd`, followed by the test results or a
    message that the name is already in use.

## **API**

#### AtomicTFCardBase

### `AtomicTFCardBase(slot=1, width=1, cd=None, wp=None, sck=None, miso=None, mosi=None, cs=None, freq=20000000)`

    This function is an alias of `hardware.SDCard <SDCard>`.
    It mounts the card and returns `None`. Use `open()` to read and
    write files and `os` for directory operations. See

    - Parameter `slot` (`int`): Which of the available interfaces to use. The default value is 1.
    - Parameter `width` (`int`): The bus width for the SD/MMC interface. The default value is 1.
    - Parameter `cd` (`int`): The card-detect pin to use. The default value is None.
    - Parameter `wp` (`int`): The write-protect pin to use. The default value is None.
    - Parameter `sck` (`int`): The SPI clock pin to use. The default value is None.
    - Parameter `miso` (`int`): The SPI miso pin to use. The default value is None.
    - Parameter `mosi` (`int`): The SPI mosi pin to use. The default value is None.
    - Parameter `cs` (`int`): The SPI chip select pin to use. The default value is None.
    - Parameter `freq` (`int`): The SD/MMC interface frequency in Hz. The default value is 20000000.

    - Returns: None

    Mount a card on AtomS3R with the same SPI settings as the example
    above.

```python
from base import AtomicTFCardBase
import os

AtomicTFCardBase(slot=3, width=1, sck=7, miso=8, mosi=6, freq=1000000)
print(os.listdir("/sd"))
```
