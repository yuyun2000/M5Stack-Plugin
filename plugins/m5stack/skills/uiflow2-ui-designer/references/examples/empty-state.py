# 空态 / 失效态 / 资源缺失：无效读数不当真值，资源缺失不留黑屏；屏上写明原因和下一步
import time
import M5
from M5 import *

M5.begin()
W, H = M5.Lcd.width(), M5.Lcd.height()      # 不调用 setRotation；布局只用读回值
MARGIN = 4 if min(W, H) <= 135 else 8
BG, FG, DIM, WARN, OK = 0x101820, 0xFFFFFF, 0x8FA3BF, 0xFFB74D, 0x38D179
F = M5.Lcd.FONTS
STALE_MS = 5000
last_ok_ms = None
last_value = None


def read_sensor():
    """返回数值或 None。读不到、全零、越界、未校准、超时都返回 None，不要当有效读数。
    例：x, y, z = Imu.getMag(); 三轴全 0 -> None；温度不在 -40..125 -> None。"""
    return None


def pick_font(s, max_w, fonts):
    """从大到小选第一个能完整放下的字号；都放不下用最小号（调用方应换更短的文案）。"""
    for f in fonts:
        M5.Lcd.setFont(f)
        if M5.Lcd.textWidth(s) <= max_w:
            return f
    return fonts[-1]


def draw_centered(s, y, fonts, color):
    f = pick_font(s, W - 2 * MARGIN, fonts)
    M5.Lcd.setFont(f)
    M5.Lcd.setTextColor(color, BG)
    M5.Lcd.drawString(s, (W - M5.Lcd.textWidth(s)) // 2, y)
    return y + M5.Lcd.fontHeight()


def draw_placeholder(top, size):
    """图片/图标缺失或加载失败：用形状占位，颜色与页面同色系，不留黑屏。"""
    x = (W - size) // 2
    M5.Lcd.drawRoundRect(x, top, size, size, 6, DIM)
    M5.Lcd.drawLine(x + 6, top + 6, x + size - 6, top + size - 6, DIM)
    M5.Lcd.drawLine(x + size - 6, top + 6, x + 6, top + size - 6, DIM)


# 静态部分只画一次
M5.Lcd.fillScreen(BG)
BODY_Y = draw_centered("Mag Field", MARGIN, (F.Montserrat18, F.Montserrat14), DIM) + MARGIN
ICON = max(20, min(W, H) // 4)


def draw_body(kind, value=None, secs=0):
    M5.Lcd.fillRect(0, BODY_Y, W, H - BODY_Y, BG)       # 只擦动态区域，不整屏清屏
    if kind == "ok":
        draw_centered("%.1f" % value, BODY_Y + ICON // 2, (F.Montserrat40, F.Montserrat24, F.Montserrat18), OK)
    elif kind == "stale":                               # 失效：保留旧值并标注多久没更新
        y = draw_centered("%.1f" % value, BODY_Y, (F.Montserrat24, F.Montserrat18), DIM)
        draw_centered("STALE %ds" % secs, y, (F.Montserrat14, F.Montserrat12), WARN)
    else:                                               # 空态：占位图形 + 原因 + 下一步，各出现一次
        draw_placeholder(BODY_Y, ICON)
        y = draw_centered("NO DATA", BODY_Y + ICON + MARGIN, (F.Montserrat24, F.Montserrat18, F.Montserrat14), WARN)
        y = draw_centered("Sensor not ready", y, (F.Montserrat14, F.Montserrat12), FG)
        draw_centered("Check wiring", y, (F.Montserrat14, F.Montserrat12), DIM)


shown = None
while True:
    M5.update()
    v = read_sensor()
    now = time.ticks_ms()
    if v is not None:
        last_value, last_ok_ms = v, now
        state = ("ok", v, 0)
    elif last_value is not None and time.ticks_diff(now, last_ok_ms) > STALE_MS:
        state = ("stale", last_value, time.ticks_diff(now, last_ok_ms) // 1000)
    else:
        state = ("empty", None, 0)
    if state != shown:                                  # 状态或数值变化才重绘
        draw_body(state[0], state[1], state[2])
        if shown is None:
            print("first-frame drawn")
        shown = state
    time.sleep_ms(200)
