import machine
import st7789
import utime

# --- Display setup (same wiring as main.py) ---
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
    rotation=1)

bl.value(1)

W, H = 240, 135

def rgb(r, g, b):
    return st7789.color565(r, g, b)

BLACK   = rgb(0,   0,   0)
WHITE   = rgb(255, 255, 255)
CYAN    = rgb(0,   255, 255)
TEAL    = rgb(0,   120, 120)
YELLOW  = rgb(255, 220, 0)
GREEN   = rgb(0,   200, 80)

# RTC is set externally before importing this module (preserves time across re-runs)
rtc = machine.RTC()

# --- 7-segment digit renderer ---
#  aaa
# f   b
# f   b
#  ggg
# e   c
# e   c
#  ddd
SEG = {
    "0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd",
    "4": "fgbc",   "5": "afgcd","6": "afgecd","7": "abc",
    "8": "abcdefg","9": "abfgcd",
}

def draw_digit(ch, x, y, w, h, t, color):
    # w=width, h=height, t=segment thickness
    segs = SEG.get(ch, "")
    hh = (h - t) // 2  # half-height of each vertical bar
    if "a" in segs: tft.fill_rect(x + t, y,              w - 2*t, t, color)
    if "g" in segs: tft.fill_rect(x + t, y + hh,         w - 2*t, t, color)
    if "d" in segs: tft.fill_rect(x + t, y + h - t,      w - 2*t, t, color)
    if "f" in segs: tft.fill_rect(x,         y + t,      t, hh - t, color)
    if "b" in segs: tft.fill_rect(x + w - t, y + t,      t, hh - t, color)
    if "e" in segs: tft.fill_rect(x,         y + hh + t, t, hh - t, color)
    if "c" in segs: tft.fill_rect(x + w - t, y + hh + t, t, hh - t, color)

def draw_colon(x, y, h, t, color):
    cy1 = y + h // 3
    cy2 = y + (2 * h) // 3
    tft.fill_rect(x, cy1, t, t, color)
    tft.fill_rect(x, cy2, t, t, color)

def draw_time_string(s, x, y, scale, color):
    # Legacy bold-thicken renderer for the seconds & small text
    cw = 8 * scale
    for i, ch in enumerate(s):
        for dx in range(scale):
            for dy in range(scale):
                tft.text(ch, x + i * cw + dx, y + dy, color)

WEEKDAYS = ("MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN")
MONTHS   = ("JAN", "FEB", "MAR", "APR", "MAY", "JUN",
            "JUL", "AUG", "SEP", "OCT", "NOV", "DEC")

last_sec = -1
blink = True

while True:
    y, mo, d, wd, hh, mm, ss, _ = rtc.datetime()

    # Only redraw when something changed (saves CPU + avoids flicker)
    if ss != last_sec:
        last_sec = ss
        blink = not blink

        tft.fill(BLACK)

        # Header
        tft.text("GEEK-2350 CLOCK", 4, 4, CYAN)
        tft.hline(0, 16, W, TEAL)

        # Big HH:MM as 7-segment digits
        DW, DH, DT = 32, 70, 6   # digit width, height, segment thickness
        GAP = 6                   # gap between digits
        COL_W = 10                # colon column width
        total_w = 4 * DW + 3 * GAP + COL_W + GAP
        x0 = (W - total_w) // 2
        y0 = 24
        digits = "{:02d}{:02d}".format(hh, mm)
        # Layout: D D : D D
        cx = x0
        draw_digit(digits[0], cx, y0, DW, DH, DT, WHITE); cx += DW + GAP
        draw_digit(digits[1], cx, y0, DW, DH, DT, WHITE); cx += DW + GAP
        if blink:
            draw_colon(cx, y0, DH, DT, CYAN)
        cx += COL_W + GAP
        draw_digit(digits[2], cx, y0, DW, DH, DT, WHITE); cx += DW + GAP
        draw_digit(digits[3], cx, y0, DW, DH, DT, WHITE)

        # Seconds (smaller, bottom-right, bold scale 2)
        sec_str = ":{:02d}".format(ss)
        sw = len(sec_str) * 8 * 2
        draw_time_string(sec_str, W - sw - 4, y0 + DH + 4, 2, YELLOW)

        # Date footer
        date_str = "{} {:02d} {} {:04d}".format(
            WEEKDAYS[wd], d, MONTHS[mo - 1], y
        )
        # Center the date string (8 px per char)
        dx = (W - len(date_str) * 8) // 2
        tft.text(date_str, dx, H - 14, GREEN)

        # Corner brackets
        for o in range(5):
            tft.pixel(o,     0,     CYAN)
            tft.pixel(0,     o,     CYAN)
            tft.pixel(W-1-o, H-1,   CYAN)
            tft.pixel(W-1,   H-1-o, CYAN)

    utime.sleep_ms(100)
