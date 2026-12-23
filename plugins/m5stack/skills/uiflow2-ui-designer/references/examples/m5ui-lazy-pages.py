# m5ui 多页骨架：能力探测 -> 首屏先 screen_load -> 其余页首次进入时才创建；布局全部来自读回的 W/H
import time
import M5
from M5 import *

M5.begin()
W, H = M5.Lcd.width(), M5.Lcd.height()      # 在 m5ui.init() 之前读回；不调用 setRotation
MARGIN = 4 if min(W, H) <= 135 else 8
BG, FG, ACC = 0x101820, 0xFFFFFF, 0x2196F3

try:
    import lvgl as lv
    import m5ui
    HAS_M5UI = hasattr(m5ui, "M5Page") and hasattr(m5ui, "M5Button") and hasattr(m5ui, "M5Label")
except (ImportError, AttributeError):
    HAS_M5UI = False

home = detail = None


def add_label(page, text, y, w):
    lab = m5ui.M5Label(text, x=MARGIN, y=y, text_c=FG, bg_c=BG, bg_opa=0,
                       font=lv.font_montserrat_14, parent=page)
    lab.set_long_mode(lv.label.LONG_MODE.WRAP)   # 固定宽度 + 自动换行，不会被右边界截断
    lab.set_width(w)
    return lab


def add_button(page, text, cb):
    bw, bh = (W - 2 * MARGIN) // 2, max(32, H // 6)
    btn = m5ui.M5Button(text=text, x=(W - bw) // 2, y=H - MARGIN - bh, bg_c=ACC, text_c=FG,
                        font=lv.font_montserrat_14, parent=page)
    btn.set_size(bw, bh)
    btn.add_event_cb(cb, lv.EVENT.ALL, None)


def on_next(event_struct):
    global detail
    if event_struct.code != lv.EVENT.CLICKED:
        return
    if detail is None:                           # 第二页首次进入才创建（TextArea/Keyboard 等重控件同理）
        detail = m5ui.M5Page(bg_c=BG)
        add_label(detail, "Detail page: built on first visit, not in setup().", MARGIN, W - 2 * MARGIN)
        add_button(detail, "Back", on_back)
    detail.screen_load()


def on_back(event_struct):
    if event_struct.code == lv.EVENT.CLICKED:
        home.screen_load()


if HAS_M5UI:
    m5ui.init()
    home = m5ui.M5Page(bg_c=BG)
    add_label(home, "Home: only the first screen is built before screen_load().", MARGIN, W - 2 * MARGIN)
    add_button(home, "Next", on_next)
    home.screen_load()                           # 首屏上屏之后，才允许做网络/传感器/其余页面初始化
    print("m5ui first screen loaded", W, H)
else:
    # 降级：直绘一帧可读首屏，并在回答里说明损失（没有语义控件与触摸状态）
    M5.Lcd.fillScreen(BG)
    M5.Lcd.setFont(M5.Lcd.FONTS.Montserrat14)
    M5.Lcd.setTextColor(FG, BG)
    M5.Lcd.drawString("Home (m5ui unavailable)", MARGIN, MARGIN)
    print("m5ui missing, fallback drawn", W, H)

while True:
    M5.update()                                  # 必须持续执行；回调里只更新轻量状态
    time.sleep_ms(20)
