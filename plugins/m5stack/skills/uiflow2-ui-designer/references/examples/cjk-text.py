# 中文字体安全绘制：探测 CJK 字体 -> 标点半角化 -> 按内容选字体 -> 字形/边界自检
# 中文/日文/韩文界面必读；纯英文界面可以直接用 layout-prelude.py 里的 Montserrat。
import time
import M5
from M5 import *

M5.begin()
W, H = M5.Lcd.width(), M5.Lcd.height()
F = M5.Lcd.FONTS
S = min(W, H)
MARGIN = 4 if S <= 135 else 8
BG, FG, DIM, ACC = 0x0B1014, 0xF3F7F8, 0x98A8AE, 0x38B8C8

# 1. 字体探测：CJK 字体按固件编译，不是每块板都有（例如 StickC Plus 就没有）
CJK = getattr(F, "AlibabaPuHuiTiCN24", None)
LATIN = F.Montserrat14
HEAD = F.Montserrat18
VALUE = F.Montserrat24
print("CJK-FONT", "AlibabaPuHuiTiCN24" if CJK else "MISSING")

# 2. 中文标点/符号 -> 半角 ASCII；CN 字体没有这些字形，直接画就是方框
PUNCT = {
    "，": ",", "。": ".", "！": "!", "？": "?", "：": ":", "；": ";",
    "（": "(", "）": ")", "【": "[", "】": "]", "「": '"', "」": '"',
    "『": '"', "』": '"', "“": '"', "”": '"', "‘": "'", "’": "'",
    "《": "<", "》": ">", "〈": "<", "〉": ">", "、": ",",
    "…": "...", "—": "-", "–": "-", "·": ".", "～": "~",
    "￥": "CNY", "¥": "CNY", "°": " ", "℃": "C", "±": "+/-",
    "×": "x", "÷": "/", "→": "->", "←": "<-", "↑": "^", "↓": "v",
    "★": "*", "☆": "*", "●": "*", "○": "o", "■": "#", "□": "#",
    "✓": "OK", "✔": "OK", "✗": "X", "①": "1", "②": "2", "•": "-",
}
CJK_RANGES = ((0x4E00, 0x9FFF), (0x3400, 0x4DBF), (0x3040, 0x30FF), (0xAC00, 0xD7AF))
drawn = []


def _is_cjk(o):
    for lo, hi in CJK_RANGES:
        if lo <= o <= hi:
            return True
    return False


def safe(s):
    """把用户文案变成字体一定有字形的字符串。汉字/假名/谚文保留，其余非 ASCII 转 ASCII。"""
    out = []
    for ch in s:
        o = ord(ch)
        if o < 128:
            out.append(ch)
        elif 0xFF01 <= o <= 0xFF5E:              # 全角字母/数字/符号 -> 半角
            out.append(chr(o - 0xFEE0))
        elif ch in PUNCT:
            out.append(PUNCT[ch])
        elif _is_cjk(o):
            out.append(ch)                        # 交给 CJK 字体
        else:
            out.append("?")                       # 兜底：换掉字体肯定没有的符号
    return "".join(out)


def font_for(s):
    """整段文字只要含一个非 ASCII 字符就整段用 CJK 字体；纯 ASCII 才用 Montserrat。"""
    for ch in s:
        if ord(ch) > 127:
            return CJK or LATIN
    return LATIN


def tw(s, font):
    M5.Lcd.setFont(font)
    return M5.Lcd.textWidth(s)


def fh(font):
    M5.Lcd.setFont(font)
    return M5.Lcd.fontHeight()


def fit_line(s, max_w):
    """单行放不下时从尾部截断加 ...，只用于次要文本；主要文案应改写或换行。"""
    f = font_for(s)
    if tw(s, f) <= max_w:
        return s
    out = s
    while len(out) > 1 and tw(out + "...", f) > max_w:
        out = out[:-1]
    return out + "..."


def put(s, x, y, color=FG):
    """所有文字都经过它：规范化 -> 选字体 -> 先量后画 -> 登记矩形。"""
    s = safe(s)
    f = font_for(s)
    M5.Lcd.setFont(f)
    M5.Lcd.setTextColor(color, BG)
    M5.Lcd.drawString(s, x, y)
    w, h = M5.Lcd.textWidth(s), M5.Lcd.fontHeight()
    drawn.append((s, x, y, w, h))
    print("PUT", x, y, w, h, "CN" if f is CJK else "LATIN")
    return y + h


def check_glyphs(s):
    """字形自检：非 ASCII 字符宽度等于该字体 PUA fallback 宽度 => 这个字会画成方框。"""
    s = safe(s)
    f = font_for(s)
    M5.Lcd.setFont(f)
    fallback = M5.Lcd.textWidth("\ue000")
    bad = []
    for ch in s:
        if ord(ch) > 127 and M5.Lcd.textWidth(ch) == fallback:
            bad.append("U+%04X" % ord(ch))
    print("FONT-OK" if not bad else "FONT-MISSING " + " ".join(bad))
    return not bad


def check_layout():
    bad = 0
    for s, x, y, w, h in drawn:
        if x < 0 or y < 0 or x + w > W or y + h > H:
            bad += 1
            print("LAYOUT-OVERFLOW", s, x, y, w, h)
    for i in range(len(drawn)):
        for j in range(i + 1, len(drawn)):
            a, b = drawn[i], drawn[j]
            if a[1] < b[1] + b[3] and b[1] < a[1] + a[3] and a[2] < b[2] + b[4] and b[2] < a[2] + a[4]:
                bad += 1
                print("LAYOUT-OVERLAP", a[0], b[0])
    print("LAYOUT-OK" if bad == 0 else "LAYOUT-BAD")


# 3. 先给底部提示行留位置，正文只在剩余区域里排版
M5.Lcd.fillScreen(BG)
small = S <= 135
if CJK:
    title = "设置"
    status = "已联网" if small else "网络已连接!"
    detail = "温度 23.5C" if small else "温度 23.5℃ · 正在同步…"
    hint = "A:确定  B:返回"
else:
    title = "Settings"
    status = "Net OK" if small else "Network OK!"
    detail = "23.5 C" if small else "23.5 C - syncing..."
    hint = "A:OK  B:Back"

hint_font = font_for(safe(hint))
M5.Lcd.setFont(hint_font)
row_h = M5.Lcd.fontHeight()
hint_rows = 2 if M5.Lcd.textWidth(safe(hint)) > W - 2 * MARGIN else 1
hint_top = H - MARGIN - hint_rows * row_h
body_bottom = hint_top - MARGIN


def has_room(font):
    M5.Lcd.setFont(font)
    return body_bottom - y >= M5.Lcd.fontHeight() + MARGIN


y = MARGIN
y = put(title, MARGIN, y, ACC) + MARGIN

# 状态点用图元画，不依赖 "●" 字形；空间不够就跳过整行
if has_room(font_for(safe(status))):
    M5.Lcd.fillCircle(MARGIN + 3, y + 6, 3, 0x58C78A)
    y = put(fit_line(status, W - 2 * MARGIN - 9), MARGIN + 9, y, FG) + MARGIN

if has_room(font_for(safe(detail))):
    y = put(fit_line(detail, W - 2 * MARGIN), MARGIN, y, DIM) + MARGIN

# 4. 大数字仍用 Montserrat（CN 字体只有一档 24px）；空间不够就省略，不硬塞
num, unit = "23.5", "C"
if body_bottom - y >= fh(VALUE) + MARGIN:
    nw = tw(num, VALUE)
    uw = tw(unit, LATIN)
    vx = max(MARGIN, W - MARGIN - nw - 4 - uw)
    M5.Lcd.setFont(VALUE)
    M5.Lcd.setTextColor(FG, BG)
    M5.Lcd.drawString(num, vx, y)
    drawn.append((num, vx, y, nw, fh(VALUE)))
    M5.Lcd.setFont(LATIN)
    M5.Lcd.setTextColor(DIM, BG)
    M5.Lcd.drawString(unit, vx + nw + 4, y + 3)
    drawn.append((unit, vx + nw + 4, y + 3, uw, fh(LATIN)))

# 5. 提示行：整条保留，放不下就拆两行（按键名不截断）
if hint_rows == 1:
    put(fit_line(hint, W - 2 * MARGIN), MARGIN, hint_top, DIM)
else:
    put("A:确定" if CJK else "A:OK", MARGIN, hint_top, DIM)
    put("B:返回" if CJK else "B:Back", MARGIN, hint_top + row_h, DIM)

# 6. 自检：串口必须出现 FONT-OK 与 LAYOUT-OK
check_glyphs(title)
check_glyphs(status)
check_glyphs(detail)
check_layout()

while True:
    M5.update()
    time.sleep_ms(50)
