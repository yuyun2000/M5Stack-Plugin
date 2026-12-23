# 文字布局参考（小屏居中 / 对齐 / 长文本）

按需加载：只有需要在 135x240、320x240 等小屏上居中、对齐或显示可能超宽的文字时读本文件。基础 API 以 `docs/hardware/display.md` 为准。

## 规则

1. **先量宽再定位**：`w = M5.Lcd.textWidth(text)`，水平居中用 `x = (M5.Lcd.width() - w) // 2`；不要按字符数估算（中英文数字字宽不同）。
2. **超宽处理顺序**：截断加省略号 → 换行 → 缩小字号（换字号后必须重新量宽）。
3. **纵向边界**：`y + M5.Lcd.fontHeight() <= M5.Lcd.height()`；状态行/提示行先按屏高预留位置，不要把 y 写成大于屏高的常量。
4. **旋转之后取实际宽高**：`setRotation()` 会互换宽高，布局常量要在设置 rotation 之后用 `width()/height()` 计算。
5. 颜色用 `setTextColor(fg, bg)`，字体用 `setFont(font)`；`drawString(text, x, y)` 第 4 参不是颜色（可省，按当前字体绘制）。

## 可抄骨架

```python
import M5
from M5 import *

W = 0
H = 0


def init_display(rotation=2):
    global W, H
    M5.begin()
    M5.Lcd.setRotation(rotation)
    W = M5.Lcd.width()
    H = M5.Lcd.height()


def fit_text(text, max_w, font=None):
    """把 text 截断进 max_w，超宽时以 ... 结尾。"""
    if font is not None:
        M5.Lcd.setFont(font)
    if M5.Lcd.textWidth(text) <= max_w:
        return text
    ell = "..."
    ell_w = M5.Lcd.textWidth(ell)
    out = ""
    for ch in text:
        if M5.Lcd.textWidth(out + ch) + ell_w > max_w:
            break
        out += ch
    return out + ell if out else ell


def draw_center(text, y, color=0xFFFFFF, bg=0x000000, max_w=None):
    M5.Lcd.setTextColor(color, bg)
    limit = W if max_w is None else max_w
    shown = fit_text(text, limit)
    x = (W - M5.Lcd.textWidth(shown)) // 2
    if x < 0:
        x = 0
    M5.Lcd.drawString(shown, x, y)


def draw_status_line(text, color=0xFFFFFF, bg=0x000000):
    """状态行固定在最后一行，不越界。"""
    fh = M5.Lcd.fontHeight()
    draw_center(text, H - fh - 2, color, bg)
```

## 屏幕尺寸参考（rotation=2 后按实际 `width()/height()` 取）

| 设备 | 可用宽 x 高 | 标题字号建议 | 状态行字号建议 |
|---|---|---|---|
| StickS3 | 135 x 240 | Montserrat18 | Montserrat12 |
| Core2 / CoreS3 | 320 x 240 | Montserrat24 | Montserrat14 |
| StamPLC | 135 x 240 | Montserrat18 | Montserrat12 |

## 交付前自检

- 20+ 字符长文本不越界，必要时以 `...` 截断；
- 屏幕旋转 180° 后文字仍居中、状态行仍在屏内；
- 状态行与正文不重叠，固定 y 的常量换算自 `H`，不是写死的 160/200。
