# Visual System

UIFlow2 的设计系统应足够小，能直接变成 MicroPython 常量和布局计算。不要生成 Web token 大全。

## 先定设计概念

先写一句“这一屏回答什么问题”（见 [aesthetics.md](aesthetics.md) 第 1 节），每个视觉决定都服务这个答案。
风格不能覆盖设备 profile，也不能为了“有设计感”引入未支持的控件或效果。

## 最小 Token 集

默认使用 [aesthetics.md](aesthetics.md) 的仪器风 token，代码里用命名常量表达这些角色：

```python
BG, INK, DIM, FAINT, RULE = 0x0F0F0E, 0xF2EFE8, 0x8A867E, 0x4A4843, 0x2A2926
SIGNAL, ALERT = 0xFF5B1F, 0xF0443A
```

浅色版本、每个 token 的用途和字阶表见 aesthetics.md，实现见
[examples/theme-kit.py](examples/theme-kit.py)。用户指定品牌色时只替换 `SIGNAL`。

- 一屏只有一个信号色，且每屏最多出现在一处；告警色只表达告警，不当装饰色。正常状态不需要绿色。
- 文本各级（INK / DIM / FAINT）要在真实面板亮度下可读。
- 颜色不是唯一信号：离线状态同时显示文字，选中状态同时改变亮度或加竖条。

## 间距与网格

- 短边不大于 135 px：4 px 基础单位，常用 4/8/12/16。
- 240 到 320 px：6 或 8 px 基础单位，常用 8/12/16/24。
- 更大触摸屏：8 px 基础单位，按内容密度扩展到 16/24/32。
- 同级元素使用同样间距；关联元素的间距小于不同分组之间的间距。
- 分组用留白和 1 px 发丝线；默认不画卡片、阴影和渐变（见 aesthetics.md 规则 4）。

## 页面与控件协调

页面背景不会自动修正所有子控件。当前 m5ui 源码中部分控件默认白色、浅灰或蓝色，
深色或品牌化页面必须主动检查。

1. 先确定 page 和主要表面背景，再创建可见控件。
2. 从具体控件文档和源码确认构造默认值、可用 part/state 和样式方法。
3. 显式协调 visible default、pressed、checked、selected、focused 和 disabled；
   不假设修改 `lv.PART.MAIN` 会自动覆盖 indicator、knob、items、ticks 或列表子项。
4. `M5Label`、`M5Button`、`M5Checkbox`、`M5List`、`M5Chart`、
   `M5Canvas`、`M5Arc`、`M5Scale` 和 `M5Spinner` 是默认背景/颜色重点检查对象。
5. overlay 型控件应与父背景融合；只有当前文档/源码确认对应 part 与透明度 API 后
   才设置透明背景，不能照搬其他 LVGL 版本。

默认样式恰好符合设计时可以保留，但必须是经过检查的选择，而不是遗漏。

## 字体与文本

字体能力见 [m5ui overview](../../uiflow2-coder/docs/m5ui/_overview.md)。

- 一屏只用三级字号：读数、数值、标签（字号表见 aesthetics.md 第 4 节）。
- m5ui 的拉丁文字使用 `lv.font_montserrat_*`；m5ui 的 CJK 文字分别使用
  `lv.AlibabaPuHuiTi_CN24`、`lv.AlibabaSans_JP24`、`lv.AlibabaSans_KR24`。
- `M5.Lcd` 和 `M5.Widgets` 使用 `M5.Lcd.FONTS`，对应 CJK 名称是
  `AlibabaPuHuiTiCN24`、`AlibabaSansJA24`、`AlibabaSansKR24`。LVGL 与
  `M5.Lcd.FONTS` 的对象名和类型不同，不能互换。
- 先查目标控制器文档；文档未说明时，用 `hasattr()` 检查完整且精确的字体名，
  例如 `hasattr(lv, "AlibabaPuHuiTi_CN24")`，并提供已确认存在的字体回退。
- 数字与单位分层：单位用标签字号，跟在数字右上方；先测量数字宽度再定位单位。
- 优先用 `lv.text_get_size()` 或 `M5.Lcd.textWidth()` 测量真实字体；只有设计阶段
  无法运行目标 API 时才用保守估算，并为 padding、图标和单位留额外空间。
- 字形覆盖是硬边界：`AlibabaPuHuiTiCN24` 只有 ASCII + 常用汉字，**没有中文标点、
  全角符号、箭头和几何图形**；所有用户文案先过 `safe()` 半角化，符号用图元画。
  覆盖表、各板可用性和缺字判据见
  [display-profiles.md](display-profiles.md) 的“字体与字形覆盖”一节，实现见
  [examples/cjk-text.py](examples/cjk-text.py) 和
  [examples/font-coverage-check.py](examples/font-coverage-check.py)。
- 中文只有 24 px 一档（CN 字体），不要用中文字号做层级；层级用明度、位置、留白，
  数字/英文可用 Montserrat 的 12/14/16/18/24/40/44/48 档位，但要单独测量。
- CJK 字体按固件编译，不是每块板都有（实测 StickC Plus 缺失）；用
  `getattr(M5.Lcd.FONTS, "AlibabaPuHuiTiCN24", None)` 探测，缺失时改用英文并在交付说明中讲清楚。
- 动态文本区域用最长合理值、负数、小数、错误提示和离线文案验算。超出时优先
  扩宽、增高、缩短文案或重排，再考虑换行/省略/滚动；不要动态缩放整个页面。
- 多语言页面逐种语言检查文字宽度、glyph 覆盖和语言切换控件。语言名应使用当前
  页面字体能覆盖的脚本；无法确认覆盖时不要用缩写掩盖缺字。

## 形状、图标与层级

- 图标优先由圆、线、弧、矩形和三角形组合，或使用已验证的本地 PNG/JPG/BMP。
- 不用 emoji 作为图标；字形覆盖、彩色渲染和基线在嵌入式字体中都不可靠。
- 图片按目标控件像素尺寸准备并保持比例；小图标优先透明背景，避免加载大图后再
  缩成很小的控件浪费 RAM。格式、路径和缩放必须查当前 `M5Image` 或 display 文档。
- 图片不能成为状态或操作含义的唯一来源；同时提供文字、形状、边框或状态色。
- 操作区和数据列必须对齐；坐标变化应有意图，不能像随机坐标。
- 需要装饰时用刻度、量程和编号，保持低对比，不与读数争夺注意力。

## 控件状态

每个交互控件至少规划：

- normal：可操作但不抢夺主信息焦点。
- pressed/focused：颜色、亮度、边框或轻微位移立即反馈；尺寸不引发布局移动。
- disabled：降低对比并保留形状，同时说明为什么不可用。
- selected：与 normal 有稳定且持续的区别。

页面至少规划：

- loading：显示正在进行的动作；LCD 可用有限动画，EPD 使用静态进度文字。
- empty：说明当前无数据，并给出可执行的下一步。
  传感器读数全零、越界、未校准或超时同样按 empty/stale 处理：写明原因和下一步，不得把 0.0 当有效读数显示。
- error/offline：保留最后有效数据时明确标注 stale/offline；不要把整个页面只染成红色。
- success：短暂确认后回到稳定状态，避免无限循环庆祝动画。
