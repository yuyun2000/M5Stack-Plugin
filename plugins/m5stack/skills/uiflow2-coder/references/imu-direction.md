# IMU 方向判定参考（手铃/前振类）

按需加载：只有实现"向前振才响、回摆不响"这类方向需求时读本文件。
轴方向、正负号、单位必须以 `docs/hardware/imu.md` 和目标板卡 `docs/controllers/<product>.md` 为准；文档没写清时，本示例用"基线校准 + 单向阈值 + arm/disarm"结构，不依赖实机手调符号。

## 文档没写清轴向时的安全默认

- **不要用"第一次摇动自动学习方向"**：它会让向前、向后第一下都响。
- 用重力做参考：静止时重力会落在某个轴上，先采样静止读数做基线；把"前向轴 + 符号"写成具名常量（`FORWARD_AXIS`、`FORWARD_SIGN`），并在交付说明里标注哪些假设需要真机确认，而不是让用户改代码才能工作。
- 单位不确定时优先用重力倍数 `g` 做阈值（`m/s²` 除以 `9.80665`），不要同时混用两套单位。
- 校准不要阻塞首帧：先画界面再校准；校准失败（样本不足或方差过大）进入 `CAL`/请静止状态并**禁用触发**，绝不回退成"任何方向都触发"（反例：`conv-sticks3-10531c9c45` 首启阻塞约 10 秒，`cal_axis<0` 时回退 `|g|` 全向触发）。

## 结构要点

1. 启动时采样一段时间做基线（每轴均值），后续读数减去基线。
2. 用前向轴的符号和阈值判定触发；反向轴值只用于复位/容错，不能触发。
3. `armed` 状态：触发后置 False，回落后再置 True；加冷却时间，避免连响。
4. 单位不确定时把阈值定义成"加速度绝对值"，必要时按文档把 `m/s²` 除以 `9.80665` 转成 `g`。

## 示例骨架

```python
import time
from hardware import Imu  # 以 docs 的 import 为准

AXIS = 1            # 0=x,1=y,2=z；以对应控制器文档为准
FORWARD_SIGN = 1    # 前向为正还是负；以文档/基线方向为准
TRIGGER_G = 0.60    # 明显前振阈值（单位按 docs 换算）
RELEASE_G = 0.18    # 回摆/回位释放阈值
COOLDOWN_MS = 350

base = [0.0, 0.0, 0.0]
armed = True
last_hit_ms = 0


def accel_g():
    ax, ay, az = Imu.getAccel()
    # 若 docs 单位是 m/s²，改为 / 9.80665；不要同时混用两种单位
    return ax, ay, az


def calibrate(samples=30):
    global base
    sx = sy = sz = 0.0
    for _ in range(samples):
        ax, ay, az = accel_g()
        sx += ax
        sy += ay
        sz += az
        time.sleep_ms(20)
    base = [sx / samples, sy / samples, sz / samples]


def swing_detected():
    global armed, last_hit_ms
    ax, ay, az = accel_g()
    values = [ax - base[0], ay - base[1], az - base[2]]
    forward = values[AXIS] * FORWARD_SIGN
    now = time.ticks_ms()

    if armed and forward >= TRIGGER_G:
        if time.ticks_diff(now, last_hit_ms) >= COOLDOWN_MS:
            last_hit_ms = now
            armed = False
            return True
    if not armed and forward <= RELEASE_G:
        armed = True
    return False
```

## 交付前自检

- 向前快速振：触发一次；
- 回摆/复位：不触发；
- 轻摇：不触发；
- 连续两次前振：遵守冷却时间；
- 把 `AXIS`/`FORWARD_SIGN`/单位假设写进说明，明确哪些需要真机确认。
