# 布局前奏：读回屏幕 -> 派生安全区 -> 先量后画 -> 不截断 -> 画完自检
# 任何带屏幕的 UIFlow2 程序都先复用这里的 put / fit_block / hint_rows / check_layout。
# 中文/日文/韩文界面：本文件的字体全是 Montserrat（只有 ASCII），必须再读 cjk-text.py
# 里的字体探测、safe() 标点半角化和字形自检，否则中文会画成方框。
import time
import M5
from M5 import *

M5.begin()
# 1. 尺寸与方向：M5.begin() 后读回的宽高就是板卡出厂的正常方向。
#    不调用 setRotation（编号映射随固件版本变化），不写死 320/240/135/466 等整屏常量。
W, H = M5.Lcd.width(), M5.Lcd.height()
print("layout", W, H)

ROUND = False                # 圆屏（Dial、StopWatch 等）改成 True：四角不可见，内容只能放在内接安全区里
S = min(W, H)
MARGIN = 4 if S <= 135 else max(8, S // 30)   # 安全边距：文字、描边、装饰、提示行都在它里面
GAP = 4 if S <= 135 else 8                    # 同一行文本组之间的间距
if ROUND:
    SW = SH = int(S * 0.707) - 2 * MARGIN     # 圆的内接正方形
    SX, SY = (W - SW) // 2, (H - SH) // 2
else:
    SX, SY, SW, SH = MARGIN, MARGIN, W - 2 * MARGIN, H - 2 * MARGIN   # 安全区 x, y, 宽, 高
BG, FG, DIM, ACC = 0x101820, 0xFFFFFF, 0x8FA3BF, 0x4FC3F7
F = M5.Lcd.FONTS
if S <= 135:      # 字号档位按短边选，顺序 大 -> 小；fit_block 会从大往小试
    FONTS = (F.Montserrat14, F.Montserrat12)
elif S <= 240:
    FONTS = (F.Montserrat24, F.Montserrat18, F.Montserrat14)
else:
    FONTS = (F.Montserrat48, F.Montserrat24, F.Montserrat18)
drawn = []


def tw(s, font):
    M5.Lcd.setFont(font)
    return M5.Lcd.textWidth(s)


def fh(font):
    M5.Lcd.setFont(font)
    return M5.Lcd.fontHeight()


def put(s, x, y, font, color=FG):
    """所有文字都经过它：先设字体再画，并登记占用矩形供 check_layout 自检。"""
    M5.Lcd.setFont(font)
    M5.Lcd.setTextColor(color, BG)
    M5.Lcd.drawString(s, x, y)
    drawn.append((s, x, y, M5.Lcd.textWidth(s), M5.Lcd.fontHeight()))
    return y + M5.Lcd.fontHeight()


def wrap(s, font, max_w):
    """按词换行；超长词或无空格的中文按字符切，不会越界。"""
    lines, cur = [], ""
    for word in s.split(" "):
        t = word if not cur else cur + " " + word
        if tw(t, font) <= max_w:
            cur = t
            continue
        if cur:
            lines.append(cur)
        cur = word
        while len(cur) > 1 and tw(cur, font) > max_w:
            k = len(cur) - 1
            while k > 1 and tw(cur[:k], font) > max_w:
                k -= 1
            lines.append(cur[:k])
            cur = cur[k:]
    if cur:
        lines.append(cur)
    return lines


def fit_block(texts, max_w, max_h):
    """texts 是同义文案，从完整到简短。顺序：完整文案先换行 -> 换小一号字体 -> 换更短文案；
    全部放不下才对最短文案末行加 ...（只用于次要文本）。"""
    if isinstance(texts, str):
        texts = (texts,)
    for s in texts:
        for font in FONTS:
            lines = wrap(s, font, max_w)
            if len(lines) * fh(font) <= max_h:
                return font, lines
    font = FONTS[-1]
    lines = wrap(texts[-1], font, max_w)[:max(1, max_h // fh(font))]
    last = lines[-1]
    while len(last) > 1 and tw(last + "...", font) > max_w:
        last = last[:-1]
    lines[-1] = last + "..."
    return font, lines


def hint_rows(items, font, max_w):
    """操作提示（如 'C:REFRESH'）整条保留，放不下就拆到下一行，绝不截断操作名。"""
    rows, cur = [], ""
    for it in items:
        t = it if not cur else cur + "  " + it
        if tw(t, font) <= max_w:
            cur = t
        else:
            rows.append(cur)
            cur = it
    rows.append(cur)
    return rows


def check_layout():
    bad = 0
    for s, x, y, w, h in drawn:
        if x < SX or y < SY or x + w > SX + SW or y + h > SY + SH:
            bad += 1
            print("LAYOUT-OVERFLOW", s, x, y, w, h, "safe", SX, SY, SW, SH)
    for i in range(len(drawn)):
        for j in range(i + 1, len(drawn)):
            a, b = drawn[i], drawn[j]
            if a[1] < b[1] + b[3] and b[1] < a[1] + a[3] and a[2] < b[2] + b[4] and b[2] < a[2] + a[4]:
                bad += 1
                print("LAYOUT-OVERLAP", a[0], b[0])
    print("LAYOUT-OK" if bad == 0 else "LAYOUT-BAD", len(drawn))


# 2. 首帧：背景 + 标题 + 主值 + 状态 + 说明 + 提示，全部落在安全区里
M5.Lcd.fillScreen(BG)
font, lines = fit_block(("Sensor Dashboard", "Sensors"), SW, fh(FONTS[0]))
y = SY
for line in lines:                       # fit_block 可能返回多行，必须全部画出，不能只取第一行
    y = put(line, SX, y, font, ACC)

value, unit = "23.5", "C"
vx = SX + SW - tw(unit, FONTS[1]) - GAP - tw(value, FONTS[0])     # 右对齐 = 右边界 - 实测宽度
y = max(y, put(value, vx, y + GAP, FONTS[0], FG))
put(unit, vx + tw(value, FONTS[0]) + GAP, y - fh(FONTS[1]), FONTS[1], DIM)
y = put("WiFi: connecting", SX, y + GAP, FONTS[-1], DIM)

hints = ["A:NEXT", "B:SELECT", "C:REFRESH"]
rows = hint_rows(hints, FONTS[-1], SW)
hint_top = SY + SH - len(rows) * fh(FONTS[-1])
for n, row in enumerate(rows):
    put(row, SX, hint_top + n * fh(FONTS[-1]), FONTS[-1], DIM)

font, lines = fit_block(("Waiting for the first reading. Check the sensor cable if this stays empty.",
                         "Waiting for reading. Check cable.", "No reading yet"),
                        SW, hint_top - GAP - (y + GAP))
for n, line in enumerate(lines):
    put(line, SX, y + GAP + n * fh(font), font, FG)

# 3. 自检：串口出现 LAYOUT-OK 才算通过；LAYOUT-OVERFLOW/OVERLAP 必须改布局，不能带着交付
check_layout()
while True:
    M5.update()
    time.sleep_ms(20)
