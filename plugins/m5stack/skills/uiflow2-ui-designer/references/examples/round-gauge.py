# 仪器风圆屏表盘（Dial 240x240 / StopWatch 466x466 / 方屏也可）：刻度环就是进度，指针是唯一彩色
# 焦点：中心只有 标签 / 读数 / 单位 三层；已走过的刻度用墨色、未走过的用 FAINT；SIGNAL 指针指向当前值。
# 没有彩色渐变环、没有面积填充。数值变化 ease-out 过渡，只重画变化的刻度和中心数字。
import math
import time
import M5
from M5 import *

M5.begin()
W, H = M5.Lcd.width(), M5.Lcd.height()      # 不调用 setRotation
CX, CY = W // 2, H // 2
R = min(W, H) // 2
F = M5.Lcd.FONTS
BG, INK, DIM, FAINT, SIGNAL = 0x0F0F0E, 0xF2EFE8, 0x8A867E, 0x4A4843, 0xFF5B1F
U = 6 if R <= 120 else 10
TRACK = 2
if R <= 120:
    F_HERO, F_LABEL = (F.Montserrat48, F.Montserrat40), F.Montserrat14
else:
    F_HERO, F_LABEL = (F.Montserrat48,), F.Montserrat24
A0, SWEEP = 135, 270                         # M5GFX 角度：0° 朝右、顺时针；135° 在左下，开口朝下
TICKS = 60                                   # 60 格，每 12 格一个主刻度（0/50/100/150/200）
R_OUT = R - max(4, R // 20)                  # 刻度外缘离屏幕边缘留一点，防止圆边被裁
L_MINOR, L_MAJOR = max(5, R // 14), max(10, R // 7)
SAFE_R = R_OUT - L_MAJOR - U * 2             # 中心文字只能在刻度以内
MAX = 200
drawn = []


def polar(r, deg):
    a = math.radians(deg)
    return CX + int(r * math.cos(a)), CY + int(r * math.sin(a))


def chord(dy):
    d = SAFE_R * SAFE_R - dy * dy
    return int(2 * d ** 0.5) if d > 0 else 0


def caps_w(s, f):
    M5.Lcd.setFont(f)
    return sum(M5.Lcd.textWidth(c) for c in s) + TRACK * (len(s) - 1)


def caps_center(s, cy, f, color):
    """字距大写，水平居中于 CX、垂直中心在 cy。"""
    M5.Lcd.setFont(f)
    h = M5.Lcd.fontHeight()
    w = caps_w(s, f)
    x = CX - w // 2
    M5.Lcd.setTextColor(color, BG)
    for c in s:
        M5.Lcd.drawString(c, x, cy - h // 2)
        x += M5.Lcd.textWidth(c) + TRACK
    drawn.append((s, CX - w // 2, cy - h // 2, w, h))


def tick(k, lit):
    deg = A0 + SWEEP * k // TICKS
    major = k % 12 == 0
    x1, y1 = polar(R_OUT, deg)
    x2, y2 = polar(R_OUT - (L_MAJOR if major else L_MINOR), deg)
    color = (INK if major else DIM) if lit else (DIM if major else FAINT)
    M5.Lcd.drawLine(x1, y1, x2, y2, color)
    if major and R > 120:                    # 大表盘主刻度画 2px，小表盘 1px 就够
        M5.Lcd.drawLine(x1 + 1, y1, x2 + 1, y2, color)


def needle(v, color):
    """当前值指针：从刻度外缘向内的一段粗线 + 内端小圆点。擦除时用 BG 重画同一位置。"""
    deg = A0 + SWEEP * v // MAX
    x1, y1 = polar(R_OUT + 1, deg)
    x2, y2 = polar(R_OUT - L_MAJOR - U, deg)
    for d in (-1, 0, 1):
        M5.Lcd.drawLine(x1 + d, y1, x2 + d, y2, color)
        M5.Lcd.drawLine(x1, y1 + d, x2, y2 + d, color)
    M5.Lcd.fillCircle(x2, y2, 2, color)


M5.Lcd.setFont(F_HERO[0])
HERO_H = M5.Lcd.fontHeight()
VAL_CY = CY - HERO_H // 8                    # 读数略高于圆心，视觉上更居中
HERO_W = chord(HERO_H // 2 + HERO_H // 8)    # 读数行可用宽度（取上下沿中较窄的弦）


def draw_value(v):
    s = str(v)
    for f in F_HERO:
        M5.Lcd.setFont(f)
        if M5.Lcd.textWidth("888") <= HERO_W:   # 按最长值 "200" 级别选字号，数字变化时不换字号
            break
    h = M5.Lcd.fontHeight()
    M5.Lcd.fillRect(CX - HERO_W // 2, VAL_CY - h // 2, HERO_W, h, BG)
    w = M5.Lcd.textWidth(s)
    M5.Lcd.setTextColor(INK, BG)
    M5.Lcd.drawString(s, CX - w // 2, VAL_CY - h // 2)
    for i in range(len(drawn) - 1, -1, -1):  # 自检列表里只保留最新一份读数
        if drawn[i][0].isdigit():
            drawn.pop(i)
    drawn.append((s, CX - w // 2, VAL_CY - h // 2, w, h))


def check_inside():
    bad = 0
    for s, x, y, w, h in drawn:
        for px, py in ((x, y), (x + w, y), (x, y + h), (x + w, y + h)):
            if (px - CX) ** 2 + (py - CY) ** 2 > SAFE_R * SAFE_R:
                bad += 1
                print("ROUND-OUTSIDE", s, x, y, w, h)
                break
    print("ROUND-OK" if bad == 0 else "ROUND-BAD", W, H, "R", R, "SAFE_R", SAFE_R)


# 1. 静态层：刻度（全部未走过）、标签、单位 —— 只画一次
M5.Lcd.fillScreen(BG)
for k in range(TICKS + 1):
    tick(k, False)
M5.Lcd.setFont(F_LABEL)
LH = M5.Lcd.fontHeight()
caps_center("SPEED", VAL_CY - HERO_H // 2 - LH // 2 - U, F_LABEL, DIM)
caps_center("KM/H", VAL_CY + HERO_H // 2 + LH // 2 + U // 2, F_LABEL, DIM)
draw_value(0)
needle(0, SIGNAL)
check_inside()

# 2. 动态层：ease-out 400 ms 过渡；只重画跨过的刻度、旧/新指针和中心数字
targets = (128, 64, 172, 96)
shown, target, start, t0 = 0, 0, 0, time.ticks_ms()
next_change, k = time.ticks_ms(), 0
lit = 0
DUR = 400
while True:
    M5.update()
    now = time.ticks_ms()
    if time.ticks_diff(now, next_change) >= 0:
        start, target, t0 = shown, targets[k % len(targets)], now
        k += 1
        next_change = time.ticks_add(now, 3000)
    if shown != target:
        t = min(100, time.ticks_diff(now, t0) * 100 // DUR)
        e = 100 - (100 - t) * (100 - t) // 100   # ease-out，整数运算
        v = start + (target - start) * e // 100
        needle(shown, BG)                         # 擦旧指针（它覆盖的刻度在下面重画）
        new_lit = v * TICKS // MAX
        lo = max(0, min(lit, new_lit) - 2)
        hi = min(TICKS, max(lit, new_lit) + 2)
        for j in range(lo, hi + 1):
            tick(j, j <= new_lit)
        lit = new_lit
        shown = v
        needle(shown, SIGNAL)
        draw_value(shown)
        time.sleep_ms(16)
    else:
        time.sleep_ms(30)
