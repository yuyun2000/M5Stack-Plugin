# Chain Captain

Support the following products:

    Chain Captain

> Note: Chain Captain has a 240 x 240 display and three physical buttons. Its UI
> supports **M5.Lcd** and **M5.Widgets**. **M5UI** is not supported.
## MicroPython Example

#### Button Counter

This example registers click callbacks for BtnA, BtnB, and BtnC and maintains
an independent display counter for each button.

```python
import os, sys, io
import M5
from M5 import *

label_title = None
label_btna_cnt = None
label_btnb_cnt = None
label_btnc_cnt = None
label_tip = None
btna_cnt = None
btnb_cnt = None
btnc_cnt = None

def btna_click_event_cb(state):
    global label_title, label_btna_cnt, label_btnb_cnt, label_btnc_cnt, label_tip
    global btna_cnt, btnb_cnt, btnc_cnt
    btna_cnt = (btna_cnt if isinstance(btna_cnt, (int, float)) else 0) + 1
    label_btna_cnt.setText(str((str("BtnA: ") + str(btna_cnt))))
    print("button a press")

def btnb_click_event_cb(state):
    global label_title, label_btna_cnt, label_btnb_cnt, label_btnc_cnt, label_tip
    global btna_cnt, btnb_cnt, btnc_cnt
    btnb_cnt = (btnb_cnt if isinstance(btnb_cnt, (int, float)) else 0) + 1
    label_btnb_cnt.setText(str((str("BtnB: ") + str(btnb_cnt))))
    print("button b press")

def btnc_click_event_cb(state):
    global label_title, label_btna_cnt, label_btnb_cnt, label_btnc_cnt, label_tip
    global btna_cnt, btnb_cnt, btnc_cnt
    btnc_cnt = (btnc_cnt if isinstance(btnc_cnt, (int, float)) else 0) + 1
    label_btnc_cnt.setText(str((str("BtnC: ") + str(btnc_cnt))))
    print("button c press")

def setup():
    global label_title, label_btna_cnt, label_btnb_cnt, label_btnc_cnt, label_tip
    global btna_cnt, btnb_cnt, btnc_cnt
    M5.begin()
    Widgets.setRotation(0)
    Widgets.fillScreen(0x000000)
    label_title = Widgets.Label("Button", 87, 5, 1.0, 0x1A94DD, 0x000000, Widgets.FONTS.DejaVu18)
    label_btna_cnt = Widgets.Label(
        "BtnA: ", 57, 50, 1.0, 0xFFFFFF, 0x000000, Widgets.FONTS.DejaVu18
    )
    label_btnb_cnt = Widgets.Label(
        "BtnB: ", 57, 80, 1.0, 0xFFFFFF, 0x000000, Widgets.FONTS.DejaVu18
    )
    label_btnc_cnt = Widgets.Label(
        "BtnC: ", 57, 110, 1.0, 0xFFFFFF, 0x000000, Widgets.FONTS.DejaVu18
    )
    label_tip = Widgets.Label(
        "Press button", 59, 200, 1.0, 0xFFFFFF, 0x000000, Widgets.FONTS.DejaVu18
    )
    BtnA.setCallback(type=BtnA.CB_TYPE.WAS_CLICKED, cb=btna_click_event_cb)
    BtnB.setCallback(type=BtnB.CB_TYPE.WAS_CLICKED, cb=btnb_click_event_cb)
    BtnC.setCallback(type=BtnC.CB_TYPE.WAS_CLICKED, cb=btnc_click_event_cb)
    btna_cnt = 0
    btnb_cnt = 0
    btnc_cnt = 0

def loop():
    global label_title, label_btna_cnt, label_btnb_cnt, label_btnc_cnt, label_tip
    global btna_cnt, btnb_cnt, btnc_cnt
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

    The display shows independent counters for all three buttons.

#### Audio Recording and Playback

This example records five seconds of 8 kHz, 16-bit audio to
`/flash/res/audio/test.amr` and automatically plays the file when recording
finishes. Press BtnA to start recording.

```python
import os, sys, io
import M5
from M5 import *
from audio import Recorder
import time
from audio import Player

label_title = None
label_tip = None
label_cnt = None
label_conut = None
label_status = None
recorder = None
player = None

flag_record = None
record_start_time = None
remaining = None
RECORD_DURATION = None
record_file_path = None

def btnA_wasClicked_event(state):  # noqa: N802
    global \
        label_title, \
        label_tip, \
        label_cnt, \
        label_conut, \
        label_status, \
        recorder, \
        player, \
        flag_record, \
        record_start_time, \
        remaining, \
        RECORD_DURATION, \
        record_file_path
    if not flag_record and not (recorder.is_recording()):
        print("start record")
        flag_record = True
        record_start_time = time.ticks_ms()
        label_status.setCursor(x=61, y=50)
        label_status.setText(str("Recording..."))
        label_status.setColor(0xFF0000, 0x000000)
        recorder.record("file://flash/res/audio/" + str(record_file_path), RECORD_DURATION, False)

def setup():
    global \
        label_title, \
        label_tip, \
        label_cnt, \
        label_conut, \
        label_status, \
        recorder, \
        player, \
        flag_record, \
        record_start_time, \
        remaining, \
        RECORD_DURATION, \
        record_file_path

    M5.begin()
    Widgets.setRotation(0)
    Widgets.fillScreen(0x000000)
    label_title = Widgets.Label(
        "Audio", 91, 5, 1.0, 0x19B1D7, 0x000000, Widgets.FONTS.Montserrat18
    )
    label_tip = Widgets.Label(
        "BtnA Record", 60, 210, 1.0, 0xFFFFFF, 0x000000, Widgets.FONTS.Montserrat18
    )
    label_cnt = Widgets.Label(
        "count down", 63, 88, 1.0, 0xFFFFFF, 0x000000, Widgets.FONTS.Montserrat18
    )
    label_conut = Widgets.Label("5", 100, 118, 1.0, 0xFFFFFF, 0x000000, Widgets.FONTS.Montserrat44)
    label_status = Widgets.Label(
        "Stop", 97, 50, 1.0, 0xFFFFFF, 0x000000, Widgets.FONTS.Montserrat18
    )

    BtnA.setCallback(type=BtnA.CB_TYPE.WAS_CLICKED, cb=btnA_wasClicked_event)

    Mic.end()
    Speaker.end()
    Speaker.setPA(True)
    recorder = Recorder(8000, 16, True)
    player = Player(None)
    flag_record = False
    record_start_time = 0
    remaining = 0
    RECORD_DURATION = 5
    record_file_path = "test.amr"
    player.set_vol(90)

def loop():
    global \
        label_title, \
        label_tip, \
        label_cnt, \
        label_conut, \
        label_status, \
        recorder, \
        player, \
        flag_record, \
        record_start_time, \
        remaining, \
        RECORD_DURATION, \
        record_file_path
    M5.update()
    if flag_record:
        if recorder.is_recording():
            remaining = (
                RECORD_DURATION - (time.ticks_diff((time.ticks_ms()), record_start_time)) / 1000
            )
            if remaining > 0:
                label_conut.setText(str(int(remaining)))
            else:
                label_conut.setText(str(0))
        else:
            flag_record = False
            label_conut.setText(str(""))
            label_cnt.setText(str(""))
            label_status.setColor(0x33CC00, 0x000000)
            label_status.setCursor(x=74, y=50)
            label_status.setText(str("Playing..."))
            player.play(
                "file://flash/res/audio/" + str(record_file_path), pos=0, volume=-1, sync=True
            )
            label_status.setColor(0xFFFFFF, 0x000000)
            label_status.setCursor(x=97, y=50)
            label_status.setText(str("Stop"))
            label_cnt.setText(str("count down"))
            label_conut.setText(str(5))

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

    The display shows the recording countdown and playback state.

#### IMU and Magnetometer

This example reads accelerometer, gyroscope, and magnetometer data every
100 ms and updates the nine displayed axis values in place.

```python
import os, sys, io
import M5
from M5 import *
import time

label_imu = None
label_mag_x = None
label_mag_y = None
label_acc_x = None
label_acc_y = None
label_acc_z = None
label_gyro_y = None
label_gyro_z = None
label_gyro_x = None
label_mag_z = None

last_time = None
accel = None
gyro = None
mag = None

def setup():
    global \
        label_imu, \
        label_mag_x, \
        label_mag_y, \
        label_acc_x, \
        label_acc_y, \
        label_acc_z, \
        label_gyro_y, \
        label_gyro_z, \
        label_gyro_x, \
        label_mag_z, \
        last_time, \
        accel, \
        gyro, \
        mag

    M5.begin()
    Widgets.setRotation(0)
    Widgets.fillScreen(0x000000)
    label_imu = Widgets.Label("IMU", 98, 4, 1.0, 0x1BCDCD, 0x000000, Widgets.FONTS.Montserrat18)
    label_mag_x = Widgets.Label(
        "Mag X:", 10, 168, 1.0, 0xFFFFFF, 0x000000, Widgets.FONTS.Montserrat18
    )
    label_mag_y = Widgets.Label(
        "Mag Y:", 11, 190, 1.0, 0xFFFFFF, 0x000000, Widgets.FONTS.Montserrat18
    )
    label_acc_x = Widgets.Label(
        "Acc X:", 17, 27, 1.0, 0xFFFFFF, 0x000000, Widgets.FONTS.Montserrat18
    )
    label_acc_y = Widgets.Label(
        "Acc Y:", 18, 50, 1.0, 0xFFFFFF, 0x000000, Widgets.FONTS.Montserrat18
    )
    label_acc_z = Widgets.Label(
        "Acc Z:", 17, 74, 1.0, 0xFFFFFF, 0x000000, Widgets.FONTS.Montserrat18
    )
    label_gyro_y = Widgets.Label(
        "Gyro Y:", 10, 120, 1.0, 0xFFFFFF, 0x000000, Widgets.FONTS.Montserrat18
    )
    label_gyro_z = Widgets.Label(
        "Gyro Z:", 8, 142, 1.0, 0xFFFFFF, 0x000000, Widgets.FONTS.Montserrat18
    )
    label_gyro_x = Widgets.Label(
        "Gyro X:", 8, 97, 1.0, 0xFFFFFF, 0x000000, Widgets.FONTS.Montserrat18
    )
    label_mag_z = Widgets.Label(
        "Mag Z:", 10, 212, 1.0, 0xFFFFFF, 0x000000, Widgets.FONTS.Montserrat18
    )
    last_time = 0

def loop():
    global \
        label_imu, \
        label_mag_x, \
        label_mag_y, \
        label_acc_x, \
        label_acc_y, \
        label_acc_z, \
        label_gyro_y, \
        label_gyro_z, \
        label_gyro_x, \
        label_mag_z, \
        last_time, \
        accel, \
        gyro, \
        mag
    M5.update()
    if (time.ticks_diff((time.ticks_ms()), last_time)) >= 100:
        last_time = time.ticks_ms()
        accel = Imu.getAccel()
        gyro = Imu.getGyro()
        mag = Imu.getMag()
        label_acc_x.setText(str((str("Acc X: ") + str((accel[0] * 9.8)))))
        label_acc_y.setText(str((str("Acc Y: ") + str((accel[1] * 9.8)))))
        label_acc_z.setText(str((str("Acc Z: ") + str((accel[2] * 9.8)))))
        label_gyro_x.setText(str((str("Gyro X: ") + str((gyro[0])))))
        label_gyro_y.setText(str((str("Gyro Y: ") + str((gyro[1])))))
        label_gyro_z.setText(str((str("Gyro Z: ") + str((gyro[2])))))
        label_mag_x.setText(str((str("Mag X: ") + str((mag[0])))))
        label_mag_y.setText(str((str("Mag Y: ") + str((mag[1])))))
        label_mag_z.setText(str((str("Mag Z: ") + str((mag[2])))))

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

    The display shows live acceleration, angular velocity, and magnetic field
    values for the X, Y, and Z axes.

#### Infrared Transmission and Reception

This example registers an infrared receive callback and tracks received
address, data, and frame count. Press BtnA to increment and send the transmit
data value using address `8`.

```python
import os, sys, io
import M5
from M5 import *
from hardware import IR

label_title = None
label_tx_addr = None
label_rx_addr = None
label_tx_data = None
label_rx_data = None
label_rx_cnt = None
label_tip = None
ir = None

rx_data = None
rx_addr = None
rx_cnt = None
tx_data = None
tx_addr = None

def ir_rx_event(_data, _addr, _ctrl):
    global \
        label_title, \
        label_tx_addr, \
        label_rx_addr, \
        label_tx_data, \
        label_rx_data, \
        label_rx_cnt, \
        label_tip, \
        ir, \
        rx_data, \
        rx_addr, \
        rx_cnt, \
        tx_data, \
        tx_addr
    rx_data = _data
    rx_addr = _addr
    rx_cnt = (rx_cnt if isinstance(rx_cnt, (int, float)) else 0) + 1
    label_rx_cnt.setText(str((str("rx count: ") + str(rx_cnt))))
    label_rx_addr.setText(str((str("rx addr: ") + str(rx_addr))))
    label_rx_data.setText(str((str("rx data: ") + str(rx_data))))
    Speaker.tone(1000, 100)

def btnA_wasClicked_event(state):  # noqa: N802
    global \
        label_title, \
        label_tx_addr, \
        label_rx_addr, \
        label_tx_data, \
        label_rx_data, \
        label_rx_cnt, \
        label_tip, \
        ir, \
        rx_data, \
        rx_addr, \
        rx_cnt, \
        tx_data, \
        tx_addr
    tx_data = (tx_data if isinstance(tx_data, (int, float)) else 0) + 1
    ir.tx(tx_addr, tx_data)
    print((str("IR: Send addr: ") + str((str(tx_addr) + str((str("data: ") + str(tx_data)))))))
    label_tx_data.setText(str((str("tx data: ") + str(tx_data))))

def setup():
    global \
        label_title, \
        label_tx_addr, \
        label_rx_addr, \
        label_tx_data, \
        label_rx_data, \
        label_rx_cnt, \
        label_tip, \
        ir, \
        rx_data, \
        rx_addr, \
        rx_cnt, \
        tx_data, \
        tx_addr

    M5.begin()
    Widgets.setRotation(0)
    Widgets.fillScreen(0x000000)
    label_title = Widgets.Label(
        "IR TX & RX", 67, 5, 1.0, 0x1AEAEB, 0x000000, Widgets.FONTS.Montserrat18
    )
    label_tx_addr = Widgets.Label(
        "tx addr:", 57, 135, 1.0, 0xFFFFFF, 0x000000, Widgets.FONTS.Montserrat18
    )
    label_rx_addr = Widgets.Label(
        "rx addr:", 57, 70, 1.0, 0xFFFFFF, 0x000000, Widgets.FONTS.Montserrat18
    )
    label_tx_data = Widgets.Label(
        "tx data:", 57, 160, 1.0, 0xFFFFFF, 0x000000, Widgets.FONTS.Montserrat18
    )
    label_rx_data = Widgets.Label(
        "rx data:", 57, 95, 1.0, 0xFFFFFF, 0x000000, Widgets.FONTS.Montserrat18
    )
    label_rx_cnt = Widgets.Label(
        "rx count:", 57, 45, 1.0, 0xFFFFFF, 0x000000, Widgets.FONTS.Montserrat18
    )
    label_tip = Widgets.Label(
        "BtnA Send", 70, 200, 1.0, 0xFFFFFF, 0x000000, Widgets.FONTS.Montserrat18
    )

    BtnA.setCallback(type=BtnA.CB_TYPE.WAS_CLICKED, cb=btnA_wasClicked_event)

    ir = IR()
    ir.rx_cb(ir_rx_event)
    rx_addr = 0
    rx_data = 0
    tx_addr = 8
    tx_data = 0
    rx_cnt = 0
    Speaker.begin()
    Speaker.setVolumePercentage(0.6)
    Speaker.tone(1000, 100)
    label_tx_addr.setText(str((str("tx addr: ") + str(tx_addr))))

def loop():
    global \
        label_title, \
        label_tx_addr, \
        label_rx_addr, \
        label_tx_data, \
        label_rx_data, \
        label_rx_cnt, \
        label_tip, \
        ir, \
        rx_data, \
        rx_addr, \
        rx_cnt, \
        tx_data, \
        tx_addr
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

    The display shows live TX and RX values, and the speaker confirms received
    frames with a short tone.

#### Power Management

This example monitors USB, battery, and external-output voltage. BtnA toggles
the external 5 V output, while BtnB toggles battery charging.

```python
import os, sys, io
import M5
from M5 import *
import time

label_title = None
label_5vout = None
label_usb = None
label_bat = None
label_tip = None
label_state = None
label_vout = None
vout_flag = None
charge = None
last_time = None
usb_vol = None
bat_vol = None
vout_vol = None
vout_state = None

def btna_click_event_cb(state):
    global \
        label_title, \
        label_5vout, \
        label_usb, \
        label_bat, \
        label_tip, \
        label_state, \
        label_vout, \
        vout_flag, \
        charge, \
        last_time, \
        usb_vol, \
        bat_vol, \
        vout_vol, \
        vout_state
    vout_flag = not vout_flag
    if vout_flag:
        Power.setExtOutput(True)
        print("turn on the output")
    else:
        Power.setExtOutput(False)
        print("turn off the output")

def btnb_click_event_cb(state):
    global \
        label_title, \
        label_5vout, \
        label_usb, \
        label_bat, \
        label_tip, \
        label_state, \
        label_vout, \
        vout_flag, \
        charge, \
        last_time, \
        usb_vol, \
        bat_vol, \
        vout_vol, \
        vout_state
    charge = not charge
    if charge:
        print("set charge")
        Power.setBatteryCharge(True)
    else:
        print("no charge")
        Power.setBatteryCharge(False)

def setup():
    global \
        label_title, \
        label_5vout, \
        label_usb, \
        label_bat, \
        label_tip, \
        label_state, \
        label_vout, \
        vout_flag, \
        charge, \
        last_time, \
        usb_vol, \
        bat_vol, \
        vout_vol, \
        vout_state

    M5.begin()
    Widgets.setRotation(0)
    Widgets.fillScreen(0x000000)
    label_title = Widgets.Label("Power", 36, 5, 1.0, 0x13BDDE, 0x000000, Widgets.FONTS.DejaVu18)
    label_5vout = Widgets.Label(
        "OUT:----mV", 5, 85, 1.0, 0xFFFFFF, 0x000000, Widgets.FONTS.DejaVu18
    )
    label_usb = Widgets.Label("USB:----mV", 5, 35, 1.0, 0xFFFFFF, 0x000000, Widgets.FONTS.DejaVu18)
    label_bat = Widgets.Label("Bat:----mV", 5, 60, 1.0, 0xFFFFFF, 0x000000, Widgets.FONTS.DejaVu18)
    label_tip = Widgets.Label(
        "BtnA Control", 5, 210, 1.0, 0xFFFFFF, 0x000000, Widgets.FONTS.DejaVu18
    )
    label_state = Widgets.Label("ON", 31, 152, 1.0, 0x00FF00, 0x000000, Widgets.FONTS.DejaVu40)
    label_vout = Widgets.Label("5V OUT", 28, 125, 1.0, 0xFFFFFF, 0x000000, Widgets.FONTS.DejaVu18)

    BtnA.setCallback(type=BtnA.CB_TYPE.WAS_CLICKED, cb=btna_click_event_cb)
    BtnB.setCallback(type=BtnB.CB_TYPE.WAS_CLICKED, cb=btnb_click_event_cb)

    Power.setBatteryCharge(True)
    Power.setExtOutput(False)
    vout_flag = False
    charge = True
    last_time = 0
    label_bat.setColor(0x33CC00, 0x000000)

def loop():
    global \
        label_title, \
        label_5vout, \
        label_usb, \
        label_bat, \
        label_tip, \
        label_state, \
        label_vout, \
        vout_flag, \
        charge, \
        last_time, \
        usb_vol, \
        bat_vol, \
        vout_vol, \
        vout_state
    M5.update()
    if (time.ticks_diff((time.ticks_ms()), last_time)) >= 1000:
        last_time = time.ticks_ms()
        usb_vol = Power.getVBUSVoltage()
        bat_vol = Power.getBatteryVoltage()
        vout_vol = Power.getExtVoltage(M5.Power.PORT.A)
        vout_state = Power.getExtOutput()
        if Power.isCharging():
            label_bat.setColor(0x33CC00, 0x000000)
        else:
            label_bat.setColor(0xFFFFFF, 0x000000)
        if vout_state:
            label_state.setCursor(x=32, y=152)
            label_state.setText(str("ON"))
            label_state.setColor(0x33CC00, 0x000000)
        else:
            label_state.setCursor(x=24, y=152)
            label_state.setText(str("OFF"))
            label_state.setColor(0x666666, 0x000000)
        label_usb.setText(str((str("USB:") + str((str(usb_vol) + str("mV"))))))
        label_bat.setText(str((str("Bat:") + str((str(bat_vol) + str("mV"))))))
        label_5vout.setText(str((str("Out:") + str((str((int(vout_vol))) + str("mV"))))))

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

    The display shows voltage, charging state, and external-output state.

#### Speaker Tone

This example plays a 200 ms speaker tone when BtnA is clicked, then selects and
displays a new random frequency between 600 Hz and 1600 Hz.

```python
import os, sys, io
import M5
from M5 import *
import random

label_title = None
label_freq = None
label_tip = None
freq_hz = None

def btna_click_event_cb(state):
    global label_title, label_freq, label_tip, freq_hz
    print("tone")
    Speaker.tone(freq_hz, 200)
    freq_hz = random.randint(600, 1600)
    label_freq.setText(str((str("Freq: ") + str((str(freq_hz) + str("Hz"))))))

def setup():
    global label_title, label_freq, label_tip, freq_hz
    M5.begin()
    Widgets.setRotation(0)
    Widgets.fillScreen(0x000000)
    label_title = Widgets.Label("Speaker", 28, 5, 1.0, 0x1EC8E3, 0x000000, Widgets.FONTS.DejaVu18)
    label_freq = Widgets.Label(
        "Freq:600Hz", 5, 65, 1.0, 0xFFFFFF, 0x000000, Widgets.FONTS.DejaVu18
    )
    label_tip = Widgets.Label(
        "BtnA Tone", 19, 210, 1.0, 0xFFFFFF, 0x000000, Widgets.FONTS.DejaVu18
    )
    BtnA.setCallback(type=BtnA.CB_TYPE.WAS_CLICKED, cb=btna_click_event_cb)
    Speaker.begin()
    Speaker.setVolumePercentage(0.9)
    freq_hz = 600
    label_freq.setText(str((str("Freq: ") + str((str(freq_hz) + str("Hz"))))))

def loop():
    global label_title, label_freq, label_tip, freq_hz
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

    The display shows the next tone frequency.
