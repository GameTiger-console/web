#pragma once

#include "engine/framebuffer.h"

class Display {
    FrameBuffer frameBuffer{DISPLAY_WIDTH, DISPLAY_HEIGHT};
    const PictureFormat *picture = nullptr;

  public:
    void clear(Color color) { frameBuffer.clear(color); }
    void fillRect(Rect2 rect, const Color &color, uint8_t alpha = 255) {
        frameBuffer.fillRect(rect, color, alpha);
    }
    void setPixel(Vec2 point, const Color &color, uint8_t alpha = 255) {
        frameBuffer.setPixel(point, color, alpha);
    }
    void rect(Rect2 rect, const Color &color, uint8_t alpha = 255) { frameBuffer.rect(rect, color, alpha); }
    const Area &getArea() { return frameBuffer.getArea(); }
    Color *getRow(int y) { return frameBuffer.getRow(y); }
    Color *getLine(int line) { return frameBuffer.getLine(line) + picture->padding; }
    bool hasPicture() const { return picture != nullptr; }

    uint8_t *startPicture(const PictureFormat &format, size_t *freeSize) {
        picture = &format;
        Area overlay = {format.x + format.width, 0, DISPLAY_WIDTH, 24};
        return frameBuffer.startPicture(format.pixels, format.lines, overlay, freeSize);
    }
    void endPicture() {
        picture = nullptr;
        frameBuffer.endPicture();
    }

    // Expand each source row once, including the SDK's 3:5 Game Boy scaling.
    void present(uint32_t *rgba) {
        const Area &overlay = getArea();
        for (int y = 0; y < DISPLAY_HEIGHT; y++) {
            const Color *ui = y >= overlay.top && y < overlay.bottom ? getRow(y) : nullptr;
            const Color *game =
                picture ? frameBuffer.getSentLine(((y + 1) * picture->lines - 1) / DISPLAY_HEIGHT) : nullptr;
            for (int x = 0; x < DISPLAY_WIDTH; x++) {
                Color color = BLACKCOLOR;
                if (ui && x >= overlay.left && x < overlay.right)
                    color = ui[x];
                else if (game && x >= picture->x && x < picture->x + picture->width) {
                    const int column = x - picture->x;
                    color = game[picture->isStretched ? column / 5 * 3 + (column % 5 + 1) / 2 : column];
                }
                unsigned r = color.Colors.red, g = color.Colors.green, b = color.Colors.blue;
                *rgba++ =
                    0xff000000 | ((b << 3 | b >> 2) << 16) | ((g << 2 | g >> 4) << 8) | (r << 3 | r >> 2);
            }
        }
    }
};
