# RP2350-GEEK — MicroPython Display Setup Guide
### A complete beginner's guide to getting your display working

---

## What You Need

- Waveshare RP2350-GEEK board
- USB-A to USB-A cable (the board has a USB-A port, not micro-USB)
- A Windows PC
- Internet connection

---

## Step 1 — Download the Tools

### 1a. Thonny IDE (the code editor you'll use)
Download from: **https://thonny.org**

Install it like any normal Windows app. This is what you'll use to write and upload code to the board.

### 1b. MicroPython Firmware
Download from: **https://micropython.org/download/RPI_PICO2/**

Grab the latest `.uf2` file. It will be named something like:
```
RPI_PICO2-20240809-v1.24.0-preview.201.g269a0e0e1.uf2
```

> ⚠️ **Do NOT use the Waveshare custom firmware.** It ships with a demo that locks up the board and prevents you from uploading your own code. The standard MicroPython firmware from micropython.org works perfectly.

---

## Step 2 — Flash the Firmware

This puts MicroPython onto the board. You only need to do this once.

1. **Unplug** the board from your PC
2. **Hold down the BOOT button** on the board (small button labelled BOOT)
3. **Plug the USB cable in** while still holding BOOT
4. **Release the BOOT button** after 2 seconds
5. A drive called **`RPI-RP2350`** will appear in Windows Explorer (like a USB stick)
6. **Drag and drop** the `.uf2` firmware file onto that drive
7. The board will automatically reboot and the drive disappears — that means it worked ✅

---

## Step 3 — Connect in Thonny

1. Open Thonny
2. Look at the **bottom-right corner** — click on the interpreter selector
3. Choose: **`MicroPython (RP2040) • Board CDC @ COM8`**
   - The COM number might be different on your PC (COM7, COM8, etc.) — just pick whichever says "Board CDC"
4. Click the **red Stop button ⏹** in the toolbar
5. You should see this in the Shell panel at the bottom:
```
>>>
```
That `>>>` means the board is ready and waiting for your code. 🎉

> 💡 **Quick test:** Type `print("hello")` at the `>>>` prompt and press Enter. If you see `hello` printed back, everything is working.

---

## Step 4 — Upload the Display Driver

The display needs a special driver file called `st7789.py`. This is not built into MicroPython so you need to upload it manually.

1. Download **`st7789.py`** from this repo (see files above)
2. In Thonny, go to **File → Open** → browse to where you saved `st7789.py` on your PC
3. Once it's open in Thonny, go to **File → Save As**
4. A popup will ask *"Where to save"* — click **"Raspberry Pi Pico"**
5. Name it `st7789.py` and click OK

The driver is now on the board. ✅

---

## Step 5 — Upload and Run Your Code

1. In Thonny, open your `main.py` file (or paste your code into the editor)
2. Go to **File → Save As → Raspberry Pi Pico** → save as `main.py`
3. Hit **Run (F5)** or press the green Play button

> 💡 Any file saved as `main.py` on the Pico will **automatically run on every boot** — even without a PC connected.

---

## Display Pin Reference

The RP2350-GEEK's LCD is wired internally. You don't need to connect any wires — just use these pin numbers in your code:

| Signal | GPIO Pin |
|--------|----------|
| SPI SCK (clock) | GP10 |
| SPI MOSI (data) | GP11 |
| DC (data/command) | GP8 |
| CS (chip select) | GP9 |
| RST (reset) | GP12 |
| Backlight | GP25 |

---

## Display Initialisation (Copy This Every Time)

Use this exact block at the top of every script that uses the display:

```python
import machine
import st7789

spi = machine.SPI(1,
    baudrate=40_000_000,
    polarity=0, phase=0,
    sck=machine.Pin(10),
    mosi=machine.Pin(11))

dc  = machine.Pin(8,  machine.Pin.OUT)
cs  = machine.Pin(9,  machine.Pin.OUT)
rst = machine.Pin(12, machine.Pin.OUT)
bl  = machine.Pin(25, machine.Pin.OUT)

tft = st7789.ST7789(spi, 240, 135,
    dc=dc, cs=cs, reset=rst,
    rotation=1)          # rotation=1 is correct landscape for this board

bl.value(1)              # turn backlight on

W, H = 240, 135          # screen width and height in pixels
```

---

## Drawing Things on Screen

Here are all the drawing functions available:

```python
# Colours — make them like this
RED    = st7789.color565(255, 0,   0)
GREEN  = st7789.color565(0,   255, 0)
BLUE   = st7789.color565(0,   0,   255)
WHITE  = st7789.color565(255, 255, 255)
BLACK  = st7789.color565(0,   0,   0)
YELLOW = st7789.color565(255, 220, 0)
CYAN   = st7789.color565(0,   255, 255)

# Fill entire screen with one colour
tft.fill(BLACK)

# Draw a single pixel at x, y
tft.pixel(x, y, RED)

# Draw a horizontal line starting at x, y, width w
tft.hline(x, y, w, GREEN)

# Draw a vertical line starting at x, y, height h
tft.vline(x, y, h, BLUE)

# Draw a rectangle outline at x, y, width w, height h
tft.rect(x, y, w, h, WHITE)

# Draw a filled rectangle
tft.fill_rect(x, y, w, h, YELLOW)

# Draw an ellipse (circle if rx == ry) centred at cx, cy
tft.ellipse(cx, cy, rx, ry, CYAN, False)  # outline only
tft.ellipse(cx, cy, rx, ry, CYAN, True)   # filled

# Draw text — each character is 8x8 pixels
tft.text("Hello World", x, y, WHITE)
```

---

## Rotation Values

If your display looks upside down or sideways, try different rotation values:

| Value | Result |
|-------|--------|
| `rotation=0` | Portrait |
| `rotation=1` | Landscape ✅ (correct for RP2350-GEEK) |
| `rotation=2` | Portrait flipped |
| `rotation=3` | Landscape flipped |

---

## Troubleshooting

**"No module named st7789"**
You haven't uploaded `st7789.py` to the board yet. Go back to Step 4.

**"could not enter raw repl" in mpremote**
The board is running a script that's blocking the connection. Use Thonny instead — click the red Stop ⏹ button to interrupt it.

**Display shows nothing / backlight is off**
Make sure you have `bl.value(1)` in your code to turn the backlight on.

**Display only shows part of the screen**
Wrong rotation value. Use `rotation=1`.

**Text appears inverted or mirrored**
Make sure you're using the `st7789.py` driver from this repo — other drivers have different MADCTL tables and won't work correctly with this board.

**Board not detected in Thonny**
Try a different USB port. Some cables are charge-only — make sure you're using a data cable.

**DEV_SET_PWM Error spamming**
This means the board still has the Waveshare demo firmware. Reflash with the standard MicroPython UF2 from micropython.org (Step 2).

---

## Files in This Repo

| File | Purpose |
|------|---------|
| `st7789.py` | Display driver — must be uploaded to the board |
| `test_calibrate.py` | Calibration test — checks corners and text are correct |
| `main.py` | Space animation demo |
| `clock.py` | Big 7-segment HH:MM clock with date footer (see below) |
| `flash_nuke_universal.uf2` | Wipes the entire flash — use if the board is stuck running a script that blocks USB |

---

## Clock Demo (`clock.py`)

A fullscreen clock with big white 7-segment digits, blinking cyan colon, yellow seconds, and a date footer (e.g. `FRI 26 JUN 2026`). Depends on `st7789.py`.

The RP2350 has **no battery-backed RTC**, so the time resets every time the board loses power. Set the clock externally from your PC before running it:

```powershell
# From PowerShell — sets RTC to current IST then starts the clock
python -m mpremote connect COM5 exec "import machine; machine.RTC().datetime((2026,6,26,4,14,49,0,0)); import clock"
```

The tuple is `(year, month, day, weekday, hour, minute, second, subsec)` where weekday is `0=Mon … 6=Sun`. Replace `COM5` with whichever COM port your board is on (`mpremote connect list` to check).

To make it autostart on boot, rename `clock.py` to `main.py` on the device — but it'll start from `00:00` after every power-up unless you wire it to an external RTC module (DS3231 via the I²C port).

---

## If The Board Is Stuck (Bricked-Feeling)

If a previously-flashed script catches `Ctrl+C` or floods the SPI bus and blocks USB CDC, neither Thonny nor `mpremote` can interrupt it. Symptom: `could not enter raw repl` no matter what you do.

**Recovery:**
1. Unplug the board.
2. Hold **BOOT**, plug back in, release after 2 seconds → `RP2350` drive appears.
3. Drag `flash_nuke_universal.uf2` onto the drive → entire flash wipes, board reboots back to BOOT mode.
4. Drag the MicroPython `.uf2` onto the drive → fresh install, empty filesystem, normal REPL.
5. Re-upload `st7789.py` and your script(s).

The included `flash_nuke_universal.uf2` is the [Gadgetoid universal flash nuke](https://github.com/Gadgetoid/pico-universal-flash-nuke) — it contains both RP2040 and RP2350 family blocks so the bootloader accepts it on either chip.

---

## Quick Start Checklist

- [ ] Downloaded Thonny from thonny.org
- [ ] Downloaded MicroPython UF2 from micropython.org/download/RPI_PICO2
- [ ] Flashed firmware via BOOT button drag-and-drop
- [ ] Connected in Thonny, see `>>>` prompt
- [ ] Uploaded `st7789.py` to the Pico
- [ ] Ran `test_calibrate.py` — corners and text look correct
- [ ] Uploaded and ran `main.py` — animation works 🚀
- [ ] (Optional) Uploaded `clock.py` and set RTC — clock displays IST 🕐

---

*Tested on: Waveshare RP2350-GEEK · MicroPython v1.24.0 · Windows 11 · Thonny 4.x*
