# 仪器风 Instrument 工具包（本 skill 的默认风格，M5.Lcd 直绘）
# 规则见 aesthetics.md：一屏一个读数；正常不着色；信号色每屏最多一处；没有盒子；刻度即装饰。
# 示例画面：智能插座功率读数。横屏/竖屏/方屏按空间取舍内容；有 A 键时按 A 切换开关。
import time
import M5
from M5 import *

M5.begin()
W, H = M5.Lcd.width(), M5.Lcd.height()      # 读回值即出厂方向；不调用 setRotation
S = min(W, H)
F = M5.Lcd.FONTS

# 1. Token：深色是默认；EPD、强光或用户要求浅色时 T = PAPER；品牌化只换 signal
DARK = dict(bg=0x0F0F0E, ink=0xF2EFE8, dim=0x8A867E, faint=0x4A4843, rule=0x2A2926,
            signal=0xFF5B1F, alert=0xF0443A)
PAPER = dict(bg=0xEFECE4, ink=0x161513, dim=0x6E6A62, faint=0xA9A59C, rule=0xD3CFC5,
             signal=0xE8490F, alert=0xC8302A)
T = DARK
BG, INK, DIM, FAINT, RULE = T["bg"], T["ink"], T["dim"], T["faint"], T["rule"]
SIGNAL, ALERT = T["signal"], T["alert"]

# 2. 节奏与字阶：U 是唯一的间距单位，M = 2U 是唯一的左对齐线
U = 4 if S <= 135 else (6 if S <= 240 else 8)
M = U * 2
if S <= 135:
    F_HERO, F_VALUE, F_LABEL, TRACK = F.Montserrat40, F.Montserrat14, F.Montserrat12, 1
elif S <= 240:
    F_HERO, F_VALUE, F_LABEL, TRACK = F.Montserrat48, F.Montserrat18, F.Montserrat12, 2
else:
    F_HERO, F_VALUE, F_LABEL, TRACK = F.Montserrat48, F.Montserrat24, F.Montserrat14, 2
MK = 2 if S <= 240 else 3                    # 当前值标记的宽度
RECORD = True                                # 首帧登记文字矩形供 check_layout，之后关闭
drawn = []


def tw(s, f):
    M5.Lcd.setFont(f)
    return M5.Lcd.textWidth(s)


def fh(f):
    M5.Lcd.setFont(f)
    return M5.Lcd.fontHeight()


def text(s, x, y, f, color=INK):
    M5.Lcd.setFont(f)
    M5.Lcd.setTextColor(color, BG)
    M5.Lcd.drawString(s, x, y)
    w = M5.Lcd.textWidth(s)
    if RECORD:
        drawn.append((s, x, y, w, M5.Lcd.fontHeight()))
    return x + w


def caps_w(s):
    M5.Lcd.setFont(F_LABEL)
    s = s.upper()
    return sum(M5.Lcd.textWidth(c) for c in s) + TRACK * (len(s) - 1)


def caps(s, x, y, color=DIM):
    """字距大写标签（本风格的标志）：逐字绘制，每字后加 TRACK px。只用于 ASCII 短标签和单位。"""
    s = s.upper()
    M5.Lcd.setFont(F_LABEL)
    M5.Lcd.setTextColor(color, BG)
    cx = x
    for c in s:
        M5.Lcd.drawString(c, cx, y)
        cx += M5.Lcd.textWidth(c) + TRACK
    w = max(0, cx - TRACK - x)
    if RECORD:
        drawn.append((s, x, y, w, M5.Lcd.fontHeight()))
    return x + w


def rule(x, y, w):
    M5.Lcd.drawLine(x, y, x + w - 1, y, RULE)


def hero_font(value, unit, max_w):
    """读数字号：从 HERO 往下试，放不下才降级；读数永远是全屏最大的字。"""
    for f in (F_HERO, F.Montserrat40, F.Montserrat24):
        if tw(value, f) + U + caps_w(unit) <= max_w:
            return f
    return F.Montserrat24


def readout(value, unit, x, y, f, color=INK, erase_w=0):
    """读数行：巨大数字 + 右上角字距大写单位（单位顶端对齐数字顶端）。erase_w > 0 时先擦这一行再画。"""
    if erase_w:
        M5.Lcd.fillRect(x, y, erase_w, fh(f), BG)
    end = text(value, x, y, f, color)
    caps(unit, end + U, y + fh(f) // 5 - fh(F_LABEL) // 5)


def scale_h():
    return U * 2 + U // 2 + fh(F_LABEL)


def scale(x, y, w, value, lo, hi, majors=3):
    """刻度尺：基线 RULE、次刻度 FAINT、主刻度 DIM + 数字；当前值 = SIGNAL 竖标记（全屏唯一彩色）。"""
    th = U * 2
    base = y + th
    M5.Lcd.fillRect(x, y - U // 2, w, scale_h() + U // 2, BG)
    M5.Lcd.drawLine(x, base, x + w - 1, base, RULE)
    n, step = 20, 20 // (majors - 1)
    for k in range(n + 1):
        tx = x + (w - 1) * k // n
        major = k % step == 0
        M5.Lcd.drawLine(tx, base - (th if major else th // 2), tx, base - 1, DIM if major else FAINT)
    for i in range(majors):
        s = str(lo + (hi - lo) * i // (majors - 1))
        tx = x + (w - 1) * i // (majors - 1) - caps_w(s) // 2
        caps(s, max(x, min(x + w - caps_w(s), tx)), base + U // 2, FAINT)
    v = max(lo, min(hi, value))
    mx = x + (w - 1) * (v - lo) // (hi - lo)
    M5.Lcd.fillRect(max(x, mx - MK // 2), y - U // 2, MK, th + U // 2 + 1, SIGNAL)


def stat(label, value, unit, x, y):
    caps(label, x, y)
    end = text(value, x, y + fh(F_LABEL), F_VALUE)
    caps(unit, end + U // 2 + 1, y + fh(F_LABEL) + fh(F_VALUE) - fh(F_LABEL) - 1)


def stat_w(item):
    label, value, unit = item
    return max(caps_w(label), tw(value, F_VALUE) + U // 2 + 1 + caps_w(unit))


def check_layout():
    bad = 0
    for s, x, y, w, h in drawn:
        if x < M or y < M or x + w > W - M or y + h > H - M:
            bad += 1
            print("LAYOUT-OVERFLOW", s, x, y, w, h)
    for i in range(len(drawn)):
        for j in range(i + 1, len(drawn)):
            a, b = drawn[i], drawn[j]
            if a[1] < b[1] + b[3] and b[1] < a[1] + a[3] and a[2] < b[2] + b[4] and b[2] < a[2] + a[4]:
                bad += 1
                print("LAYOUT-OVERLAP", a[0], b[0])
    print("LAYOUT-OK" if bad == 0 else "LAYOUT-BAD", W, H)


# 3. 演示：内容按优先级取舍 —— 读数 > 刻度 > 标签 > 次要读数 > 操作提示；放不下的整块不画，读数不缩小
try:
    BtnA
    HAS_A = True
except NameError:
    HAS_A = False
LO, HI = 0, 300
STATS = (("TODAY", "0.82", "KWH"), ("MONTH", "18.4", "KWH"))
on = True

HDR_Y = M + fh(F_LABEL) + U                  # 页眉发丝线
TOP, BOTTOM = HDR_Y + U * 2, H - M
SW = max(stat_w(s) for s in STATS)
SH = fh(F_LABEL) + fh(F_VALUE)
SIDE_H = len(STATS) * SH + (len(STATS) - 1) * U * 2
SIDE = W * 10 >= H * 13 and SIDE_H <= BOTTOM - TOP   # 横屏且右栏放得下：次要读数放右栏
COL_W = W - 2 * M - (SW + U * 4 if SIDE else 0)
F_READ = hero_font("300", "W", COL_W)        # 按最长合理值选字号，数值变化时版式不跳
ROW2 = 2 * SW + U * 4 <= W - 2 * M           # 竖屏时两项次要读数能否并排
need = {"read": fh(F_READ), "scale": U * 2 + scale_h(), "label": fh(F_LABEL),
        # 横屏右栏独占整列高度（SIDE 已保证放得下），不占左栏；竖屏排在读数下方
        "stats": 0 if SIDE else U * 3 + (SH if ROW2 else 2 * SH + U),
        "foot": U * 2 + fh(F_LABEL)}
show, used = set(), 0
for k in ("read", "scale", "label", "stats", "foot"):
    if k == "foot" and not HAS_A:
        continue                             # 没有实体键就没有操作提示
    if k == "read" or used + need[k] <= BOTTOM - TOP:
        show.add(k)
        used += need[k]

# 4. 摆放：读数和次要读数从上往下排；操作提示和刻度从下往上排，中间的空白留给读数
READ_Y = TOP + (fh(F_LABEL) if "label" in show else 0)
by = BOTTOM
if "foot" in show:
    by -= fh(F_LABEL)
    FOOT_Y = by
    by -= U * 2
SCALE_Y = by - scale_h()                     # 刻度块下沿正好落在 by
SCALE_W = COL_W                              # 横屏时刻度只在左栏，不穿过右栏


def draw_reading():
    """开关切换时只重画数字行、刻度和页眉右侧状态，不整屏刷新。"""
    readout("126" if on else "0", "W", M, READ_Y, F_READ, INK if on else DIM, erase_w=COL_W)
    if "scale" in show:
        scale(M, SCALE_Y, SCALE_W, 126 if on else 0, LO, HI)
    sw = caps_w("OFF")
    M5.Lcd.fillRect(W - M - sw, M, sw, fh(F_LABEL), BG)
    st = "ON" if on else "OFF"
    caps(st, W - M - caps_w(st), M, INK if on else DIM)


M5.Lcd.fillScreen(BG)
caps("DESK PLUG", M, M)
rule(M, HDR_Y, W - 2 * M)
if "label" in show:
    caps("POWER", M, TOP)
draw_reading()
if SIDE and "stats" in show:                 # 右栏：一条竖发丝线 + 纵向排列的次要读数
    sx = W - M - SW
    M5.Lcd.drawLine(sx - U * 2, TOP, sx - U * 2, TOP + SIDE_H - 1, RULE)
    for i, item in enumerate(STATS):
        stat(*item, sx, TOP + i * (SH + U * 2))
elif "stats" in show:                        # 读数下方：发丝线分组，能并排就并排
    sy = READ_Y + fh(F_READ) + U * 3
    rule(M, sy - U * 2, W - 2 * M)
    stat(*STATS[0], M, sy)
    if ROW2:
        stat(*STATS[1], M + (W - 2 * M) // 2, sy)
    else:
        stat(*STATS[1], M, sy + SH + U)
if "foot" in show:
    caps("A  TOGGLE", M, FOOT_Y, FAINT)
check_layout()
print("SHOW", sorted(show), "side" if SIDE else "stack")
RECORD = False

while True:
    M5.update()
    if HAS_A and BtnA.wasClicked():
        on = not on
        draw_reading()
    time.sleep_ms(20)
