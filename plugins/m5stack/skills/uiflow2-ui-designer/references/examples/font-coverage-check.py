# 字形覆盖自检：交付前确认要画的每个字在当前字体里真的有字形（缺字会画成方框）
# 核心判据：非 ASCII 字符的 textWidth 等于该字体 PUA fallback 宽度 => 该字缺失。
import time
import M5
from M5 import *

M5.begin()
W, H = M5.Lcd.width(), M5.Lcd.height()
F = M5.Lcd.FONTS


def glyph_ok(font, s):
    """返回 (ok, missing)；missing 是形如 U+FF0C 的列表。"""
    M5.Lcd.setFont(font)
    fallback = M5.Lcd.textWidth("\ue000")
    missing = []
    for ch in s:
        if ord(ch) > 127 and M5.Lcd.textWidth(ch) == fallback:
            missing.append("U+%04X" % ord(ch))
    return not missing, missing


CN = getattr(F, "AlibabaPuHuiTiCN24", None)
JA = getattr(F, "AlibabaSansJA24", None)
print("FONT-LIST",
      "CN" if CN else "no-CN",
      "JA" if JA else "no-JA",
      "LATIN=Montserrat14")

# 交付前把“真正会画到屏幕上的字符串”全过一遍；缺字就改文案或换字体，不能带着交付
CASES = [
    ("CN", CN, "设置 网络已连接 温度 23.5C"),
    ("CN", CN, "“引号”「括号」，全角标点！"),        # 预期命中 FONT-MISSING，必须先 safe() 再画
    ("LATIN", F.Montserrat14, "SETTINGS 23.5 C"),
]
for name, font, text in CASES:
    if font is None:
        print("SKIP", name, "(font missing)")
        continue
    ok, missing = glyph_ok(font, text)
    if ok:
        print("FONT-OK", name)
    else:
        print("FONT-MISSING", name, " ".join(missing), "-> 转半角/换字体")

# 把结论上屏，同时保留 ASCII 兜底
M5.Lcd.fillScreen(0x000000)
M5.Lcd.setTextColor(0xFFFFFF, 0x000000)
M5.Lcd.setFont(F.Montserrat14)
M5.Lcd.drawString("FONT CHECK", 4, 4)
M5.Lcd.drawString("see serial", 4, 4 + M5.Lcd.fontHeight() + 2)
if CN:
    M5.Lcd.setFont(CN)
    M5.Lcd.drawString("中文可显示", 4, 4 + 2 * (M5.Lcd.fontHeight() + 2))
print("FONT-DONE")

while True:
    M5.update()
    time.sleep_ms(50)
