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
    rotation=1)

bl.value(1)

WHITE = st7789.color565(255, 255, 255)
RED   = st7789.color565(255, 0,   0)
GREEN = st7789.color565(0,   255, 0)
BLUE  = st7789.color565(0,   0,   255)
BLACK = st7789.color565(0,   0,   0)

tft.fill(BLACK)

tft.fill_rect(0,   0,   10, 10, RED)    # should be TOP-LEFT
tft.fill_rect(230, 0,   10, 10, GREEN)  # should be TOP-RIGHT
tft.fill_rect(0,   125, 10, 10, BLUE)   # should be BTM-LEFT
tft.fill_rect(230, 125, 10, 10, WHITE)  # should be BTM-RIGHT

tft.text("TOP-LEFT",    4,  4,  WHITE)
tft.text("TOP-RIGHT", 150,  4,  WHITE)
tft.text("BTM-LEFT",    4, 120, WHITE)
tft.text("BTM-RIGHT", 150, 120, WHITE)
tft.text("CENTRE",     88,  63, WHITE)
