# Display Profiles

先按能力分流，再设计画面。不要维护容易过期的“产品名到分辨率”硬编码大全；目标板卡文档和运行时查询是事实源。

## 能力探测

调用 `M5.begin()` 后立即读取尺寸；只有用户明确要求改方向时才设置旋转，并在设置后重新读取最终尺寸。EPD 能力以目标 display
对象上的 `isEPD()`（当前官方 display 文档示例写作 `Display.isEPD()`）和板卡文档为准。

```python
width = M5.Lcd.width()
height = M5.Lcd.height()
is_epd = M5.Lcd.isEPD()
short_side = min(width, height)
```

同时确认：

- 屏幕是矩形还是圆形；相同宽高不能证明是圆屏。
- 是否支持触摸、按键、旋钮或键盘，交互方案不能只看显示能力。
- 目标固件是否支持 m5ui。当前支持范围见 [m5ui overview](../../uiflow2-coder/docs/m5ui/_overview.md)。
- 是否有 PSRAM，以及全屏 buffer 的内存成本。8 bpp 约为 `width * height` 字节，RGB565 约为两倍；双缓冲再乘二，并预留 Python、LVGL 和业务数据空间。

## 常规彩色 LCD

适用于 240 x 135、320 x 240 及更大矩形彩屏。

- 先留统一外边距，再分配标题、主指标、辅助信息和操作区。不要让每块区域同样醒目。
- 320 x 240 触摸界面可从 40 x 40 px 的最小点击区域起步；大屏按比例增大。文字按钮的宽度还要容纳最长标签。
- 新的多控件或多页触摸应用优先 m5ui；高频自定义绘制先选同一 LVGL 页上的
  `m5ui.M5Canvas`，只有 m5ui 不可用时才选 M5GFX Canvas。
- 背景与表面至少有明度差，主色只用于焦点和可操作状态。
- 仪表盘通常不需要高帧率；数值变化时更新局部控件或 Canvas 区域。

## 紧凑竖屏或横屏

短边不大于约 135 px 时，信息密度和稳定布局优先。

- 使用 4 px 基础间距，常用间距为 4/8/12/16；避免多层容器和宽阴影。
- 每屏保留一个主指标或一个主操作，辅助信息压缩成一到两行。
- 按钮高度通常从 36 px 起步；若空间不足，减少按钮数量而不是继续缩小。
- 依赖 `textWidth()`、`fontHeight()` 或 LVGL 文本测量定位单位、数值和右对齐文本。
- 动画优先使用 8 bpp Canvas、局部区域或低复杂度图元，先估算内存再创建全屏 buffer。

## 圆屏

圆屏的方形 framebuffer 四角通常不可见或不适合放置信息。

- 将主数值、状态和核心操作放在中央约 70% 到 78% 直径范围内；边缘用于刻度、进度弧和非关键装饰。
- 用径向层级：外圈状态或刻度，中圈上下文，中心主值。不要把矩形卡片网格硬塞进圆形边界。
- 长文本沿水平中心区排布，必须用真实字体测量；四角不得放按钮、错误提示或电量等关键信息。
- 旋钮和触摸交互要显示当前焦点；圆周运动应映射到角度或弧线，而不是无反馈地修改数字。
- 使用屏幕轮廓遮罩或实机画面检查裁切，代码坐标合法不代表肉眼可见。
- 文字宽度受“该高度处的弦长”限制：越靠近上下边缘，可用水平宽度越小。示例见 [round-screen.py](examples/round-screen.py)。

## 电子纸

EPD 是状态变化驱动的静态信息界面，不是低帧率 LCD。

- 采用高对比、少颜色、清晰分区和稳定版式；不用淡入、脉冲、粒子或持续进度动画。
- 聚合多项变化后一次刷新，避免循环刷新和无意义的时钟秒级更新。
- `M5.Lcd.isEPD()`、`setEpdMode()` 和支持模式以 [display API](../../uiflow2-coder/docs/hardware/display.md) 为准。
- 页面变化应有明确原因，如用户操作、新数据、分钟级时间变化或状态切换。
- 通过标题、粗细、边框、留白和图标区分状态，不依赖细微灰阶。
- 明确全刷、快速刷新和残影风险；没有实机观察时不得声称残影可接受。
- `setup()` 内不要连续两次全屏刷新：首次渲染后延后一帧或合并刷新；`setEpdMode` 与 `M5.Lcd`/`M5.Display` 不要混用，统一用同一对象。

## 16 x 16 LED Matrix

CoreMatrix 等设备按像素画布设计，不套用 LCD 控件体系。支持事实见 [CoreMatrix controller doc](../../uiflow2-coder/docs/controllers/corematrix.md)。

- 使用 1 px 网格和 2 到 4 个主色；先画轮廓和运动关键帧，再补高光。
- 文字仅限经过验证的短数字或小型字形。普通标签、段落、卡片和阴影没有意义。
- 帧率从 8 到 15 FPS 起步；只有实机确认刷新、功耗和观感允许时再提高。
- 限制同时点亮的高亮像素和总体亮度，避免功耗、发热和过曝影响。
- 动画应有清晰轮廓、少量关键帧和稳定节奏；微小亚像素运动在这里不存在。

## 字体与字形覆盖

字体缺字是“方框字”的唯一常见来源。`textWidth()` 对缺字照样返回宽度，**不能**用它判断有没有字形；先查表，再在运行时用 PUA fallback 宽度自检。

### `M5.Lcd.FONTS` 实际可用的字体

| 字体名 | 覆盖范围 | 缺字表现 |
| --- | --- | --- |
| `Montserrat12/14/16/18/24/40/44/48` | 仅 ASCII 32–127 | 非 ASCII 全部 fallback（宽度 9/16/…/32，按字号） |
| `AlibabaPuHuiTiCN24`（= `EFontCN24`） | ASCII + 6763 个常用汉字 | **没有中文标点、全角符号、箭头、几何图形、货币/温度符号**；缺字宽度 16 |
| `AlibabaSansJA24`（= `EFontJA24`） | ASCII + Latin-1/Greek/Cyrillic + 常用标点/箭头/图形/全角 + 假名 + JIS 汉字 | 缺**简体专用字**（实测 显/设/时/间/般 等 fallback 16），中文正文不要用它 |
| `AlibabaSansKR24`（= `EFontKR24`） | ASCII + 谚文 | 这版固件上非 ASCII 基本 fallback（宽度 15），中文/标点都不要靠它 |

- `Montserrat20/22/30/36` **不存在**；`DejaVu*`、`ASCII7` 只是别名，不是独立字体。
- `M5.Lcd.FONTS` 里没有的属性直接 `AttributeError`，例如 `getattr(M5.Lcd.FONTS, "Montserrat30", None)` 返回 `None`。
- CJK 字体按固件编译，不是每块板都有：**StickC Plus（135x240）三个 CJK 字体都缺失**；CoreS3、Core2、Cardputer-ADV、StickS3、StickC Plus2、AtomS3R、Dial、StopWatch、StamPLC、StackChan、Paper 系列都有。用 `getattr(FONTS, "AlibabaPuHuiTiCN24", None)` 探测，缺失时只能输出 ASCII/英文并在交付说明里讲清楚。
- CN 字体只有 **24 px 一档**（fontHeight≈26），中文无法按字号分级；层级用明度、位置、留白，数字可换 Montserrat 大字号（但要单独成段测量）。

### 字体选择规则

| 文本内容 | 用哪个字体 | 说明 |
| --- | --- | --- |
| 纯 ASCII（含数字、半角标点） | `MontserratXX`（按层级选） | 大数字、标题、英文标签 |
| 含一个及以上中文（或全角字符） | 整段用 `AlibabaPuHuiTiCN24` | 它自带 ASCII，中英混排不再拆字体 |
| 含日文假名 | `AlibabaSansJA24` | 假名和日文汉字；中文简体字可能缺 |
| 含韩文谚文 | `AlibabaSansKR24` | 谚文；中文不要用 |
| 含符号/图标 | 不选字体 | 用圆/线/矩形/三角形图元，或 ASCII 记号 |

### 缺字判据（运行时自检）

```python
M5.Lcd.setFont(font)
fallback = M5.Lcd.textWidth("\ue000")     # PUA 的 fallback 宽度
for ch in text:
    if ord(ch) > 127 and M5.Lcd.textWidth(ch) == fallback:
        print("FONT-MISSING U+%04X" % ord(ch))   # 这个字会画成方框
```

判据是启发式：JA/KR 字体里个别半角字形真实宽度可能恰好等于 fallback，出现告警时改成“查表 + 换 ASCII”更稳妥。完整示例见 [examples/font-coverage-check.py](examples/font-coverage-check.py)、[examples/cjk-text.py](examples/cjk-text.py)。

### 中文标点 → 半角 ASCII 规范化

CN 字体缺下列字形，绘制前必须转换（完整实现见 [examples/cjk-text.py](examples/cjk-text.py)）：

```text
，->,   。->.   ！->!   ？->?   ：->:   ；->;
（）->()  【】->[]  「」『』“”->"  ‘’->'  《》〈〉-><>
…->...  —->-   ·->.   ～->~   、->,
￥¥->CNY   °->空格   ℃->C   ±->+/-   ×->x   ÷->/
→->->   ←-><-   ↑->^   ↓->v   ★●->*   ○->o   ✓->OK   ①->1
全角字母数字：chr(ord(ch) - 0xFEE0)
```

## 旋转与适配

- 旋转必须在布局计算前确定，之后读取 `width()` 和 `height()`。
- 默认保持出厂方向：`M5.begin()` 后读回 `W, H`，不调用 `setRotation`。rotation 编号随固件版本变化（实测同一固件上 `setRotation(0)` 把 StamPLC 的 240x135、CoreS3/StackChan 的 320x240、Cardputer 的 240x135 都变成了竖屏，内容旋转 90° 或被裁掉 1/4）。
- 只有用户明确要求横屏/竖屏，或设备姿态驱动旋转时才改方向：逐个 `setRotation`，读回宽高并打印 `(rotation, w, h)`，选满足要求的那个，改完重新读 `W, H`；方屏/圆屏没有横竖之分，不要循环。示例见 [orientation-fit.py](examples/orientation-fit.py)。
- 模拟器截图是面板的原始朝向：用户明确要求的方向与出厂方向不同时，截图里文字看起来旋转 90° 属于预期，应以读回的宽高和 `ORIENT-OK` 为准；没有这个要求却出现旋转，就是方向错误。
- 出厂竖屏的设备（StickC 系、StickS3 等 135 x 240）按竖屏设计；竖屏上的游戏/列表用纵向布局，不要强转横屏。方屏/圆屏（AtomS3 系 128 x 128、Dial 240 x 240、StopWatch）没有横竖之分。
- 只用读回的 w/h 写坐标，禁止整屏常量；首帧后用 [layout-prelude.py](examples/layout-prelude.py) 的 `check_layout()` 检查内容边界。
- 不按 viewport 缩放字体。为每个显示档案选择实际存在的离散字体，再用网格和留白适配。
- 固定格式部件使用明确宽高；动态文本只改变内容，不应让按钮、仪表或布局跳动。
- 跨分辨率代码使用命名布局常量和少量派生值。若两个屏幕的信息架构明显不同，分别设计 profile，不强行等比缩放。
