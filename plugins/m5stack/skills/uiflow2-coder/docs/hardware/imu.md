# IMU

IMU is used to control the built-in accelerometer and gyroscope inside the host
device. M5Unified detects the built-in IMU automatically during `M5.begin()`.
Use `M5.Imu.isEnabled()` to check whether an IMU is present.

     Controller       Accelerometer + Gyro  Magnetometer
     Atom Matrix      MPU6886 or BMI270     None
     AtomS3           MPU6886               None
     AtomS3R          BMI270                BMM150
     AtomS3R CAM      BMI270                BMM150
     Capsule          BMI270                None
     Cardputer Adv    BMI270                None
     Chain Captain    BMI270                None
     Core2            MPU6886               None
     CoreMatrix       BMI270                None
     CoreP4X          LSM6DS3TR-C           None
     CoreS3           BMI270                BMM150
     StackChan        BMI270                BMM150
     StickC Plus      MPU6886               None
     StickC Plus2     MPU6886               None
     StickS3          BMI270                None
     StopWatch        BMI270                None
     Tab5             BMI270                None
     Tab5X            BMI270                None

The driver probes these I2C addresses automatically: MPU6886/MPU6050/MPU9250 at
0x68, BMI270 at 0x69 with 0x68 as fallback, LSM6DS3TR-C at 0x6A with 0x6B as
fallback, and SH200Q at 0x6C. Magnetometers are BMM150 at 0x10 and AK8963 at
0x0C. On the AtomS3R series, BMM150 is connected through the BMI270 auxiliary
bus.

## Coordinate Axes

M5Unified aligns the sensor axes so that `getAccel()`, `getGyro()`, and
`getMag()` use the same right-handed coordinate system. Positive angular
velocity follows the right-hand rule around each axis.

On controllers with a built-in display, use the display in its default
orientation as a reference. Changing the display rotation in software leaves
the IMU axes fixed relative to the hardware.

- **+X** points toward the right edge of the display.
- **+Y** points toward the top edge of the display.
- **+Z** points out of the display toward the user.

Accelerometer readings include gravity. The following examples show
`M5.Imu.getAccel()` readings for a stationary controller with a built-in
display.

- Display facing up and flat: approximately `(0, 0, 1)` g.
- Display facing down and flat: approximately `(0, 0, -1)` g.
- Display vertical with the top edge up: approximately `(0, 1, 0)` g.

On controllers without a display, point each face upward in turn. Hold the
controller still and read `M5.Imu.getAccel()` in each position. A component
close to `+1 g` means the positive direction of that axis points up.

Micropython Example:

```python
import os, sys, io
import M5
from M5 import *

title0 = None
label2 = None
label0 = None
label3 = None
label1 = None
label4 = None
label5 = None

def setup():
    global title0, label2, label0, label3, label1, label4, label5

    M5.begin()
    Widgets.fillScreen(0x222222)
    title0 = Widgets.Title("IMU CoreS3 example", 3, 0xFFFFFF, 0x0000FF, Widgets.FONTS.DejaVu18)
    label2 = Widgets.Label("Acc_z:", 1, 98, 1.0, 0xFFFFFF, 0x222222, Widgets.FONTS.DejaVu18)
    label0 = Widgets.Label("Acc_x:", 1, 32, 1.0, 0xFFFFFF, 0x222222, Widgets.FONTS.DejaVu18)
    label3 = Widgets.Label("Gyro_x:", 1, 135, 1.0, 0xFFFFFF, 0x222222, Widgets.FONTS.DejaVu18)
    label1 = Widgets.Label("Acc_y:", 1, 66, 1.0, 0xFFFFFF, 0x222222, Widgets.FONTS.DejaVu18)
    label4 = Widgets.Label("Gyro_y:", 1, 168, 1.0, 0xFFFFFF, 0x222222, Widgets.FONTS.DejaVu18)
    label5 = Widgets.Label("Gyro_z:", 1, 198, 1.0, 0xFFFFFF, 0x222222, Widgets.FONTS.DejaVu18)

def loop():
    global title0, label2, label0, label3, label1, label4, label5
    M5.update()
    label0.setText(str((str("Acc_x:") + str(((Imu.getAccel())[0])))))
    label1.setText(str((str("Acc_y:") + str(((Imu.getAccel())[1])))))
    label2.setText(str((str("Acc_z:") + str(((Imu.getAccel())[2])))))
    label3.setText(str((str("Gyro_x:") + str(((Imu.getGyro())[0])))))
    label4.setText(str((str("Gyro_y:") + str(((Imu.getGyro())[1])))))
    label5.setText(str((str("Gyro_z:") + str(((Imu.getGyro())[2])))))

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

## class IMU

> Important: Methods of the IMU Class heavily rely on `M5.begin()`  and `M5.update()` .
>
> All calls to methods of IMU objects should be placed after `M5.begin()` , and `M5.update()`  should be called in the main loop.
## Methods

### `IMU.isEnabled() -> bool`

    Return `True` if an IMU was detected during `M5.begin()`.

### `IMU.getType() -> int`

    After `M5.begin()`, call `M5.Imu.getType()` to get the integer code
    for the detected IMU. Compare the result with the :ref:`type constants
    <imu-type-codes>` under `M5.Imu.IMU_TYPE`.

    For the LSM6DS3TR-C, `getType()` returns `7`. This firmware has no
    named constant for that value.

```python
import M5

M5.begin()
imu_type = M5.Imu.getType()
if imu_type == M5.Imu.IMU_TYPE.NULL:
    print("No IMU detected")
elif imu_type == M5.Imu.IMU_TYPE.BMI270:
    print("BMI270")
elif imu_type == 7:
    print("LSM6DS3TR-C")
else:
    print("IMU type code", imu_type)
```
### `IMU.getAccel() -> tuple[float, float, float]`

    Get the tuple of x, y, and z acceleration values in g (standard gravity),
    not m/s². Multiply each value by 9.80665 for m/s².

### `IMU.getGyro() -> tuple[float, float, float]`

    Get the tuple of x, y, and z angular velocity values in degrees per second
    (dps).

### `IMU.getMag() -> tuple[float, float, float]`

    Get the tuple of x, y, and z values of the magnetometer.

    Check the Magnetometer column in the support table above. On controllers
    without a magnetometer, the returned values do not represent a magnetic
    field. An all-zero reading cannot tell you whether a magnetometer is
    present. `M5.Imu.isEnabled()` only checks for an IMU.

## class IMU_TYPE

## Constants

### `IMU_TYPE.NULL`

    No IMU was detected.

### `IMU_TYPE.UNKNOWN`

    The IMU model is unknown.
