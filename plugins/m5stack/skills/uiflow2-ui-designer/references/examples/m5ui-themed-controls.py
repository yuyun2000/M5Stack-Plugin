# 仪器风 m5ui 控制页（Core2 / CoreS3 / StackChan / Tab5 等矩形 m5ui 设备）
# 焦点：每行 = 字距大写标签 + 控件，行间只有发丝线；没有卡片、没有阴影。
# 颜色：开关"开"、滑条已选段是唯一的 SIGNAL；按钮是墨色描边、按下才填满（不是第二个彩色块）。
# 每个控件的每个可见 part/state 都显式设置，去掉默认蓝、默认白和意外滚动条。
import time
import M5
from M5 import *
import lvgl as lv
import m5ui

M5.begin()
W, H = M5.Lcd.width(), M5.Lcd.height()      # 在 m5ui.init() 之前读回；不调用 setRotation
S = min(W, H)
BG, INK, DIM, FAINT, RULE, SIGNAL = 0x0F0F0E, 0xF2EFE8, 0x8A867E, 0x4A4843, 0x2A2926, 0xFF5B1F
TRACK_C = 0x24231F                           # 开关/滑条的"关"轨道：比 RULE 略亮的中性色
U = 6 if S <= 240 else 8
M = U * 2
F_LABEL, F_VALUE = lv.font_montserrat_12, lv.font_montserrat_18
if S > 240:
    F_LABEL, F_VALUE = lv.font_montserrat_14, lv.font_montserrat_24


SPACE = 2                                    # 字距大写标签的字间距


def text_size(s, font, space=0):
    size = lv.point_t()
    lv.text_get_size(size, s, font, space, 0, lv.COORD.MAX, lv.TEXT_FLAG.NONE)
    return size.x, size.y


def label(s, x, y, font, color, parent, spacing=0):
    lab = m5ui.M5Label(s, x=x, y=y, text_c=color, bg_c=BG, bg_opa=0, font=font, parent=parent)
    if spacing:
        lab.set_style_text_letter_space(spacing, lv.PART.MAIN)   # 字距大写标签
    return lab


def hairline(x, y, w, h, parent):
    """1px 发丝线（w 或 h 为 1）：raw lv.obj，去掉边框/圆角/滚动。"""
    ln = lv.obj(parent)
    ln.set_pos(x, y)
    ln.set_size(w, h)
    ln.set_style_bg_color(lv.color_hex(RULE), lv.PART.MAIN)
    ln.set_style_bg_opa(lv.OPA.COVER, lv.PART.MAIN)
    ln.set_style_border_width(0, lv.PART.MAIN)
    ln.set_style_radius(0, lv.PART.MAIN)
    ln.remove_flag(lv.obj.FLAG.SCROLLABLE)


def style_switch(sw):
    sw.set_bg_color(lv.color_hex(TRACK_C), 255, lv.PART.MAIN | lv.STATE.DEFAULT)
    sw.set_bg_color(lv.color_hex(SIGNAL), 255, lv.PART.INDICATOR | lv.STATE.CHECKED)
    sw.set_bg_color(lv.color_hex(DIM), 255, lv.PART.KNOB | lv.STATE.DEFAULT)
    sw.set_bg_color(lv.color_hex(INK), 255, lv.PART.KNOB | lv.STATE.CHECKED)


def style_slider(sl):
    sl.set_bg_color(lv.color_hex(TRACK_C), 255, lv.PART.MAIN | lv.STATE.DEFAULT)
    sl.set_bg_color(lv.color_hex(SIGNAL), 255, lv.PART.INDICATOR | lv.STATE.DEFAULT)
    sl.set_bg_color(lv.color_hex(INK), 255, lv.PART.KNOB | lv.STATE.DEFAULT)
    sl.set_bg_color(lv.color_hex(INK), 255, lv.PART.KNOB | lv.STATE.PRESSED)


def style_ghost(btn):
    """描边按钮：平时透明 + 1px 墨色边框，按下时墨色填满、文字反色。尺寸不变。"""
    btn.set_bg_color(lv.color_hex(BG), 0, lv.PART.MAIN | lv.STATE.DEFAULT)
    btn.set_bg_color(lv.color_hex(INK), 255, lv.PART.MAIN | lv.STATE.PRESSED)
    btn.set_text_color(lv.color_hex(INK), 255, lv.PART.MAIN | lv.STATE.DEFAULT)
    btn.set_text_color(lv.color_hex(BG), 255, lv.PART.MAIN | lv.STATE.PRESSED)
    btn.set_style_border_color(lv.color_hex(INK), lv.PART.MAIN | lv.STATE.DEFAULT)
    btn.set_style_border_width(1, lv.PART.MAIN | lv.STATE.DEFAULT)
    btn.set_style_radius(U, lv.PART.MAIN | lv.STATE.DEFAULT)
    btn.set_style_shadow_width(0, lv.PART.MAIN | lv.STATE.DEFAULT)
    btn.set_style_text_letter_space(SPACE, lv.PART.MAIN | lv.STATE.DEFAULT)


state = {"light": True, "fan": False, "level": 60}
status_lab = level_lab = None


def on_switch(key):
    def handler(event_struct):
        if event_struct.code == lv.EVENT.VALUE_CHANGED:
            state[key] = event_struct.get_target_obj().has_state(lv.STATE.CHECKED)
            status_lab.set_text("%s %s" % (key.upper(), "ON" if state[key] else "OFF"))
    return handler


def on_level(event_struct):
    if event_struct.code == lv.EVENT.VALUE_CHANGED:
        state["level"] = event_struct.get_target_obj().get_value()
        level_lab.set_text(str(state["level"]))


def on_save(event_struct):
    if event_struct.code == lv.EVENT.CLICKED:
        status_lab.set_text("SAVED")


m5ui.init()
page = m5ui.M5Page(bg_c=BG)
page.remove_flag(lv.obj.FLAG.SCROLLABLE)            # 普通页面不滚动

# 1. 页眉：页面名（左）+ 最近一次操作反馈（右，按最长文案预留宽度并右对齐，文案变化时不跳）
LH = text_size("A", F_LABEL)[1]
label("LIVING ROOM", M, M, F_LABEL, DIM, page, SPACE)
STATUS_W = text_size("LIGHT OFF", F_LABEL, SPACE)[0]
status_lab = label("LIGHT ON", W - M - STATUS_W, M, F_LABEL, FAINT, page, SPACE)
status_lab.set_width(STATUS_W)
status_lab.set_style_text_align(lv.TEXT_ALIGN.RIGHT, lv.PART.MAIN)
HDR_Y = M + LH + U
hairline(M, HDR_Y, W - 2 * M, 1, page)

# 2. 主角：亮度读数。数字在固定宽度框里右对齐，单位位置不随数值跳动（仪表的做法）
F_HERO = lv.font_montserrat_48 if hasattr(lv, "font_montserrat_48") else lv.font_montserrat_24
y = HDR_Y + U * 2
label("BRIGHTNESS", M, y, F_LABEL, DIM, page, SPACE)
y += LH
HW, HH = text_size("100", F_HERO)
level_lab = label(str(state["level"]), M, y, F_HERO, INK, page)
level_lab.set_width(HW)
level_lab.set_style_text_align(lv.TEXT_ALIGN.RIGHT, lv.PART.MAIN)
label("%", M + HW + U, y + HH // 5, F_LABEL, DIM, page, SPACE)
y += HH + U

# 3. 滑条：轨道中性、已选段 SIGNAL；左右各让出半个圆钮，圆钮不会被页面边缘裁掉
KNOB = U * 2
SL_H = max(4, U - 2)
sl = m5ui.M5Slider(x=M + KNOB // 2, y=y + (KNOB - SL_H) // 2, w=W - 2 * M - KNOB, h=SL_H,
                   min_value=0, max_value=100, value=state["level"], bg_c=TRACK_C, color=SIGNAL, parent=page)
style_slider(sl)
sl.add_event_cb(on_level, lv.EVENT.ALL, None)
y += KNOB + U
hairline(M, y, W - 2 * M, 1, page)

# 4. 两个开关并排成一行，中间一条竖发丝线；按钮贴底
BTN_H = max(40, H // 6)
BTN_Y = H - M - BTN_H
row_y = y + 1
ROW_H = BTN_Y - U - row_y
SW_H = max(20, min(28, ROW_H - U * 2))
SW_W = SW_H * 5 // 3
COL_W = (W - 2 * M - U * 2) // 2
hairline(M + COL_W + U, row_y + U, 1, ROW_H - U * 2, page)
for i, (name, key) in enumerate((("CEILING", "light"), ("FAN", "fan"))):
    cx = M + i * (COL_W + U * 2)
    label(name, cx + (U if i else 0), row_y + (ROW_H - LH) // 2, F_LABEL, DIM, page, SPACE)
    sw = m5ui.M5Switch(x=cx + COL_W - SW_W, y=row_y + (ROW_H - SW_H) // 2, w=SW_W, h=SW_H,
                       bg_c=TRACK_C, bg_c_checked=SIGNAL, circle_c=INK, parent=page)
    style_switch(sw)
    if state[key]:
        sw.add_state(lv.STATE.CHECKED)
    sw.add_event_cb(on_switch(key), lv.EVENT.ALL, None)

F_BTN = lv.font_montserrat_14 if S <= 240 else lv.font_montserrat_18
btn = m5ui.M5Button(text="SAVE SCENE", x=M, y=BTN_Y, w=W - 2 * M, h=BTN_H,
                    bg_c=BG, text_c=INK, font=F_BTN, parent=page)
style_ghost(btn)
btn.add_event_cb(on_save, lv.EVENT.ALL, None)

page.screen_load()
print("M5UI-INSTRUMENT", W, H, "row", ROW_H, "switch", SW_W, SW_H)

while True:
    M5.update()
    time.sleep_ms(20)
