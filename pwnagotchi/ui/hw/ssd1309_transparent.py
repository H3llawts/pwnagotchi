import logging
from PIL import Image
from pwnagotchi.ui.hw.base import DisplayImpl
from pwnagotchi.ui.canvas import Canvas

from luma.core.interface.serial import spi
from luma.oled.device import ssd1309

log = logging.getLogger(__name__)

class SSD1309Transparent(DisplayImpl):
    def __init__(self):
        super().__init__()
        self._width = 128
        self._height = 64
        self._display = None
        self._canvas = None

    def layout(self):
        # use default 128x64 layout
        return super().layout()

    def initialize(self):
        from pwnagotchi import config as cfg
        conf = cfg.load_config()
        dconf = conf.get('ui', {}).get('display', {})

        spi_port   = dconf.get('spi_port', 0)
        spi_device = dconf.get('spi_device', 0)  # 0=CE0, 1=CE1
        gpio_dc    = dconf.get('gpio_dc', 25)
        gpio_rst   = dconf.get('gpio_rst', 24)
        spi_speed  = dconf.get('spi_speed', 8000000)
        rotate     = dconf.get('rotate', 0)  # 0/1/2/3

        log.info('Init SSD1309 128x64 transparent OLED on SPI%d.%d', spi_port, spi_device)
        serial = spi(port=spi_port, device=spi_device, gpio_DC=gpio_dc, gpio_RST=gpio_rst, bus_speed_hz=spi_speed)
        self._display = ssd1309(serial, width=self._width, height=self._height, rotate=rotate)
        self._canvas = Canvas(self._width, self._height, '1')
        log.info('SSD1309 ready: %dx%d', self._width, self._height)

    def render(self, img):
        if img.mode != '1':
            img = img.convert('1')
        self._display.display(img)

    def clear(self):
        if self._display:
            blank = Image.new('1', (self._width, self._height), 0)
            self._display.display(blank)

    @property
    def width(self): return self._width
    @property
    def height(self): return self._height

def display():
    return SSD1309Transparent()
