import time
import board
import digitalio
import usb_hid
import neopixel
from adafruit_hid.keyboard import Keyboard
from adafruit_hid.keycode import Keycode
from adafruit_hid.mouse import Mouse

# Initialize USB Keyboard and Mouse
kbd = Keyboard(usb_hid.devices)
mouse = Mouse(usb_hid.devices)

# Initialize onboard RGB NeoPixel on GP16 (brightness 0.0 to 1.0)
pixel = neopixel.NeoPixel(board.GP16, 1, brightness=0.3)

# Color definitions (R, G, B)
COLOR_OFF   = (0, 0, 0)
COLOR_GREEN = (0, 255, 0)   # Mouse jiggle (keep-awake)
COLOR_BLUE  = (0, 0, 255)   # PLC signal detected -> F1
COLOR_RED   = (255, 0, 0)   # 30-min timeout -> Auto F1

# Configure GP14 as input with internal pull-up
# Optocoupler pulls GP14 LOW (to GND) when 24V PLC signal is active
plc_input = digitalio.DigitalInOut(board.GP14)
plc_input.direction = digitalio.Direction.INPUT
plc_input.pull = digitalio.Pull.UP

# --- Timing Configuration (in seconds) ---
KEEP_AWAKE_INTERVAL = 15.0       # 15 seconds: Mouse nudge to prevent Windows lock/logoff
F1_TIMEOUT_INTERVAL = 1800.0     # 30 minutes: Auto-press F1 if no PLC signal

last_state = plc_input.value
now = time.monotonic()
last_jiggle_time = now
last_f1_time = now

def blink_led(color, duration=0.15):
    """Flashes the onboard NeoPixel with the given RGB color."""
    pixel.fill(color)
    time.sleep(duration)
    pixel.fill(COLOR_OFF)

def trigger_f1(led_color):
    """Sends F1 keystroke, flashes specified LED color, and resets timers."""
    global last_f1_time, last_jiggle_time
    kbd.send(Keycode.F1)
    blink_led(led_color, duration=0.2)

    current = time.monotonic()
    last_f1_time = current
    last_jiggle_time = current

while True:
    now = time.monotonic()
    current_state = plc_input.value

    # 1. PLC 24V Signal Detected (Falling Edge: HIGH -> LOW) -> Blink BLUE
    if last_state and not current_state:
        time.sleep(0.02)  # 20ms debounce
        if not plc_input.value:
            trigger_f1(COLOR_BLUE)

    # 2. 30-Minute Timeout Elapsed Without PLC Signal -> Blink RED
    elif (now - last_f1_time) >= F1_TIMEOUT_INTERVAL:
        trigger_f1(COLOR_RED)

    # 3. Periodic Mouse Jiggle (Anti-Logoff) -> Blink GREEN
    if (now - last_jiggle_time) >= KEEP_AWAKE_INTERVAL:
        mouse.move(x=100, y=100)
        time.sleep(0.05)
        mouse.move(x=-100, y=-100)
        blink_led(COLOR_GREEN, duration=0.1)
        last_jiggle_time = now

    last_state = current_state
    time.sleep(0.01)