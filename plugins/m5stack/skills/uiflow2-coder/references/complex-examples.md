# Curated UIFlow2 examples

Choose by display size and rendering system. Reuse the structure, state management and resource strategies. Verify APIs in `docs/` and check the hardware evidence for each example.

## Hourglass (Widgets, 135 x 240)

- Source path · `examples/widgets/hourglass_135x240.py`
- Bundled copy · [assets/examples/widgets/hourglass_135x240.py](../assets/examples/widgets/hourglass_135x240.py)
- Techniques · IMU gravity mapping and filtering, button-driven state changes, off-screen Canvas rendering, grid-based particle simulation, allocation-conscious animation loop
- Developer reference implementation. Hardware testing has not been recorded.
- Use case · Building a 135 x 240 Widgets animation, sensor-driven simulation, or frame-timed Canvas application.

## Weather (Widgets, 135 x 240)

- Source path · `examples/widgets/weather_135x240.py`
- Bundled copy · [assets/examples/widgets/weather_135x240.py](../assets/examples/widgets/weather_135x240.py)
- Techniques · reuse of the existing UIFlow2 Wi-Fi connection, optional Wi-Fi fallback only when offline, HTTPS weather API requests and JSON parsing, cached offline display and refresh scheduling, off-screen Canvas dashboard rendering
- Developer reference implementation. Hardware testing has not been recorded.
- Use case · Building a 135 x 240 Widgets dashboard, periodic API client, cached offline view, or weather application.

## Weather (M5UI/LVGL, 320 x 240)

- Source path · `examples/m5ui/weather_320x240.py`
- Bundled copy · [assets/examples/m5ui/weather_320x240.py](../assets/examples/m5ui/weather_320x240.py)
- Techniques · M5UI page, Canvas, label, and button composition, reuse of the existing UIFlow2 Wi-Fi connection, optional Wi-Fi fallback only when offline, IP-based location with Shenzhen fallback, HTTPS weather requests, caching, and offline display
- Developer reference implementation. Hardware testing has not been recorded.
- Use case · Building a 320 x 240 M5UI/LVGL network dashboard, weather client, or cached offline view.

## Hourglass (M5UI/LVGL, 320 x 240)

In a 2026-12-23 virtual preview, the CoreS3 frame showed only partial lines and the Core2 frame was blank. Check the actual screen before using this example as a visual reference. For a quick drawing test, use the direct LCD example in SKILL.md.

- Source path · `examples/m5ui/hourglass_320x240.py`
- Bundled copy · [assets/examples/m5ui/hourglass_320x240.py](../assets/examples/m5ui/hourglass_320x240.py)
- Techniques · M5UI page and touch button composition, IMU gravity mapping and filtering, double-buffered LVGL Canvas rendering, grid-based particle simulation, frame-timed allocation-conscious animation
- Developer reference implementation. Hardware testing has not been recorded.
- Use case · Building a 320 x 240 M5UI/LVGL animation, IMU-driven simulation, or custom LVGL Canvas renderer.
