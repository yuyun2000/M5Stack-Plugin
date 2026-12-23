---
name: uiflow2-coder
description: Write, review and debug UIFlow2 MicroPython on M5Stack hardware. Consult the bundled official API docs for imports, drivers, displays, peripheral setup and runtime errors.
---

# UIFlow2 Coder

Reply in the user's language. Keep identifiers and error messages exact. Use the official UIFlow2 documentation bundled in `docs/` before generating code.

## Target the UIFlow2 MicroPython runtime

Use the existing project, device capabilities and bundled docs to choose safe defaults. Put assumptions in named constants. For a programming request, get a small working `main.py` in place once the core APIs are clear. For explanation or review requests, answer directly. Leave unverified pins, voltages, current limits and actuator behavior disabled. In environments that automatically push files, stop before writing code that could trigger an unsafe action.

- Check [board capabilities](docs/quick-reference/board-capabilities.md), [memory limits](docs/quick-reference/memory-budget.md) and [resource files](docs/quick-reference/resource-files.md) as relevant. Check actual support before importing modules such as `neopixel`, `unit.RGB` or `M5.NVS`.
- Use documented `machine`, `M5` and `time` APIs. Avoid desktop-only dependencies and unverified features such as stepped slices, `str.title`, `isalnum`, `casefold`, prefix or suffix removal, `bit_length`, `bit_count`, `os.path`, redirected standard streams and `struct.Struct`. Prefer indexed loops, explicit character checks, `os.stat`, `print` and `struct.pack` or `unpack`.
- Use `ticks_ms`, `ticks_diff` and integer `sleep_ms` for scheduling. Confirm the eight fields returned by device time functions. Convert coordinates and delays to integers. Check global declarations for variables reassigned inside callbacks. Keep memory use bounded.
- A host syntax check covers parsing only. Keep host tests separate from device code. Avoid host compatibility shims in `main.py`. When a supported UIFlow2 simulator is available, run the actual firmware and check serial output, the frame and relevant device state. Distinguish simulation from physical testing.

## Identify the target

1. Identify the board, firmware, Unit, Module, Base or HAT, bus, display and input devices. Check the client's `product`, `firmware_version` and `capabilities` when available. State assumptions and ask for missing details when they affect wiring or API compatibility.
2. Consider whether a confirmed capability helps the task. Show useful results, status or alerts on an available display. Use an IMU for relevant gestures or orientation and other sensors for useful context. Keep the core feature working if an optional capability is uncertain.
3. Find the module below or in `file_tree.txt`. Read its `_overview.md` when present, then check the API file for imports, constructors, parameters, initialization order, return values and examples. Use `./scripts/find_doc.sh env temperature` or `./scripts/find_doc.ps1 env temperature` to search.
4. Verify each driver and device against these sources. For built-in hardware, use documented entry points such as `M5.Lcd`, `M5.Touch`, `Speaker`, `Mic` or `Power`. Check camera support explicitly. For external peripherals use the matching `unit/`, `module/`, `base/` or `hat/` documentation. Avoid reinitializing a bus owned by the system.

## Display and orientation

Read [Display](docs/hardware/display.md), including Screen Rotation, before drawing. Read `M5.Lcd.width()` and `M5.Lcd.height()` after `M5.begin()`. Keep the initial orientation by default. Rotation values differ across firmware versions. When the user requests a different orientation, choose it from the observed dimensions before `m5ui.init()`, read the dimensions again and verify the four touch corners.

Check the receiver type for every method. `M5.Lcd` uses camelCase.

```python
M5.Lcd.fillRect(x, y, w, h, color)
M5.Lcd.drawRect(x, y, w, h, color)
M5.Lcd.drawCircle(x, y, r, color)
M5.Lcd.drawLine(x0, y0, x1, y1, color)
M5.Lcd.setFont(M5.Lcd.FONTS.Montserrat18)
M5.Lcd.setTextColor(fg, bg)
M5.Lcd.drawString(text, x, y)
```

The optional fourth argument of `drawString` selects a font. Set color with `setTextColor`. A call such as `M5.Lcd.fill_rect` can raise `AttributeError`. Check for accidental conversions with `grep -nE "M5\.Lcd\.(fill|draw|set)_[a-z]" main.py` before deployment. Other objects have their own naming conventions. For example, check `label.set_text_color(...)` and `img.draw_string(...)` in their respective docs.

<!-- BEGIN_EXAMPLE_ROUTING -->
## Choose a reference implementation

Read [the example index](references/complex-examples.md) and the matching example only when the display conditions and at least one listed feature match, or when the user asks for that example. Skip examples for isolated API lookups and simple static pages. Check input devices, memory and sensors separately. Reuse the program structure, verify API signatures in `docs/` and check the recorded hardware validation status before making claims.

| Display | Relevant features | Example and patterns |
| --- | --- | --- |
| 135 × 240 | Continuous animation, tilt, particles, pause/reset buttons or offscreen drawing | [Widgets hourglass](assets/examples/widgets/hourglass_135x240.py) uses a bounded 4 × 4 grid, bytearray mask, filtered IMU values, a dead zone, timed frames and a reusable canvas. Button callbacks set flags. |
| 135 × 240 | Weather, Wi-Fi, HTTP, periodic updates, cached or stale data | [Widgets weather](assets/examples/widgets/weather_135x240.py) reuses the connection and canvas, draws icons with primitives and handles timeouts, 15-minute updates, button refresh and offline status. |
| 320 × 240 with m5ui/LVGL | Weather dashboard, HTTPS, cache, offline mode or touch refresh | [m5ui weather](assets/examples/m5ui/weather_320x240.py) shows page parenting, RGB565 drawing batches, text measurement, update states and cache management. |
| 320 × 240 with m5ui/LVGL | Canvas animation, tilt, particle physics, double buffering or touch controls | [m5ui hourglass](assets/examples/m5ui/hourglass_320x240.py) reuses LVGL descriptors and layers and swaps complete canvases. Check the [virtual display limitation](references/complex-examples.md) before using this example. |
<!-- END_EXAMPLE_ROUTING -->

## Documentation index

Open the relevant source under `docs/`. The following tree is generated during documentation sync.

<!-- BEGIN_DOC_TREE -->
```text
docs/  (392 Markdown files, 22 directories; .md suffix omitted)
Rule: an entry like unit/env means docs/unit/env.md; entries ending in / are directories.
- root: COPYRIGHT
  - addon/: display_in, display_out
  - advanced/: camera, code_scanner, dl, image, jpg, serial_repl
    - usb/: _overview
      - device/: keyboard, mouse
  - base/: atom_can, atom_gps, atom_socket, audio35, display, dtu_lorawan, dtu_lorawan_rui3, dtu_nbiot, dtu_nbiot2
           dtu_nbiot2v11, echo, echo_pyramid, gpsv2, hdriver, motion, pwm, qrcode, qrcode2, rs232, rs485, speaker
           stepmotor, tfcard
  - cap/: _overview, cc1101, lora1262, lora868
  - chain/: angle, buzzer, chainbus, dlight, encoder, env, imu, joystick, key, mic, mono, pedal, pir, rgb, servos8_v2
            switch, tof, unit_bus
  - controllers/: airq, atoms3-lite, atoms3r_cam, cardputer-adv, cardputer, chain-captain, coreink, corematrix
                  corep4x, cores3, dinmeter, dualkey, nesso-n1, paper, paperdiy, stackchan, stamplc, stampp4x, sticks3
                  stopwatch, tab5, tab5x, toughc5
  - get-started/: _overview
  - hardware/: adc, als, button, can, display, i2c, imu, ir, keycode, lora, mic, nfc, pin, pwr485, pwrcan, rotary, rtc
               scd40, sdcard, sen55, sht30, sht4x, speaker, touch, uart, usbhost, wdt
  - hat/: adc, cardkb, dac, dac2, dlight, env, finger, hat18650c, heart, joyc, joystick, mini_encoder, mini_joy, ncir
          neoflash, pir, servo, servo8, speaker, speaker2, thermal, tof, vibrator
  - iot-devices/: _overview, switchc6
  - m5ui/: _overview, arc, bar, button, buttonmatrix, calendar, canvas, chart, checkbox, dropdown, image, keyboard
           label, led, line, list, menu, msgbox, page, roller, scale, slider, spinbox, spinner, switch, table, tabview
           textarea, win
  - module/: 4in8out, _overview, ain4, asr, audio, bala2, basex, cc1101, commu, dc_motor, display, dmx, dualkmeter
             ecg, encoder4_motor, faces_calculator3, faces_gamepad3, faces_keyboard3, fan, gateway_h2, gnss, goplus2
             gps, gpsv2, grbl, hmi, lan, llm, lora, lora1262, lora868_v12, lorawan868, lorawan_rui3, lte, module16340
             nbiot, odrive, plus, pm25, pps, pwrcan, qrcode, rca, relay_2, rs232, servo2, step_motor_driver, usb
             zigbee
  - quick-reference/: board-capabilities, get-started, memory-budget, resource-files, text-layout, usb-mode
  - software/: easysocket, modbus, modbus.rtu.master, modbus.rtu.slave, modbus.tcp.client, modbus.tcp.server
               requests2, tcp.client, tcp.server, udp.client, udp.server, umqtt.default, umqtt
  - stamp/: cam0308, f12, lora1262, stp2, uwb
  - stamplc/: ac, io, poe
  - system/: audio, audio.player, audio.recorder, bleuart.client, bleuart, bleuart.server, m5ble, m5espnow, power
             time, wlan.ap, wlan.sta
  - tab5/: keyboard
  - unit/: _overview, ac_measure, accel, acssr, adc, adc_v11, ain4, angle, angle8, asr, audioplayer, bldc_driver
           bmm350, bps, button, buzzer, bytebutton, byteswitch, can, cardkb, cardkb2, cat1cn, catch, co2, co2l, color
           dac, dac2, dcssr, dds, digi_clock, dlight, dmx, dof10, dof6, dof9, dualbutton, earth, encoder
           encoder4_motor_driver, encoder8, encoder_motor_driver, env, envpro, extencoder, extio, extio2, fader
           finger, fingerprint2, flash_light, gateway_h2, glass, glass2, gps_v11, grove2grove, hall_effect, hbridge
           heart, id, imu, imupro, ina226, ir, joystick, joystick2, key, kmeter, kmeter_iso, laser_rx, laser_tx, lcd
           light, limit, lora_e220, lora_e220_433, lorawan_rui3, midi, minioled, miniscale, mq, mqtt, mqttpoe, nbiot
           nbiot2, ncir, ncir2, neco, nfc, oled, op180, op90, pahub, pdm, pir, puzzle, qrcode, rca, reflective_ir
           relay, relay2, relay4, rf433r, rf433t, rfid, rgb, roller485, rollercan, rtc, scales, scroll, servo180
           servo360, servos8, servos8_v2, ssr, step16, synth, thermal, timerpwr, tmos, tof, tof4m, tof90
           tube_pressure, tvoc, uhf_rfid, ultrasonic, ultrasonic_io, uwb, vibrator, watering, weight, weight_i2c
           zigbee
  - widgets/: _overview, circle, image+, image, label+, label
```
<!-- END_DOC_TREE -->

## Program structure

Adapt the imports to the official example for the selected device. Start generated examples with imports. Use the UIFlow2 entry points and avoid the UIFlow1 `from m5stack import *` pattern.

```python
import time
import M5
from M5 import *


def setup():
    M5.begin()


def loop():
    M5.update()
    time.sleep_ms(50)


if __name__ == "__main__":
    setup()
    while True:
        loop()
```

Initialize the board, devices and UI once. Keep `M5.update()` running for buttons, touch and events. Yield with `time.sleep_ms()` or schedule bounded work. Reuse buffers and objects for fast loops. Prefer `memoryview` and batched `struct.unpack()` for binary data.

## UI and refresh

- Choose one system for each set of elements. Use m5ui for LVGL pages, Widgets for lightweight components or `M5.Lcd` for drawing.
- Check [m5ui](docs/m5ui/_overview.md), [labels](docs/m5ui/label.md), [buttons](docs/m5ui/button.md) or [charts](docs/m5ui/chart.md) as needed. Attach widgets to the intended page with `parent=page0` when appropriate so they survive `screen_load()`.
- Check font availability, for example with `hasattr(lv, "font_montserrat_20")`. Keep LVGL fonts separate from the CJK fonts used by `M5.Lcd` and Widgets.
- Draw static backgrounds once. Refresh changed regions with `fillRect()` and restore any overlapping foreground. Reserve `fillScreen()` and `clear()` for occasional page changes. Append chart samples when supported.

For multi-primitive animation, allocate a reusable offscreen canvas in `setup()` with `M5.Lcd.newCanvas(w=..., h=..., bpp=16, psram=True)` on supported targets. Draw each frame offscreen and call `canvas.push(x, y)` once. Check memory for two bytes per pixel and confirm the canvas appears. Keep static content visible. Reserve direct updates for small, infrequent, single-primitive changes. On m5ui pages, batch `M5Canvas` changes with `begin_draw()` and `end_draw()`.

Use [text layout](docs/quick-reference/text-layout.md) and the [layout example](references/ui-text-layout.md). Measure with `textWidth()` and `fontHeight()`, keep both axes within the current bounds and remeasure after changing fonts. Wrap key action hints in full. Derive button labels and callbacks from one mapping so actions like volume and pitch remain distinct.

## Directional input

Read [IMU](docs/hardware/imu.md), the specific controller documentation and [direction detection](references/imu-direction.md). Verify axes, sign, units and calibration. Use a unit-independent tilt calculation when units are uncertain. Calibrate a baseline, arm the trigger, accept only the specified direction and apply a cooldown. Keep the axis, sign, thresholds and timing explicit. Check that a return swing, slight movement or the first arbitrary motion cannot trigger a false event.

## Networking and error handling

Check the STA interface with `isconnected()` and reuse an existing connection. Preserve saved Wi-Fi settings. If offline and connectivity is essential, use only credentials from user-provided configuration. Avoid embedding passwords, disconnecting by default or resetting the interface. Keep an offline state when no credentials are available.

Bound connection attempts, continue calling `M5.update()` while waiting and space retries apart. Distinguish Wi-Fi, DNS, timeout, HTTP and parsing failures. Retain cached readings with a visible stale indicator.

Check documented `:returns:` and `:rtype:` entries and unpack tuples correctly. Handle missing devices, empty responses and timeouts. For empty `I2C.scan()` results, SDIO issues or `ETIMEDOUT`, check the target type, pin mapping and bus ownership first. For debugging, identify the symptom, rank likely causes, inspect evidence and run the smallest useful experiment before changing code. Keep real-time logging sparse.

## Report confirmed problems

For broken API examples, incorrect or missing documentation, persistent tool errors or requested usability improvements, follow the `m5stack-assistant` feedback workflow. Check wiring, power, local code, model and search filters first. Prepare one sanitized report per root cause covering the model, version, API or document, steps, impact and expected result. Use `knowledge_feedback` when authorized and available. Report a receipt only with a returned `feedback_id`. Explain when feedback could not be saved.

## Delivery

Lead with the code or finding. Cite the document paths checked and explain key API choices. Give a short verification procedure with expected observations such as serial output, an I2C address or a display change. State which board, wiring, optional features and physical behavior remain unverified.
