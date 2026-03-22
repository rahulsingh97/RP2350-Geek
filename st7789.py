import time
from micropython import const
import ustruct

ST7789_SWRESET = const(0x01)
ST7789_SLPOUT  = const(0x11)
ST7789_NORON   = const(0x13)
ST7789_INVON   = const(0x21)
ST7789_DISPON  = const(0x29)
ST7789_CASET   = const(0x2A)
ST7789_RASET   = const(0x2B)
ST7789_RAMWR   = const(0x2C)
ST7789_MADCTL  = const(0x36)
ST7789_COLMOD  = const(0x3A)

def color565(r, g, b):
    return ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)

class ST7789:
    def __init__(self, spi, width, height, dc, cs, reset=None, rotation=0):
        self.spi      = spi
        self.dc       = dc
        self.cs       = cs
        self.reset    = reset
        self.width    = width
        self.height   = height
        self.rotation = rotation
        self._init()

    def _write_cmd(self, cmd):
        self.dc.value(0)
        self.cs.value(0)
        self.spi.write(bytes([cmd]))
        self.cs.value(1)

    def _write_data(self, data):
        self.dc.value(1)
        self.cs.value(0)
        self.spi.write(data)
        self.cs.value(1)

    def _init(self):
        if self.reset:
            self.reset.value(1)
            time.sleep_ms(50)
            self.reset.value(0)
            time.sleep_ms(50)
            self.reset.value(1)
            time.sleep_ms(150)

        self._write_cmd(ST7789_SWRESET)
        time.sleep_ms(150)
        self._write_cmd(ST7789_SLPOUT)
        time.sleep_ms(500)

        self._write_cmd(ST7789_COLMOD)
        self._write_data(bytes([0x55]))
        time.sleep_ms(10)

        # MADCTL values for ST7789 240x135
        # Each tuple: (madctl, col_offset, row_offset, swap_wh)
        self._rot = [
            (0x00, 52, 40, False),  # 0 - portrait
            (0x60, 40, 52, True),   # 1 - landscape
            (0xC0, 52, 40, False),  # 2 - portrait flipped
            (0xA0, 40, 52, True),   # 3 - landscape flipped
        ]
        madctl, self._col_off, self._row_off, swap = self._rot[self.rotation % 4]
        self._write_cmd(ST7789_MADCTL)
        self._write_data(bytes([madctl]))

        self._write_cmd(ST7789_INVON)
        time.sleep_ms(10)
        self._write_cmd(ST7789_NORON)
        time.sleep_ms(10)
        self._write_cmd(ST7789_DISPON)
        time.sleep_ms(500)

    def _set_window(self, x0, y0, x1, y1):
        self._write_cmd(ST7789_CASET)
        self._write_data(ustruct.pack(">HH", x0 + self._col_off, x1 + self._col_off))
        self._write_cmd(ST7789_RASET)
        self._write_data(ustruct.pack(">HH", y0 + self._row_off, y1 + self._row_off))
        self._write_cmd(ST7789_RAMWR)

    def pixel(self, x, y, color):
        if 0 <= x < self.width and 0 <= y < self.height:
            self._set_window(x, y, x, y)
            self._write_data(ustruct.pack(">H", color))

    def fill(self, color):
        self._set_window(0, 0, self.width-1, self.height-1)
        chunk = ustruct.pack(">H", color) * 256
        total = self.width * self.height
        self.dc.value(1)
        self.cs.value(0)
        for _ in range(total // 256):
            self.spi.write(chunk)
        rem = total % 256
        if rem:
            self.spi.write(ustruct.pack(">H", color) * rem)
        self.cs.value(1)

    def hline(self, x, y, w, color):
        if y < 0 or y >= self.height: return
        x = max(0, x)
        w = min(w, self.width - x)
        if w <= 0: return
        self._set_window(x, y, x+w-1, y)
        self.dc.value(1); self.cs.value(0)
        self.spi.write(ustruct.pack(">H", color) * w)
        self.cs.value(1)

    def vline(self, x, y, h, color):
        if x < 0 or x >= self.width: return
        y = max(0, y)
        h = min(h, self.height - y)
        if h <= 0: return
        self._set_window(x, y, x, y+h-1)
        self.dc.value(1); self.cs.value(0)
        self.spi.write(ustruct.pack(">H", color) * h)
        self.cs.value(1)

    def fill_rect(self, x, y, w, h, color):
        if x >= self.width or y >= self.height: return
        w = min(w, self.width  - x)
        h = min(h, self.height - y)
        self._set_window(x, y, x+w-1, y+h-1)
        total = w * h
        self.dc.value(1); self.cs.value(0)
        chunk = ustruct.pack(">H", color) * 64
        for _ in range(total // 64):
            self.spi.write(chunk)
        rem = total % 64
        if rem:
            self.spi.write(ustruct.pack(">H", color) * rem)
        self.cs.value(1)

    def rect(self, x, y, w, h, color):
        self.hline(x,     y,     w, color)
        self.hline(x,     y+h-1, w, color)
        self.vline(x,     y,     h, color)
        self.vline(x+w-1, y,     h, color)

    def text(self, string, x, y, color):
        import framebuf
        for ch in string:
            buf = bytearray(8 * 8 * 2)
            fb  = framebuf.FrameBuffer(buf, 8, 8, framebuf.RGB565)
            fb.fill(0)
            fb.text(ch, 0, 0, 0xFFFF)
            for cy in range(8):
                for cx in range(8):
                    idx = (cy * 8 + cx) * 2
                    c = (buf[idx] << 8) | buf[idx+1]
                    if c != 0:
                        px = x + cx
                        py = y + cy
                        if 0 <= px < self.width and 0 <= py < self.height:
                            self.pixel(px, py, color)
            x += 8
            if x + 8 > self.width:
                break

    def ellipse(self, cx, cy, rx, ry, color, fill=False):
        x, y     = 0, ry
        rx2, ry2 = rx*rx, ry*ry
        tworx2   = 2*rx2
        twory2   = 2*ry2
        px, py   = 0, tworx2*y

        def _plot4(x, y):
            if fill:
                self.hline(cx-x, cy+y, 2*x+1, color)
                if y: self.hline(cx-x, cy-y, 2*x+1, color)
            else:
                self.pixel(cx+x, cy+y, color)
                self.pixel(cx-x, cy+y, color)
                self.pixel(cx+x, cy-y, color)
                self.pixel(cx-x, cy-y, color)

        _plot4(x, y)
        p = round(ry2 - rx2*ry + 0.25*rx2)
        while px < py:
            x += 1; px += twory2
            if p < 0:
                p += ry2 + px
            else:
                y -= 1; py -= tworx2
                p += ry2 + px - py
            _plot4(x, y)

        p = round(ry2*(x+0.5)**2 + rx2*(y-1)**2 - rx2*ry2)
        while y > 0:
            y -= 1; py -= tworx2
            if p > 0:
                p += rx2 - py
            else:
                x += 1; px += twory2
                p += rx2 - py + px
            _plot4(x, y)
