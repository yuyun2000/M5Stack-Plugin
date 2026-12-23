# 长文本适配：测量 -> 换行 -> 缩字号 -> 省略号，并且把返回的每一行都画出来。
# 中文没有多档字号（CN 字体只有 24px 一档），所以中文只换行/缩短；英文可以按 Montserrat 档位缩字号。
import time
import M5
from M5 import *

M5.begin()
W, H = M5.Lcd.width(), M5.Lcd.height()
S = min(W, H)
MARGIN = 4 if S <= 135 else 8
BG, FG, DIM, ACC = 0x0B1014, 0xF3F7F8, 0x98A8AE, 0x38B8C8
F = M5.Lcd.FONTS
CJK = getattr(F, "AlibabaPuHuiTiCN24", None)
LATIN_SMALL = F.Montserrat12 if S <= 135 else F.Montserrat14
LATIN_BIG = F.Montserrat24
TIERS = (F.Montserrat18, F.Montserrat14, F.Montserrat12) if S > 135 else (F.Montserrat14, F.Montserrat12)

s_drawn = []


def tw(s, font):
    M5.Lcd.setFont(font)
    return M5.Lcd.textWidth(s)


def wrap(s, font, max_w):
    """按字符换行，中英文都不会越界；返回行列表（可能为空）。"""
    lines, cur = [], ""
    for ch in s:
        t = cur + ch
        if tw(t, font) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = ch
            while tw(cur, font) > max_w and len(cur) > 1:   # 单字也超宽时硬切
                lines.append(cur[:-1])
                cur = cur[-1]
    if cur:
        lines.append(cur)
    return lines


def fit_text(s, font, max_w):
    """单行放不下就慢慢去掉尾部并加 '...'；只用于次要文本。"""
    if tw(s, font) <= max_w:
        return s
    out = s
    while len(out) > 1 and tw(out + "...", font) > max_w:
        out = out[:-1]
    return out + "..."


def fit_block(texts, fonts, max_w, max_h):
    """文案从长到短、字号从大到小试；返回 (字体, 行列表)，必须把行列表全部画出来。"""
    for font in fonts:
        for s in texts:
            lines = wrap(s, font, max_w)
            if len(lines) * M5.Lcd.fontHeight() <= max_h:
                return font, lines
    font = fonts[-1]
    lines = wrap(texts[-1], font, max_w)
    keep = max(1, max_h // M5.Lcd.fontHeight())
    lines = lines[:keep]
    lines[-1] = fit_text(lines[-1], font, max_w)
    return font, lines


def put(s, x, y, font, color=FG):
    M5.Lcd.setFont(font)
    M5.Lcd.setTextColor(color, BG)
    M5.Lcd.drawString(s, x, y)
    s_drawn.append((x, y, M5.Lcd.textWidth(s), M5.Lcd.fontHeight()))
    return y + M5.Lcd.fontHeight()


def check_layout():
    bad = 0
    for x, y, w, h in s_drawn:
        if x < 0 or y < 0 or x + w > W or y + h > H:
            bad += 1
            print("LAYOUT-OVERFLOW", x, y, w, h)
    print("LAYOUT-OK" if bad == 0 else "LAYOUT-BAD")


M5.Lcd.fillScreen(BG)

# 1. 中文长段落：CN 字体固定 24px，只能换行/缩短，不能缩字号
if CJK:
    long_text = ("网络连接已断开，正在重试。请检查路由器电源和网线，"
                 "或者在设置页面重新输入 Wi-Fi 密码后再试一次。")
    M5.Lcd.setFont(CJK)
    lh = M5.Lcd.fontHeight()
    max_h = MAX_H = H // 2
    font = CJK
    lines = wrap(long_text, font, W - 2 * MARGIN)
    if len(lines) * lh > max_h:
        keep = max(1, max_h // lh)
        lines = lines[:keep]
        lines[-1] = fit_text(lines[-1], font, W - 2 * MARGIN)
    y = MARGIN
    for line in lines:                      # 2. 返回几行就画几行，不能只画第一行
        y = put(line, MARGIN, y, font, FG)
        if y > H // 2:
            break
else:
    # 没有 CJK 字体：不要画中文，改用英文，并且同样走 测量 -> 换行
    texts = ("Network offline. Retrying.", "Network offline.", "Offline")
    font, lines = fit_block(texts, TIERS, W - 2 * MARGIN, H // 2)
    y = MARGIN
    for line in lines:
        y = put(line, MARGIN, y, font, FG)
    y += MARGIN

# 3. 英文长标题：按档位缩字号（大 -> 小），再不行才换行
font, lines = fit_block(("Environment Dashboard", "Environment", "Env."),
                        TIERS, W - 2 * MARGIN, M5.Lcd.fontHeight() * 2)
for line in lines:
    y = put(line, MARGIN, y, font, ACC)

# 4. 大数字 + 单位：右对齐 = 右边界 - 实测宽度；值用大字号，单位用小字号
value, unit = "23.5", "C"
font_v, font_u = LATIN_BIG, LATIN_SMALL
vw, uw = tw(value, font_v), tw(unit, font_u)
vx = max(MARGIN, W - MARGIN - vw - 8 - uw)
M5.Lcd.setFont(font_v)
M5.Lcd.setTextColor(FG, BG)
M5.Lcd.drawString(value, vx, y)
M5.Lcd.setFont(font_u)
M5.Lcd.setTextColor(DIM, BG)
M5.Lcd.drawString(unit, vx + vw + 8, y + 3)
s_drawn.append((vx, y, vw, M5.Lcd.fontHeight()))
y += max(M5.Lcd.fontHeight(), 12) + MARGIN

# 5. 提示行：整条保留，放不下就拆行
hints = ["A:REFRESH", "B:NEXT", "C:BACK"]
row = ""
rows = []
M5.Lcd.setFont(LATIN_SMALL)
for it in hints:
    t = it if not row else row + "  " + it
    if tw(t, LATIN_SMALL) <= W - 2 * MARGIN:
        row = t
    else:
        if row:
            rows.append(row)
        row = it
if row:
    rows.append(row)
top = H - MARGIN - len(rows) * M5.Lcd.fontHeight()
for n, row in enumerate(rows):
    put(row, MARGIN, top + n * M5.Lcd.fontHeight(), LATIN_SMALL, DIM)

check_layout()

while True:
    M5.update()
    time.sleep_ms(50)
