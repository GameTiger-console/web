# CC0-1.0
from gametiger import *

class Buttons(Game):
    def on_start(self):
        self.label = "Press a button"

    def on_key(self, key):
        self.label = "Key " + str(key)

    def on_draw(self, screen):
        screen.clear(0x102129)
        screen.text("GameTiger input test", 20, 70, color=0x88E5B0)
        screen.text(self.label, 20, 112, color=0xFFFFFF)

run(Buttons)
