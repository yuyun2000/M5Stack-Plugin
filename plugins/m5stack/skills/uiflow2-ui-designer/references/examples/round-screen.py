# 圆屏（Dial 240x240、StopWatch 466x466 等）：以圆心和半径布局，文字宽度受“该高度处的弦长”限制
import time
import M5
from M5 import *

M5.begin()
W, H = M5.Lcd.width(), M5.Lcd.height()      # 不调用 setRotation；圆屏本身没有横竖之分
CX, CY = W // 2, H // 2
R = min(W, H) // 2                          # 屏幕半径；四角不可见，关键内容都放在 SAFE_R 内
SAFE_R = int(R * 0.78)
BG, FG, DIM, ACC, WARN = 0x101820, 0xFFFFFF, 0x8FA3BF, 0x4FC3F7, 0xFFB74D
F = M5.Lcd.FONTS
S = min(W, H)
if S <= 240:
    FONTS = (F.Montserrat40, F.Montserrat24, F.Montserrat18, F.Montserrat14)
else:
    FONTS = (F.Montserrat48, F.Montserrat40, F.Montserrat24, F.Montserrat18)


def chord(dy):
    """距圆心垂直偏移 dy 处，圆内可用的水平宽度。"""
    d = SAFE_R * SAFE_R - dy * dy
    return int(2 * (d ** 0.5)) if d > 0 else 0


def put_center(s, dy, fonts, color):
    """文字垂直中心在圆心下方 dy；选能放进该处弦长（上下沿取更窄者）的最大字号。"""
    for f in fonts:
        M5.Lcd.setFont(f)
        h = M5.Lcd.fontHeight()
        avail = min(chord(abs(dy) + h // 2), chord(max(abs(dy) - h // 2, 0)))
        if M5.Lcd.textWidth(s) <= avail:
            break
    M5.Lcd.setTextColor(color, BG)
    M5.Lcd.drawString(s, CX - M5.Lcd.textWidth(s) // 2, CY + dy - M5.Lcd.fontHeight() // 2)


M5.Lcd.fillScreen(BG)
M5.Lcd.drawCircle(CX, CY, R - 1, DIM)                           # 屏幕轮廓，截图里用来确认没有被裁切
ARC_W = max(8, R // 12)                                         # 环的粗细随屏幕半径缩放
M5.Lcd.drawArc(CX, CY, R - 6 - ARC_W, R - 6, 135, 405, 0x2A3A52)             # 进度环底轨（drawArc 画环带边线）
M5.Lcd.drawArc(CX, CY, R - 6 - ARC_W, R - 6, 135, 135 + 270 * 62 // 100, ACC)   # 进度 62%
put_center("Pressure", -int(SAFE_R * 0.55), (FONTS[-1],), DIM)  # 上：标题放在弦长够用的高度
put_center("1013", 0, FONTS, FG)                               # 中：主值，字号按弦长自适应
put_center("hPa", int(SAFE_R * 0.40), (FONTS[-2], FONTS[-1]), DIM)
put_center("A:MODE", int(SAFE_R * 0.72), (FONTS[-1],), WARN)   # 下：提示行也在安全半径内，不放四角
print("ROUND-OK", W, H, R, SAFE_R)

while True:
    M5.update()
    time.sleep_ms(20)
