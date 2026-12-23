# 仪器风按键菜单（StickC/StickS3/Cardputer/AtomS3/StamPLC/Core 等）：编号 + 名称 + 右对齐值
# 焦点：选中行 = 墨色文字 + 左侧 SIGNAL 竖条（全屏唯一彩色）；未选中行退到 DIM；没有行背景、没有图标、没有框。
# 切换选中只重画旧行和新行；可见行数、行高都来自读回的 W/H。
import time
import M5
from M5 import *

M5.begin()
W, H = M5.Lcd.width(), M5.Lcd.height()      # 不调用 setRotation
S = min(W, H)
F = M5.Lcd.FONTS
BG, INK, DIM, FAINT, RULE, SIGNAL, ALERT = 0x0F0F0E, 0xF2EFE8, 0x8A867E, 0x4A4843, 0x2A2926, 0xFF5B1F, 0xF0443A
U = 4 if S <= 135 else (6 if S <= 240 else 8)
M = U * 2
TRACK = 1 if S <= 135 else 2
F_ROW = F.Montserrat14 if S <= 135 else (F.Montserrat18 if S <= 240 else F.Montserrat24)
F_LABEL = F.Montserrat12 if S <= 240 else F.Montserrat14
drawn = []


def tw(s, f):
    M5.Lcd.setFont(f)
    return M5.Lcd.textWidth(s)


def fh(f):
    M5.Lcd.setFont(f)
    return M5.Lcd.fontHeight()


def text(s, x, y, f, color):
    M5.Lcd.setFont(f)
    M5.Lcd.setTextColor(color, BG)
    M5.Lcd.drawString(s, x, y)
    drawn.append((s, x, y, M5.Lcd.textWidth(s), M5.Lcd.fontHeight()))


def caps_w(s):
    M5.Lcd.setFont(F_LABEL)
    return sum(M5.Lcd.textWidth(c) for c in s) + TRACK * (len(s) - 1)


def caps(s, x, y, color):
    M5.Lcd.setFont(F_LABEL)
    M5.Lcd.setTextColor(color, BG)
    cx = x
    for c in s:
        M5.Lcd.drawString(c, cx, y)
        cx += M5.Lcd.textWidth(c) + TRACK
    drawn.append((s, x, y, cx - TRACK - x, M5.Lcd.fontHeight()))


# 名称两档：(完整, 简短同义)，窄屏先换短词；值是大写短词或数字，按最长合理值设计
ITEMS = [(("Wi-Fi", "Wi-Fi"), "OFFICE"), (("Bluetooth", "BT"), "OFF"),
         (("Brightness", "Light"), "72%"), (("Sound", "Sound"), "ON"),
         (("Sleep", "Sleep"), "5 MIN"), (("Storage", "Disk"), "61%"),
         (("Firmware", "Ver"), "2.1.4"), (("Reset", "Reset"), "")]

HDR_Y = M + fh(F_LABEL) + U                  # 页眉发丝线
LIST_Y = HDR_Y + U
FOOT_H = fh(F_LABEL) + U
ROW_H = fh(F_ROW) + U * 2
VISIBLE = max(1, (H - M - FOOT_H - LIST_Y) // ROW_H)
NUM_W = caps_w("00") + U * 2
BAR = 2 if S <= 240 else 3
X_NUM = M + BAR + U
X_NAME = X_NUM + NUM_W
X_END = W - M - U                            # 右侧留出滚动指示
SHOW_NUM = X_NAME + tw("Light", F_ROW) + U * 2 + tw("OFFICE", F_ROW) <= X_END
if not SHOW_NUM:                             # 很窄的屏：编号让位给名称
    X_NAME = X_NUM
sel, top = 0, 0


def forget(y0, y1):
    """重画某个区域前，从自检列表里移除该区域的旧记录。"""
    global drawn
    drawn = [d for d in drawn if not (y0 <= d[2] < y1)]


def draw_row(i):
    y = LIST_Y + (i - top) * ROW_H
    forget(y, y + ROW_H)
    M5.Lcd.fillRect(M, y, W - 2 * M - U, ROW_H, BG)
    on = i == sel
    names, val = ITEMS[i]
    danger = names[0] == "Reset"
    ty = y + (ROW_H - fh(F_ROW)) // 2
    if on:                                   # 选中：左侧 SIGNAL 竖条 + 墨色文字
        M5.Lcd.fillRect(M, y + U, BAR, ROW_H - 2 * U, SIGNAL)
    if SHOW_NUM:
        caps("%02d" % (i + 1), X_NUM, ty + fh(F_ROW) - fh(F_LABEL) - 1, DIM if on else FAINT)
    vw = tw(val, F_ROW) if val else 0
    room = X_END - vw - (U * 2 if val else 0) - X_NAME
    name = names[0] if tw(names[0], F_ROW) <= room else names[1]
    while tw(name, F_ROW) > room and len(name) > 2:
        name = name[:-2] + "."
    color = (ALERT if danger else INK) if on else (ALERT if danger else DIM)
    text(name, X_NAME, ty, F_ROW, color)
    if val:
        text(val, X_END - vw, ty, F_ROW, INK if on else FAINT)
    if i - top < VISIBLE - 1 and i + 1 < len(ITEMS):
        M5.Lcd.drawLine(X_NAME, y + ROW_H - 1, X_END - 1, y + ROW_H - 1, RULE)


def draw_scroll():
    """滚动指示：右边缘 1px 轨道 + 墨色滑块。条目不超过可见行时不画。"""
    x, y0, h = W - M, LIST_Y, VISIBLE * ROW_H
    M5.Lcd.fillRect(x - 1, y0, 2, h, BG)
    if len(ITEMS) <= VISIBLE:
        return
    M5.Lcd.drawLine(x, y0, x, y0 + h - 1, RULE)
    th = max(U * 3, h * VISIBLE // len(ITEMS))
    ty = y0 + (h - th) * top // (len(ITEMS) - VISIBLE)
    M5.Lcd.fillRect(x - 1, ty, 2, th, DIM)


def draw_count():
    s = "%02d/%02d" % (sel + 1, len(ITEMS))
    w = caps_w("00/00")
    forget(M, M + 1)                         # 页眉两段文字的 y 都是 M
    M5.Lcd.fillRect(W - M - w, M, w, fh(F_LABEL), BG)
    caps("SETTINGS", M, M, DIM)
    caps(s, W - M - caps_w(s), M, FAINT)


def draw_list():
    for i in range(top, min(len(ITEMS), top + VISIBLE)):
        draw_row(i)
    draw_scroll()


def check_layout():
    bad = 0
    for s, x, y, w, h in drawn:
        if x < M or y < M or x + w > W - M or y + h > H - M:
            bad += 1
            print("LAYOUT-OVERFLOW", s, x, y, w, h)
    print("LAYOUT-OK" if bad == 0 else "LAYOUT-BAD", W, H, "rows", VISIBLE, "num", SHOW_NUM)


# 首帧：页眉、发丝线、列表、操作提示（有哪个键就写哪个键）
M5.Lcd.fillScreen(BG)
draw_count()
M5.Lcd.drawLine(M, HDR_Y, W - M - 1, HDR_Y, RULE)
draw_list()
try:
    BtnB
    hint = "B  NEXT"
except NameError:
    hint = ""                                # 无按键的板卡：不写假提示，下面用演示模式
if hint and caps_w(hint) <= W - 2 * M:
    caps(hint, M, H - M - fh(F_LABEL), FAINT)
check_layout()


def move(step):
    global sel, top
    old = sel
    sel = (sel + step) % len(ITEMS)
    if sel < top or sel >= top + VISIBLE:    # 选中项出了窗口：平移窗口并重画列表
        top = 0 if sel < VISIBLE else sel - VISIBLE + 1
        draw_list()
    else:                                    # 窗口内移动：只重画两行
        draw_row(old)
        draw_row(sel)
    draw_count()


demo_t = time.ticks_ms()
while True:
    M5.update()
    step = 0
    if hint:
        if BtnB.wasClicked():
            step = 1
    elif time.ticks_diff(time.ticks_ms(), demo_t) > 1500:
        demo_t, step = time.ticks_ms(), 1
    if step:
        move(step)
    time.sleep_ms(20)
