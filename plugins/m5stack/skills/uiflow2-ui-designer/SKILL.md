---
name: uiflow2-ui-designer
description: Design and review UIFlow2 interfaces on M5Stack displays, including dashboards, gauges, animation, round screens, e-paper and LED matrices. Use for any UIFlow2 screen, including games, readers and menus. Check orientation, text fit and the first frame with uiflow2-coder.
---

# UIFlow2 UI Designer

Use the user's language for explanations, and preserve code and API names. Design around the physical display and available input devices.

## Establish constraints

Identify the board, rotated dimensions, display technology and shape, available RAM or PSRAM, touch or physical controls, fonts and longest expected values. Define one primary task and focal point per screen. Explain reasonable assumptions and ask about gaps that would change the API or layout.

Check the adjacent coder skill's [m5ui overview](../uiflow2-coder/docs/m5ui/_overview.md), [display reference](../uiflow2-coder/docs/hardware/display.md) or [Widgets overview](../uiflow2-coder/docs/widgets/_overview.md) before coding. If the skill is missing in a source checkout, consult `docs/source` and `m5stack/libs`. If neither source is available, identify the missing dependency. Verify constructors, fonts and board support before using them.

## Fit the display

Read [layout-prelude.py](references/examples/layout-prelude.py) before writing display code. Use its measurement, wrapping, hint and bounds checks. Read width and height after `M5.begin()` and preserve the default orientation. Derive sizes from those measurements. When explicitly requested, use [orientation-fit.py](references/examples/orientation-fit.py) to select and verify rotation before m5ui initialization.

- Show a complete readable [first frame](references/examples/first-frame.py) before slow initialization. Stage network, BLE, audio, sensors and file access with timeouts. Explain failure and recovery in the [empty state](references/examples/empty-state.py). For m5ui, load the first page immediately and [create other pages on demand](references/examples/m5ui-lazy-pages.py).
- Measure each string in the actual font. Use [long-text fitting](references/examples/fit-long-text.py). Wrap and draw every line, try a smaller font and shorter wording, then ellipsize secondary text only. Keep action hints complete. Align numbers by measured width and leave a 4 px gap on short sides up to 135 px or 8 px on larger displays. Respect [round-screen bounds](references/examples/round-screen.py). Clear a changed region before drawing it once.
- For CJK text, read [text preparation](references/examples/cjk-text.py) and [glyph checks](references/examples/font-coverage-check.py). Probe the appropriate Alibaba font. LCD names include `AlibabaPuHuiTiCN24`, `AlibabaSansJA24` and `AlibabaSansKR24`. Check LVGL equivalents separately. Reserve Montserrat for ASCII. Normalize unsupported punctuation and draw symbols with primitives. If the font is unavailable, use English labels and explain the fallback. Check suspicious glyph widths against the fallback glyph and inspect the rendered text.
- Record text rectangles and check overlaps and bounds at runtime. Inspect the same run for `LAYOUT-OK` and, when relevant, `FONT-OK`. Fix overflow, missing glyphs and exceptions before retesting. Code containing these checks alone provides no evidence of execution.

## Choose a rendering system

Use one rendering system for the same UI elements. A page can combine m5ui controls and an LVGL canvas. Keep Widgets and direct LCD drawing separate from that page.

| Device or task | Implementation |
| --- | --- |
| `lvgl`, `m5ui` and `M5Page` are available and the design needs interaction, lists, charts or multiple pages | Prefer native m5ui controls with the appropriate callbacks. Reserve `M5Label` for read-only text or values. |
| Custom icons, static graphics, a slow gauge or simple animation within m5ui | Use a single `m5ui.M5Canvas`. Batch drawing with `begin_draw()` and `end_draw()`. |
| Continuous animation must hide incomplete frames | Verify raw LVGL APIs and memory before using `lv.canvas` with `lv.draw_buf_create()` and double buffering. `M5Canvas` alone provides no such guarantee. |
| LVGL is unavailable or too costly, and a few labels, images or primitives suffice | Use `M5.Widgets`. Use an M5GFX canvas for animation. Verify input handling separately. |
| Pixel drawing or a target without higher-level support | Use `M5.Lcd` or `M5.Display`. Reuse a canvas from `newCanvas()` and `push()` a completed frame once. |

If a documented m5ui board cannot be probed up front, provide a capability check with a supported device fallback. Draw static content first. [Verify canvas output](references/examples/canvas-check.py) before relying on it for moving regions. Reuse the canvas for multi-primitive frames. For a small moving element see [sprite animation](references/examples/sprite-animation.py).

For code, read the matching section of [API patterns](references/api-patterns.md) and follow the checks in [rendering strategy](references/rendering-strategy.md).

## Design and review

For new and redesigned screens, start with the [instrument style](references/aesthetics.md) unless the user requests a different direction. State the question the screen answers. Give its primary reading the largest type, keep ordinary states neutral and reserve a single accent for the active value. Use an alert color for real warnings. Group content with whitespace, thin rules and a consistent spacing unit. Preserve the main reading and scale before secondary details. Check the final frame against section 7 of the style guide.

Choose the closest starting point from the [theme kit](references/examples/theme-kit.py), [sensor dashboard](references/examples/dashboard-hero.py), [round gauge](references/examples/round-gauge.py), [m5ui controls](references/examples/m5ui-themed-controls.py), [menu](references/examples/menu-list.py) or [loading transition](references/examples/loading-transition.py).


1. For a new design or redesign, choose a [visual direction](references/design-directions.md) and layout. Define background, surfaces, accent, status colors, spacing, radii, borders and font hierarchy using the [visual system](references/visual-system.md). Fit the device and its use. Avoid browser layout assumptions, hover behavior and emoji icons.
2. Measure the longest labels in the actual font. Derive coordinates from dimensions, margins and a grid. Reserve space for dynamic values and choose wrapping, truncation or scrolling deliberately. Check glyph coverage for every language.
3. Define normal, pressed, focused, selected and disabled states. Plan for loading, empty, offline, error and success states. Pair status colors with text or shape. Give every interactive control a callback or a clear disabled state, a stable hit area and visible feedback.
4. Verify backgrounds for each visible LVGL part and state, alignment, overflow and scrolling. Remove accidental white blocks, default styling and scrollbars. Prefer local updates. Draw static content once and reuse buffers. Avoid repeated full-screen clears, widget initialization and allocation in the main loop.
5. Keep `M5.update()` running. Bound the frame rate using `time.ticks_ms()` and `time.ticks_diff()`. Give each animation a trigger, purpose, duration and stopping condition. Check power and memory costs. Avoid continuous animation on e-paper. Use pixel patterns on a 16 × 16 matrix.
6. Inspect the rendered result, correct specific issues and render again. Apply the [visual quality checks](references/visual-quality-gate.md) to new screens, redesigns and requested visual validation. For a local API fix, inspect the affected area. Record visual status as `NOT RUN` or `PARTIAL` when evidence is missing. Report static checks, runtime behavior, simulator screenshots and physical observations separately.

## Reference guide

Load only the relevant references. Some detailed notes are in Chinese. Explain their guidance in the user's language.

- [Display profiles](references/display-profiles.md) covers rotation, touch boundaries, round screens, e-paper and LED matrices.
- [Layout recipes](references/layout-recipes.md) covers dashboards, lists and special displays.
- [Motion and effects](references/motion-and-effects.md) covers transitions, particles, sensor input and flicker.
- [Review checklist](references/review-checklist.md) covers audits and rewrites of an existing screen.

If the target is supported by an available UIFlow2 simulator, inspect current serial output and a screenshot, then correct the layout and rerun as needed. For a coding request, deliver `main.py` and explain the chosen orientation, main value, font fallback and what was actually verified in plain language. For a review, prioritize observed defects, locations and fixes. Keep internal diagnostic labels out of end-user prose.
