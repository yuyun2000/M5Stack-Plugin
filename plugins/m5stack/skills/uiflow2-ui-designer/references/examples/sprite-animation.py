# 游戏 / 动画：静态界面直绘一次，只擦写动的小矩形；场地尺寸由读回的 W/H 推导（竖屏、横屏都成立）
import time
import M5
from M5 import *

M5.begin()
W, H = M5.Lcd.width(), M5.Lcd.height()      # 不调用 setRotation；竖屏就做纵向玩法，横屏就做横向玩法
S = min(W, H)
MARGIN = 4 if S <= 135 else 8
BG, FG, ACC, WARN = 0x05070D, 0xFFFFFF, 0x4FC3F7, 0xFFB74D
FONT = M5.Lcd.FONTS.Montserrat12 if S <= 135 else M5.Lcd.FONTS.Montserrat18
M5.Lcd.setFont(FONT)
HUD_H = M5.Lcd.fontHeight() + MARGIN         # 顶部 HUD 高度来自字体
SCORE_W = M5.Lcd.textWidth("0000")           # 分数区域按最长合理值预留宽度
FIELD = (MARGIN, HUD_H, W - 2 * MARGIN, H - HUD_H - MARGIN)   # 场地矩形 x, y, w, h
SPR = max(8, S // 10)                        # 精灵边长随屏幕缩放
FRAME_MS = 33                                # 约 30 FPS；用 ticks 控帧，不用长 sleep 阻塞 M5.update()

# 1. 静态部分只画一次：背景、HUD 标题、场地边框 —— 首帧直绘，不依赖 Canvas
M5.Lcd.fillScreen(BG)
M5.Lcd.setTextColor(FG, BG)
M5.Lcd.drawString("SCORE", MARGIN, MARGIN // 2)
M5.Lcd.drawRect(FIELD[0] - 1, FIELD[1] - 1, FIELD[2] + 2, FIELD[3] + 2, ACC)
print("first-frame drawn", W, H)

# 2. 动态部分：先画新位置、再擦旧位置露出的窄条（竖屏沿纵向移动，横屏沿横向移动）
vertical = H > W
pos = 0
step = max(2, S // 40)
score = 0
shown_score = -1
last = time.ticks_ms()
while True:
    M5.update()
    now = time.ticks_ms()
    if time.ticks_diff(now, last) < FRAME_MS:
        time.sleep_ms(1)
        continue
    last = now
    fx, fy, fw, fh = FIELD
    span = (fh if vertical else fw) - SPR
    old = pos
    pos += step
    if pos >= span or pos <= 0:
        pos = max(0, min(span, pos))                 # 夹回场地内，不画到边框外
        step = -step
        score += 1
    ox, oy = (fx + (fw - SPR) // 2, fy + old) if vertical else (fx + old, fy + (fh - SPR) // 2)
    nx, ny = (fx + (fw - SPR) // 2, fy + pos) if vertical else (fx + pos, fy + (fh - SPR) // 2)
    M5.Lcd.fillRect(nx, ny, SPR, SPR, WARN)          # 先画新位置：精灵始终完整可见，截图不会拍到“已擦未画”
    if vertical and ny != oy:                        # 再只擦旧位置露出来的那一条（步长 < 精灵边长）
        M5.Lcd.fillRect(ox, oy if ny > oy else ny + SPR, SPR, abs(ny - oy), BG)
    elif not vertical and nx != ox:
        M5.Lcd.fillRect(ox if nx > ox else nx + SPR, oy, abs(nx - ox), SPR, BG)
    if score != shown_score:                         # HUD 数字变了才重绘，并只擦数字所在区域
        label = str(score)
        M5.Lcd.setFont(FONT)
        M5.Lcd.fillRect(W - MARGIN - SCORE_W, 0, SCORE_W + MARGIN, HUD_H, BG)
        M5.Lcd.setTextColor(FG, BG)
        M5.Lcd.drawString(label, W - MARGIN - M5.Lcd.textWidth(label), MARGIN // 2)
        shown_score = score
