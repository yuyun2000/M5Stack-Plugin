# 仪器风仪表盘：一个读数 + 1px 趋势线 + 发丝线分隔的次要读数
# 焦点：读数是全屏最大的字；趋势线只用墨色，唯一彩色是"现在"那个点；没有卡片、没有面积填充。
# 空间不够时按 读数 > 趋势 > 标签 > 次要读数 的顺序取舍；横屏把次要读数放右栏。
import time
import M5
from M5 import *

M5.begin()
W, H = M5.Lcd.width(), M5.Lcd.height()      # 不调用 setRotation，不写整屏常量
S = min(W, H)
F = M5.Lcd.FONTS
BG, INK, DIM, FAINT, RULE, SIGNAL = 0x0F0F0E, 0xF2EFE8, 0x8A867E, 0x4A4843, 0x2A2926, 0xFF5B1F
U = 4 if S <= 135 else (6 if S <= 240 else 8)
M = U * 2
if S <= 135:
    F_HERO, F_VALUE, F_LABEL, TRACK = F.Montserrat40, F.Montserrat14, F.Montserrat12, 1
elif S <= 240:
    F_HERO, F_VALUE, F_LABEL, TRACK = F.Montserrat48, F.Montserrat18, F.Montserrat12, 2
else:
    F_HERO, F_VALUE, F_LABEL, TRACK = F.Montserrat48, F.Montserrat24, F.Montserrat14, 2
RECORD = True
drawn = []


def tw(s, f):
    M5.Lcd.setFont(f)
    return M5.Lcd.textWidth(s)


def fh(f):
    M5.Lcd.setFont(f)
    return M5.Lcd.fontHeight()


def note(s, x, y, w, h):
    if RECORD:
        drawn.append((s, x, y, w, h))


def text(s, x, y, f, color=INK):
    M5.Lcd.setFont(f)
    M5.Lcd.setTextColor(color, BG)
    M5.Lcd.drawString(s, x, y)
    note(s, x, y, M5.Lcd.textWidth(s), M5.Lcd.fontHeight())
    return x + M5.Lcd.textWidth(s)


def caps_w(s):
    M5.Lcd.setFont(F_LABEL)
    return sum(M5.Lcd.textWidth(c) for c in s) + TRACK * (len(s) - 1)


def caps(s, x, y, color=DIM):
    """字距大写标签：逐字绘制，字间加 TRACK px。"""
    M5.Lcd.setFont(F_LABEL)
    M5.Lcd.setTextColor(color, BG)
    cx = x
    for c in s:
        M5.Lcd.drawString(c, cx, y)
        cx += M5.Lcd.textWidth(c) + TRACK
    note(s, x, y, cx - TRACK - x, M5.Lcd.fontHeight())
    return cx - TRACK


def rule(x, y, w):
    M5.Lcd.drawLine(x, y, x + w - 1, y, RULE)


def degree_c(x, y, f):
    """°C：字体没有 °，用两个同心圆画度数圈，再接字距大写 C；顶端对齐数字顶端。返回右边界。"""
    r = max(2, fh(f) // 14)
    top = y + fh(f) // 5
    M5.Lcd.fillCircle(x + r, top + r, r, DIM)
    M5.Lcd.fillCircle(x + r, top + r, max(1, r - max(1, r // 2)), BG)
    cy = top - fh(F_LABEL) // 5
    caps("C", x + r * 2 + TRACK + 1, cy)
    return cy + fh(F_LABEL)                  # 单位块的下沿，供下方 Δ 定位


def trend(x, y, w, h, data):
    """1px 墨色折线 + 最低/最高两条 FAINT 参考线；只有"现在"的点用 SIGNAL。不填充、不画坐标轴。"""
    M5.Lcd.fillRect(x, y, w, h, BG)
    lo, hi = min(data), max(data)
    span = (hi - lo) or 1
    pad = max(3, U)
    n = len(data)
    pts = [(x + i * (w - 1 - pad) // (n - 1), y + pad + int((hi - v) * (h - 2 * pad) / span))
           for i, v in enumerate(data)]
    for yy in (y + pad, y + h - pad - 1):    # 最高/最低参考线：虚线，存在感低于折线
        for xx in range(x, x + w, U):
            M5.Lcd.drawPixel(xx, yy, FAINT)
    for k in range(n - 1):
        M5.Lcd.drawLine(pts[k][0], pts[k][1], pts[k + 1][0], pts[k + 1][1], DIM)
    ex, ey = pts[-1]
    M5.Lcd.fillCircle(ex, ey, max(2, U // 2 + 1), SIGNAL)


# 1. 数据（真实程序里来自传感器；这里是 24 个模拟样本）
samples = [21.2, 21.0, 20.8, 20.7, 20.9, 21.4, 22.0, 22.7, 23.3, 23.9, 24.6, 25.1,
           25.0, 24.6, 24.2, 23.9, 23.7, 23.4, 23.1, 23.0, 23.2, 23.3, 23.5, 23.6]
STATS = (("HUM", "64", "%"), ("CO2", "612", "PPM"), ("LUX", "7.2K", ""))

# 2. 区域与取舍：横屏右栏放次要读数；竖屏放读数下方。趋势线吃掉剩下的高度
HDR_Y = M + fh(F_LABEL) + U
TOP, BOTTOM = HDR_Y + U * 2, H - M
SH = fh(F_LABEL) + fh(F_VALUE)
SW = max(max(caps_w(l), tw(v, F_VALUE) + U // 2 + caps_w(u)) for l, v, u in STATS)
N_SIDE = min(len(STATS), (BOTTOM - TOP + U * 2) // (SH + U * 2))   # 右栏放得下几项
SIDE = W * 10 >= H * 13 and N_SIDE >= 2      # 横屏且至少放下 2 项才分栏；放不下的次要读数直接不显示
COL_W = W - 2 * M - (SW + U * 4 if SIDE else 0)
F_READ = F_HERO
for F_READ in (F_HERO, F.Montserrat40, F.Montserrat24):
    if tw("00.0", F_READ) + U * 4 + caps_w("C") <= COL_W:
        break
READ_Y = TOP + fh(F_LABEL)
TREND_Y = READ_Y + fh(F_READ) + U * 2
stat_rows = 0
if not SIDE:                                  # 竖屏：最多放下几项次要读数（每项一行）
    room = BOTTOM - TREND_Y - U * 8           # 至少给趋势线留 8U 高
    stat_rows = max(0, min(len(STATS), (room - U * 2) // (SH + U)))
STATS_Y = BOTTOM - stat_rows * (SH + U) + U if stat_rows else BOTTOM
TREND_H = (STATS_Y - U * 3 if stat_rows else BOTTOM) - TREND_Y
TREND_W = COL_W


def draw_reading(value, delta):
    """只擦读数行；Δ（1 小时变化）放在单位下方，用 DIM 不用红绿：变化幅度是信息，不是告警。"""
    M5.Lcd.fillRect(M, READ_Y, COL_W, fh(F_READ), BG)
    end = text("%.1f" % value, M, READ_Y, F_READ)
    unit_bottom = degree_c(end + U, READ_Y, F_READ)
    d = "%+.1f" % delta
    dy = READ_Y + fh(F_READ) - fh(F_LABEL) - fh(F_READ) // 6   # 与数字基线附近对齐
    if dy >= unit_bottom + 1 and end + U + caps_w(d) <= M + COL_W:   # 放不下就不画 Δ
        caps(d, end + U, dy)


def stat(label, value, unit, x, y):
    caps(label, x, y)
    end = text(value, x, y + fh(F_LABEL), F_VALUE)
    if unit:
        caps(unit, end + U // 2, y + fh(F_LABEL) + fh(F_VALUE) - fh(F_LABEL) - 1)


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
    print("LAYOUT-OK" if bad == 0 else "LAYOUT-BAD", W, H, "side" if SIDE else "stack",
          "stats", N_SIDE if SIDE else stat_rows)


# 3. 首帧：页眉、标签、读数、趋势、次要读数；之后只重画读数和趋势
M5.Lcd.fillScreen(BG)
caps("GREENHOUSE", M, M)
caps("1H", W - M - caps_w("1H"), M, FAINT)     # 页眉右侧写时间窗口，而不是装饰性的 LIVE
rule(M, HDR_Y, W - 2 * M)
caps("TEMP", M, TOP)
draw_reading(samples[-1], samples[-1] - samples[0])
if TREND_H >= U * 6:
    trend(M, TREND_Y, TREND_W, TREND_H, samples)
if SIDE:
    sx = W - M - SW
    M5.Lcd.drawLine(sx - U * 2, TOP, sx - U * 2, BOTTOM - 1, RULE)
    for i in range(N_SIDE):
        stat(*STATS[i], sx, TOP + i * (SH + U * 2))
elif stat_rows:
    rule(M, STATS_Y - U * 2, W - 2 * M)
    for i in range(stat_rows):
        stat(*STATS[i], M, STATS_Y + i * (SH + U))
check_layout()
RECORD = False

last = time.ticks_ms()
while True:
    M5.update()
    if time.ticks_diff(time.ticks_ms(), last) >= 5000:   # 示例：每 5 s 追加一个模拟样本（夹在两位数内）
        last = time.ticks_ms()
        nxt = samples[-1] + ((last // 5000) % 5 - 2) * 0.1
        samples = samples[1:] + [max(10.0, min(39.9, nxt))]
        draw_reading(samples[-1], samples[-1] - samples[0])
        if TREND_H >= U * 6:
            trend(M, TREND_Y, TREND_W, TREND_H, samples)
    time.sleep_ms(20)
