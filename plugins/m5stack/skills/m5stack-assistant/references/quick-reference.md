# M5Stack Arduino quick reference

## Common devices

- M5Stack Core (Basic/Gray/Fire)
- M5StickC/CPlus
- M5Stack Core2
- M5Stack CoreS3
- M5Atom (Matrix/Lite)
- M5Cardputer
- M5Dial
- M5Stamp

## Board library headers

```cpp
#include <M5Stack.h>          // Classic Core series
#include <M5StickC.h>         // M5StickC
#include <M5StickCPlus.h>     // M5StickCPlus
#include <M5Core2.h>          // Core2
#include <M5CoreS3.h>         // CoreS3
#include <M5Atom.h>           // Atom series
```

## Basic sketch

```cpp
#include <M5Stack.h>

void setup() {
  M5.begin();  // Initialize M5Stack
}

void loop() {
  M5.update(); // Update button states
  // Application logic
}
```

## Common APIs

### Display
```cpp
M5.Lcd.print("Hello");
M5.Lcd.setCursor(x, y);
M5.Lcd.setTextSize(size);
M5.Lcd.setTextColor(color);
M5.Lcd.fillScreen(color);
```

### Buttons
```cpp
M5.BtnA.wasPressed()  // Button A was just pressed
M5.BtnB.wasPressed()  // Button B was just pressed
M5.BtnC.wasPressed()  // Button C was just pressed
```

## Resources

- GitHub: https://github.com/m5stack
- Documentation: https://docs.m5stack.com
- Examples: File -> Examples -> M5Stack
