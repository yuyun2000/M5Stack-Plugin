# 首帧骨架：先直绘一帧可读首屏 -> 再分阶段初始化（每阶段有超时）-> 失败时屏上写原因和下一步
import time
import M5
from M5 import *

M5.begin()
W, H = M5.Lcd.width(), M5.Lcd.height()      # 不调用 setRotation；布局只用读回值
MARGIN = 4 if min(W, H) <= 135 else 8
BG, FG, DIM, OK, ERR = 0x101820, 0xFFFFFF, 0x8FA3BF, 0x38D179, 0xFF6B6B
FONT = M5.Lcd.FONTS.Montserrat14
M5.Lcd.setFont(FONT)
LINE_H = M5.Lcd.fontHeight()
STATUS_Y = MARGIN + LINE_H * 2


def show_status(line1, line2="", color=FG):
    """状态区两行：第一行原因/进度，第二行下一步。只擦这一块，不整屏 fillScreen。
    每行文案要短（在 W - 2*MARGIN 内）；更长的说明改用 layout-prelude.py 的 fit_block 换行。"""
    M5.Lcd.setFont(FONT)
    M5.Lcd.fillRect(0, STATUS_Y, W, LINE_H * 2 + 2, BG)
    M5.Lcd.setTextColor(color, BG)
    M5.Lcd.drawString(line1, MARGIN, STATUS_Y)
    if line2:
        M5.Lcd.drawString(line2, MARGIN, STATUS_Y + LINE_H)


# 1. 首帧：背景 + 标题 + 主状态，必须有可读文字（只填背景色不算首帧），且早于下面任何初始化
M5.Lcd.fillScreen(BG)
M5.Lcd.setTextColor(FG, BG)
M5.Lcd.drawString("My App", MARGIN, MARGIN)
show_status("Starting...", "", DIM)
print("first-frame drawn")


# 2. 阻塞或可能失败的初始化全部放在首帧之后：WiFi / BLE / 扬声器 Speaker.begin / IMU 校准 / 舵机 / I2C 单元 / 文件 / 其余页面
#    每个阶段一个函数：返回 True=完成，False=还没好（下一轮再来），抛异常=失败。
def init_wifi():
    return True        # 例：wlan.active(True); return wlan.isconnected()


def init_unit():
    return True        # 例：探测 I2C 单元，缺失时抛 OSError


STAGES = (("WiFi", init_wifi), ("Unit", init_unit))
TIMEOUT_MS = 8000
stage = 0
stage_t0 = time.ticks_ms()
ready = False
show_status("Init %s..." % STAGES[0][0], "", DIM)

while True:
    M5.update()                                    # 事件循环必须持续运行
    if not ready:
        name, step = STAGES[stage]
        try:
            done = step()
        except Exception as e:
            print("init error", name, e)
            show_status("%s failed" % name, "Check connection", ERR)   # 原因 + 下一步，各出现一次
            ready = True
            continue
        if done:
            stage += 1
            stage_t0 = time.ticks_ms()
            if stage == len(STAGES):
                show_status("Ready", "", OK)
                print("init done")
                ready = True
            else:
                show_status("Init %s..." % STAGES[stage][0], "", DIM)
        elif time.ticks_diff(time.ticks_ms(), stage_t0) > TIMEOUT_MS:
            show_status("%s timeout" % name, "Retry later", ERR)
            ready = True
    time.sleep_ms(20)
