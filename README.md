# PLC-to-PC Key Trigger & Keep-Awake System

A CircuitPython USB HID bridge for the **Waveshare RP2040-Zero** that converts a 24V PLC signal (via an optocoupler) into an `F1` keystroke on a connected PC, provides a 30-minute fallback auto-`F1` trigger, and performs periodic mouse jiggles to keep Windows awake.

## Hardware & Environment

- **Microcontroller:** Waveshare RP2040-Zero (`waveshare_rp2040_zero`)
- **Firmware:** Adafruit CircuitPython 11.0.0 (see `boot_out.txt`)
- **Included Libraries (`lib/`):**
  - `adafruit_hid` (USB Keyboard & Mouse HID)
  - `neopixel.mpy` (Onboard RGB status LED)

### Pinout

| Pin | Function | Notes |
| --- | --- | --- |
| `GP14` | PLC Signal Input | Digital input with internal pull-up (`Pull.UP`). Optocoupler pulls `GP14` LOW (`GND`) when the 24V PLC signal is active. |
| `GP16` | Onboard NeoPixel LED | RGB status indicator (`brightness = 0.3`). |

## Behavior (`code.py`)

1. **PLC Trigger (`F1`) — Blue LED `(0, 0, 255)`**
   - Detects a falling edge (`HIGH -> LOW`) on `GP14` with a `20 ms` debounce.
   - Sends `Keycode.F1`, flashes Blue for `0.2 s`, and resets both the `F1` timeout and keep-awake timers.
2. **30-Minute Timeout Auto-`F1` — Red LED `(255, 0, 0)`**
   - If `1800.0 s` (30 minutes, `F1_TIMEOUT_INTERVAL`) elapses without a PLC trigger, automatically sends `Keycode.F1`, flashes Red for `0.2 s`, and resets timers.
3. **Keep-Awake Mouse Jiggle — Green LED `(0, 255, 0)`**
   - Every `15.0 s` (`KEEP_AWAKE_INTERVAL`), moves the mouse cursor `(+100, +100)` and back `(-100, -100)` after `0.05 s`, then flashes Green for `0.1 s`.

## Deployment

Copy the repository contents (`code.py`, `lib/`, `settings.toml`) onto the RP2040-Zero `CIRCUITPY` USB drive.
