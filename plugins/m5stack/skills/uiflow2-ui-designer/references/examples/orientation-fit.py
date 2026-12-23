# 方向：默认保持出厂方向；只有用户明确要求横屏/竖屏时才改，并且按读回的宽高选 rotation
import time
import M5
from M5 import *

M5.begin()
print("default", M5.Lcd.width(), M5.Lcd.height())

# None = 保持出厂方向（默认，也是最安全的选择）；"landscape"/"portrait" 只在用户明确要求时设置
WANT = None


def fit_orientation(want):
    """不同固件版本的 rotation 编号映射不同：同一个 setRotation(0) 在某些固件上是 320x240，
    在另一些固件上是 240x320。所以不要写死数字，逐个试并读回宽高。"""
    w, h = M5.Lcd.width(), M5.Lcd.height()
    if want is None or w == h:        # 没有要求，或方屏/圆屏没有横竖之分
        return
    if (w > h) == (want == "landscape"):
        return                        # 出厂方向已经满足，什么都不用改
    for r in (0, 1, 2, 3):
        M5.Lcd.setRotation(r)
        w, h = M5.Lcd.width(), M5.Lcd.height()
        print("rotation", r, w, h)
        if (w > h) == (want == "landscape"):
            return


fit_orientation(WANT)
W, H = M5.Lcd.width(), M5.Lcd.height()   # 方向定下后重新读回；此后所有坐标只来自这两个值
print("orientation", "landscape" if W > H else "portrait", W, H)

# 画面自检：四角色块 + 外框 + 居中尺寸文字，四角都可见才说明读回的宽高没错。
# 注意：模拟器截图是面板的原始朝向；用户要求的方向与出厂方向不同时，截图里文字看起来旋转 90° 是预期现象。
BG = 0x101820
M5.Lcd.fillScreen(BG)
M5.Lcd.drawRect(0, 0, W, H, 0xFFFFFF)
M5.Lcd.fillRect(0, 0, 10, 10, 0xFF0000)
M5.Lcd.fillRect(W - 10, 0, 10, 10, 0x00FF00)
M5.Lcd.fillRect(0, H - 10, 10, 10, 0x0000FF)
M5.Lcd.fillRect(W - 10, H - 10, 10, 10, 0xFFFF00)
M5.Lcd.setFont(M5.Lcd.FONTS.Montserrat14)
M5.Lcd.setTextColor(0xFFFFFF, BG)
label = "%dx%d" % (W, H)
M5.Lcd.drawString(label, (W - M5.Lcd.textWidth(label)) // 2, (H - M5.Lcd.fontHeight()) // 2)
print("ORIENT-OK", W, H)

while True:
    M5.update()
    time.sleep_ms(20)
