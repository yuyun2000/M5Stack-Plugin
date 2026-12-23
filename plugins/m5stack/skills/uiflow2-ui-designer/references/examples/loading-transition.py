# 仪器风 加载 -> 读数：一条刻度式进度线 + 原位替换的阶段文字，完成后读数 ease-out 计数入场并静止
# 焦点：等待时屏上只有"正在做什么"和"进度到哪"；进度头是唯一彩色；没有转圈、没有百分比跳动。
# 每帧只画进度线新增的那一段，不清屏；所有动画都有结束条件。
import time
import M5
from M5 import *

M5.begin()
W, H = M5.Lcd.width(), M5.Lcd.height()      # 不调用 setRotation
S = min(W, H)
F = M5.Lcd.FONTS
BG, INK, DIM, FAINT, RULE, SIGNAL = 0x0F0F0E, 0xF2EFE8, 0x8A867E, 0x4A4843, 0x2A2926, 0xFF5B1F
U = 4 if S <= 135 else (6 if S <= 240 else 8)
M = U * 2
TRACK = 1 if S <= 135 else 2
F_HERO = F.Montserrat40 if S <= 135 else F.Montserrat48
F_LABEL = F.Montserrat12 if S <= 240 else F.Montserrat14
STAGES = ("CONNECTING", "SYNCING", "READY")


def fh(f):
    M5.Lcd.setFont(f)
    return M5.Lcd.fontHeight()


def tw(s, f):
    M5.Lcd.setFont(f)
    return M5.Lcd.textWidth(s)


def caps_w(s):
    M5.Lcd.setFont(F_LABEL)
    return sum(M5.Lcd.textWidth(c) for c in s) + TRACK * (len(s) - 1)


def caps(s, x, y, color):
    M5.Lcd.setFont(F_LABEL)
    M5.Lcd.setTextColor(color, BG)
    for c in s:
        M5.Lcd.drawString(c, x, y)
        x += M5.Lcd.textWidth(c) + TRACK


def ease_out(t):
    return 100 - (100 - t) * (100 - t) // 100       # t、返回值都是 0..100 的整数


# 版式：左对齐线 M。最终画面 = 阶段文字 / 进度线 / 读数 / 说明，整体垂直居中；
# 加载时只出现上半部分，但它已经在最终位置，转场时不需要移动任何东西
LINE_W = W - 2 * M
TOTAL = fh(F_LABEL) + U * 3 + U * 4 + fh(F_HERO) + U + fh(F_LABEL)
Y0 = max(M, (H - TOTAL) // 2)
STAGE_Y = Y0
LINE_Y = STAGE_Y + fh(F_LABEL) + U * 3
READ_Y = LINE_Y + U * 4
STEP_X = [M + LINE_W * i // len(STAGES) for i in range(len(STAGES) + 1)]


def stage_text(i):
    M5.Lcd.fillRect(M, STAGE_Y, LINE_W, fh(F_LABEL), BG)   # 整行擦掉再画，数字宽度不同也不留残影
    caps(STAGES[i], M, STAGE_Y, INK if i == len(STAGES) - 1 else DIM)
    n = "%02d/%02d" % (i + 1, len(STAGES))
    caps(n, W - M - caps_w(n), STAGE_Y, FAINT)


def progress_to(x_from, x_to):
    """进度线：已完成段 INK、头部 U 宽 SIGNAL；只画 [x_from, x_to) 新增部分。"""
    if x_to <= x_from:
        return
    start = max(M, x_from - U)                     # 把上一帧的 SIGNAL 头部也刷回 INK
    M5.Lcd.fillRect(start, LINE_Y - 1, x_to - start, 3, INK)
    head = max(M, x_to - U)
    M5.Lcd.fillRect(head, LINE_Y - 1, x_to - head, 3, SIGNAL)


# 1. 首帧：先于任何阻塞初始化上屏
M5.Lcd.fillScreen(BG)
M5.Lcd.drawLine(M, LINE_Y, M + LINE_W - 1, LINE_Y, RULE)
for x in STEP_X:                                     # 阶段分界刻度：说明一共几步
    M5.Lcd.drawLine(x - (1 if x == STEP_X[-1] else 0), LINE_Y - U, x - (1 if x == STEP_X[-1] else 0), LINE_Y + U, FAINT)
stage_text(0)
print("LOADING-FIRST-FRAME", W, H)

# 2. 加载：真实程序在这里分阶段做 WiFi/传感器初始化；示例每阶段 900 ms，进度线在阶段内匀速前进
t0 = time.ticks_ms()
STAGE_MS = 900
drawn_x, stage = M, 0
while True:
    M5.update()
    el = time.ticks_diff(time.ticks_ms(), t0)
    i = min(len(STAGES) - 2, el // STAGE_MS)          # 最后一个阶段 READY 是结果，不计时
    if i != stage:
        stage = i
        stage_text(stage)
    x = M + LINE_W * min(el, STAGE_MS * (len(STAGES) - 1)) // (STAGE_MS * (len(STAGES) - 1))
    progress_to(drawn_x, x)
    drawn_x = max(drawn_x, x)
    if el >= STAGE_MS * (len(STAGES) - 1):
        break
    time.sleep_ms(16)
M5.Lcd.fillRect(M, LINE_Y - 1, LINE_W, 3, INK)       # 完成：整条墨色，SIGNAL 头部消失
stage_text(len(STAGES) - 1)

# 3. 转场：读数在进度线下方 600 ms ease-out 计数入场，结束后静止
TARGET, DUR = 2048, 600
box = tw("0000", F_HERO) + U
t1, shown = time.ticks_ms(), -1
while shown != TARGET:
    M5.update()
    t = min(100, time.ticks_diff(time.ticks_ms(), t1) * 100 // DUR)
    v = TARGET * ease_out(t) // 100
    if v != shown:
        shown = v
        M5.Lcd.fillRect(M, READ_Y, box, fh(F_HERO), BG)
        M5.Lcd.setFont(F_HERO)
        M5.Lcd.setTextColor(INK, BG)
        M5.Lcd.drawString(str(v), M, READ_Y)
    time.sleep_ms(16)
caps("STEPS TODAY", M, READ_Y + fh(F_HERO) + U, DIM)
print("TRANSITION-DONE", shown, "bottom", READ_Y + fh(F_HERO) + U + fh(F_LABEL), "H", H)

while True:
    M5.update()
    time.sleep_ms(30)
