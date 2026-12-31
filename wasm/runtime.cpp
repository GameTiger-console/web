#include "engine/image.h"
#include "drivers/battery.h"
#include "drivers/keyboard.h"
#include "drivers/usbstorage.h"
#include "engine/batteryicon.h"
#include "engine/savedata.h"
#include "engine/sound.h"
#include "generated/menuSprite.h"
#include "screens/aboutscreen.h"
#include "screens/menuscreen.h"
#include <emscripten.h>
#include <memory>
#include "screens/registry.h"
#include "screens/romlistscreen.h"
#include "screens/settingsscreen.h"
#include "screens/splashscreen.h"

Image listSprite(Size2(menuSpriteWidth, menuSpriteHeight), menuSpritePaletteColors, menuSpritePaletteAlphas,
                 menuSpritePixelData, menuSpriteSpriteData);

template <const CardGameKind &kind>
static Screen *library(ReturnCallback back, HighScoreCallback score, uint32_t best, uint8_t option) {
    return new RomListScreen(kind, back, score, best, option);
}
template <class T>
static Screen *create(ReturnCallback back, HighScoreCallback score, uint32_t best, uint8_t option) {
    return new T(back, score, best, option);
}
Screen *createPc(ReturnCallback, HighScoreCallback, uint32_t, uint8_t);
const ScreenInfo screenRegistry[] = {
    {PYTHONSCREEN, "Python", "Scripts on the SD card", 2, library<pythonGames>},
    {GAMEBOYSCREEN, "Game Boy", "Game Boy cartridges", 3, library<gameBoyGames>},
    {NESSCREEN, "NES", "NES cartridges", 4, library<nesGames>},
    {VIDEOSCREEN, "Media", "Videos on the SD card", 5, library<videoFiles>},
    {X86SCREEN, "PC Emulator", "Boot a disk image", 6, createPc},
    {SETTINGSSCREEN, "Settings", "Sound and storage", 0, create<SettingsScreen>},
    {ABOUTSCREEN, "About", "Who made this", 1, create<AboutScreen>}};
const uint8_t screenCount = sizeof screenRegistry / sizeof *screenRegistry, homeScreenCount = screenCount;
int8_t findScreen(uint8_t id) {
    for (int i = 0; i < screenCount; i++)
        if (screenRegistry[i].id == id)
            return i;
    return -1;
}
timetype getTime() { return uint32_t(uint64_t(emscripten_get_now())); }
uint32_t time_us_32() { return uint32_t(uint64_t(emscripten_get_now() * 1000)); }
uint16_t getTimeDiffMS(timetype start) { return getTime() - start; }
size_t getFreeMemory() { return 1024 * 1024; }
Battery::Battery() = default;
Battery &Battery::instance() {
    static Battery battery;
    return battery;
}
bool Battery::isAttached() { return false; }
bool Battery::isUsbConnected() { return true; }
bool Battery::isCharging() { return false; }
float Battery::getVoltage() { return 0; }
uint8_t Battery::getLevel() { return 0; }
bool startUsbStorage() { return true; }
void stopUsbStorage() {}
UsbStorageState getUsbStorageState() { return USB_STORAGE_EJECTED; }

static Display display;
static std::unique_ptr<Screen> screen;
static int requested = -1, previousKeys = 0;
static uint8_t option;
static timetype lastRepeat;
static void back(int8_t id, uint8_t value) {
    requested = id;
    option = value;
}
static void highScore(uint32_t score) { saveHighScore(screen->screenId, score); }
bool isKeyDown(uint8_t key) { return previousKeys & (1 << key); }

extern "C" EMSCRIPTEN_KEEPALIVE void boot() {
    loadSaveData();
    setVolume(getSettings().volume);
    setMusicEnabled(getSettings().music);
    screen.reset(new SplashScreen(back, highScore, 0, 1));
}
extern "C" EMSCRIPTEN_KEEPALIVE uint32_t *frame(unsigned delta, int keys) {
    screen->update(delta);
    const bool repeat = getTimeDiffMS(lastRepeat) >= KEY_REPEAT_MS;
    if (repeat)
        lastRepeat = getTime();
    int changed = keys ^ previousKeys;
    previousKeys = keys;
    for (int i = 0; i < KEY_COUNT; i++) {
        if (changed & (1 << i)) {
            if (isKeyDown(i))
                screen->keyPressed(i);
            else
                screen->keyReleased(i);
        } else if (repeat && isKeyDown(i))
            screen->keyDown(i);
    }
    screen->draw(&display);
    if (!screen->isFullScreen())
        drawBatteryIcon(&display);
    static uint32_t pixels[DISPLAY_HEIGHT * DISPLAY_WIDTH];
    display.present(pixels);
    if (requested >= 0) {
        int index = findScreen(requested);
        bool open = index >= 0 && requested != screen->screenId;
        screen.reset();
        screen.reset(open ? screenRegistry[index].create(back, highScore, getHighScore(requested), option)
                          : new MenuScreen(back, highScore, index >= 0 ? index : 0));
        requested = -1;
    }
    return pixels;
}
extern "C" EMSCRIPTEN_KEEPALIVE int16_t *samples(int count) {
    static int16_t buffer[2048];
    if (count <= 0 || count > 2048)
        return nullptr;
    for (int offset = 0; offset < count;) {
        int chunk = count - offset;
        if (chunk > 128)
            chunk = 128;
        mixSound(buffer + offset, chunk);
        offset += chunk;
    }
    return buffer;
}
