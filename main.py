import machine
import st7789
import utime
import math
import random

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
MAGENTA = rgb(180, 0,   180)
YELLOW  = rgb(255, 220, 0)
TEAL    = rgb(0,   120, 120)
ORANGE  = rgb(255, 100, 0)

# --- Star field ---
NUM_STARS = 60
stars = [
    (random.randint(0, W-1), random.randint(0, H-1), random.randint(1, 3))
    for _ in range(NUM_STARS)
]

def draw_stars():
    for i, (x, y, spd) in enumerate(stars):
        nx = (x - spd) % W
        stars[i] = (nx, y, spd)
        bri = 80 + spd * 50
        tft.pixel(int(nx), y, rgb(bri, bri, bri))

# --- State ---
beam_x = 0
pb_t   = 0.0
frame  = 0

while True:
    tft.fill(BLACK)

    # Faint grid
    for gx in range(0, W, 30):
        tft.vline(gx, 0, H, rgb(0, 25, 25))
    for gy in range(0, H, 20):
        tft.hline(0, gy, W, rgb(0, 25, 25))

    # Scrolling stars
    draw_stars()

    # Cyan sweep beam with fade trail
    beam_x = (beam_x + 2) % W
    for bx in range(max(0, beam_x - 6), beam_x):
        alpha = int(180 * (bx - beam_x + 6) / 6)
        tft.vline(bx, 0, H, rgb(0, alpha, alpha))
    tft.vline(beam_x, 0, H, CYAN)

    # Planet bob
    pb_t += 0.08
    bob_y = int(67 + math.sin(pb_t) * 12)

    # Planet glow rings
    for r in range(18, 10, -2):
        fade = int(50 * (r - 10) / 8)
        tft.ellipse(180, bob_y, r, r, rgb(fade, 0, fade + 20), True)

    # Planet body + outline
    tft.ellipse(180, bob_y, 12, 12, MAGENTA, True)
    tft.ellipse(180, bob_y, 12, 12, WHITE,   False)

    # Planet ring
    tft.ellipse(180, bob_y, 18, 5, YELLOW, False)

    # Highlight
    tft.pixel(176, bob_y - 4, WHITE)
    tft.pixel(177, bob_y - 4, WHITE)

    # Orbiting moon
    ang = frame * 0.07
    mx  = int(180 + 22 * math.cos(ang))
    my  = int(bob_y + 8 * math.sin(ang))
    if 0 <= mx < W and 0 <= my < H:
        tft.ellipse(mx, my, 4, 4, rgb(200, 200, 160), True)

    # HUD text
    tft.text("GEEK-2350", 4, 4,    CYAN)
    tft.text("SECTOR 7G", 4, 14,   TEAL)
    tft.text("FRM:{:04d}".format(frame), 4, H - 14,
             rgb(0, 40, 0) if frame % 60 < 30 else CYAN)

    # Corner brackets
    for o in range(5):
        tft.pixel(o,       0,       CYAN)
        tft.pixel(0,       o,       CYAN)
        tft.pixel(W-1-o,   H-1,     CYAN)
        tft.pixel(W-1,     H-1-o,   CYAN)

    frame += 1
    utime.sleep_ms(16)
