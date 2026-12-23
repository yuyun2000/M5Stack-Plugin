# Canvas 上屏验证：先直绘完整可读首屏，再验证 Canvas push 是否真的出现在屏幕上
import time
import M5
from M5 import *

M5.begin()
W, H = M5.Lcd.width(), M5.Lcd.height()      # 不调用 setRotation；Canvas 尺寸和位置都由 W/H 推导
MARGIN = 4 if min(W, H) <= 135 else 8
BG, FG, ACC = 0x101820, 0xFFFFFF, 0x2196F3

# 1. 先直绘首屏：背景 + 标题 + 静态内容。此时不依赖 Canvas，Canvas 不出现也有完整界面
M5.Lcd.fillScreen(BG)
M5.Lcd.setFont(M5.Lcd.FONTS.Montserrat14)
M5.Lcd.setTextColor(FG, BG)
M5.Lcd.drawString("READY", MARGIN, MARGIN)
LINE_H = M5.Lcd.fontHeight()
print("first-frame drawn")

# 2. 验证用 Canvas：独立区域，推一次后不再擦除；截图里能看到 CANVAS OK 才说明 push 能上屏
MW, MH = W - 2 * MARGIN, LINE_H + 8
MY = MARGIN * 2 + LINE_H
marker = M5.Lcd.newCanvas(w=MW, h=MH, bpp=16, psram=False)
marker.fillRect(0, 0, MW, MH, ACC)
marker.setTextColor(FG, ACC)
marker.drawString("CANVAS OK", 4, 4)
marker.push(MARGIN, MY)
print("canvas-check pushed")

# 3. 判据：只有在模拟器截图/相机/实机上真的看到 "CANVAS OK"，才把动画放进 Canvas；
#    否则退回直绘 + 局部擦除（fillRect 只擦动态区域），并把 Canvas 记为“未验证”。
#    串口里的 "pushed" 只证明代码执行过，不证明内容上屏。
USE_CANVAS = False   # 看到 CANVAS OK 后才改为 True

AX, AY = MARGIN, MY + MH + MARGIN                 # 动画区域在标记下方
AW, AH = W - 2 * MARGIN, H - AY - MARGIN
SZ = max(8, min(AW, AH) // 6)                     # 方块边长随区域缩放，x 始终夹在 [0, AW-SZ] 内
anim = M5.Lcd.newCanvas(w=AW, h=AH, bpp=16, psram=False) if USE_CANVAS else None
CYY = AY + (AH - SZ) // 2
x, step = 0, 3
while True:
    M5.update()
    old = x
    x += step
    if x >= AW - SZ or x <= 0:
        x = max(0, min(AW - SZ, x))
        step = -step
    if USE_CANVAS:
        anim.fillRect(0, 0, AW, AH, BG)
        anim.fillRect(x, (AH - SZ) // 2, SZ, SZ, FG)
        anim.push(AX, AY)
    else:
        M5.Lcd.fillRect(AX + x, CYY, SZ, SZ, FG)       # 先画新位置，方块始终完整可见
        if x > old:                                     # 再只擦旧位置露出的窄条
            M5.Lcd.fillRect(AX + old, CYY, x - old, SZ, BG)
        elif x < old:
            M5.Lcd.fillRect(AX + x + SZ, CYY, old - x, SZ, BG)
    time.sleep_ms(33)
