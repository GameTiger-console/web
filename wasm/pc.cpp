#include "drivers/keyboard.h"
#include "engine/theme.h"
#include "src/disklist.h"
#include "src/picture.h"
#include "src/storage.h"
#include "src/textfont.h"
#include <array>
#include <memory>
#include <vector>
extern "C" {
#include "tiny386/host.h"
#include "tiny386/pc.h"
}

// Only allocate guest memory that the computer touches.
using Page = std::array<uint8_t, 16384>;
static std::vector<std::unique_ptr<Page>> ram;
static x86::Storage disk;
extern "C" {
guest_window guest_reads[GUEST_WINDOWS], guest_writes[GUEST_WINDOWS];
void guest_init() {
    ram.clear();
    ram.resize((GUEST_RAM_SIZE + VGA_RAM_SIZE) / sizeof(Page));
    for (unsigned i = 0; i < GUEST_WINDOWS; i++)
        guest_reads[i].page = guest_writes[i].page = ~0u;
}
uint8_t *guest_find(uint32_t address, int write) {
    auto &page = ram.at(address / sizeof(Page));
    if (!page)
        page = std::make_unique<Page>();
    auto &window = (write ? guest_writes : guest_reads)[address / GUEST_PAGE % GUEST_WINDOWS];
    window.page = address / GUEST_PAGE;
    window.data = page->data() + ((address % sizeof(Page)) & ~(GUEST_PAGE - 1));
    return window.data + address % GUEST_PAGE;
}
uint32_t host_disk_sectors() { return disk.sectors(); }
bool host_disk_read(uint32_t sector, uint8_t *data, uint32_t count) { return disk.read(sector, data, count); }
bool host_disk_write(uint32_t sector, const uint8_t *data, uint32_t count) {
    return disk.write(sector, data, count);
}
}

class PcScreen : public Screen {
    x86::DiskEntry disks[200];
    int selected = 0, count = 0;
    PC *pc = nullptr;
    x86::Display vga;
    x86::Picture picture{vga};
    const char *error = nullptr;
    static constexpr uint8_t scan[] = {103, 108, 105, 106, 28, 14, 57};

  public:
    PcScreen(ReturnCallback back, HighScoreCallback score, uint8_t option)
        : Screen(X86SCREEN, back, score, option) {
        if (disk.mount())
            count = x86::listDisks(disks, 200, selected);
        else
            error = "Cannot read card";
    }
    ~PcScreen() {
        disk.closeDisk();
        ram.clear();
    }
    bool isFullScreen() const override { return pc != nullptr; }
    void keyPressed(uint8_t key) override {
        if (key == KEY_SELECT || (!pc && key == KEY_B)) {
            returnCallBack(screenId, 1);
            return;
        }
        if (pc) {
            if (key < 7)
                ps2_put_keycode(pc->kbd, 1, scan[key]);
            return;
        }
        if (!count)
            return;
        if (key == KEY_UP && selected > 0)
            --selected;
        if (key == KEY_DOWN && selected + 1 < count)
            ++selected;
        if (key != KEY_A)
            return;
        char name[256];
        error = x86::checkDisk(disks[selected], name, sizeof name);
        if (error)
            return;
        if (!disk.openDisk(name)) {
            error = "Could not open disk";
            return;
        }
        x86::rememberDisk(name);
        guest_init();
        pc = pc_new(disk.isCd() ? PC_CD : disk.isFloppy() ? PC_FLOPPY : PC_HARD_DISK);
        vga.attach(pc->vga);
    }
    void keyReleased(uint8_t key) override {
        if (pc && key < 7)
            ps2_put_keycode(pc->kbd, 0, scan[key]);
    }
    void update(uint16_t delta) override {
        if (!pc)
            return;
        for (unsigned i = 0; i < delta * 4u; i++) {
            if (pc_idle(pc))
                pc_wait(pc, 250);
            pc_step(pc, 1000);
        }
        if (pc->shutdown_state == 8 || (disk.isChanged() && !disk.sync()))
            returnCallBack(screenId, 1);
    }
    void draw(Display *lcd) override {
        if (!pc) {
            lcd->clear(THEME_BACKGROUND);
            drawTitle(lcd, "PC disks");
            if (!count || error)
                drawText(lcd, smallFont, error ? error : "Copy a disk image to /x86/disks", 12, 90,
                         THEME_TEXT);
            else
                for (int i = std::max(0, selected - 3), y = 42; i < count && y < 200; i++, y += 24)
                    drawText(lcd, normalFont, disks[i].title, 12, y,
                             i == selected ? THEME_HIGHLIGHT : THEME_TEXT);
            drawKeyHints(lcd, {{"A", "Boot"}, {"B", "Back"}});
        } else if (vga.isText()) {
            lcd->clear(BLACKCOLOR);
            for (int y = 0; y < std::min(vga.rows(), 28); y++) {
                uint16_t cells[80];
                vga.readRow(y, cells);
                for (int x = 0; x < 80; x++) {
                    uint8_t c = cells[x];
                    if (c <= 32 || c >= 127)
                        continue;
                    uint32_t bits = textFont[c - 32];
                    for (int row = 0; row < 7; row++)
                        for (int col = 0; col < 3; col++)
                            if (bits & (1u << (20 - row * 3 - col)))
                                lcd->getRow(y * 8 + row)[x * 4 + col] = WHITECOLOR;
                }
            }
        } else if (picture.begin()) {
            for (int y = 0; y < 240; y++)
                if (picture.isLineChanged(y))
                    picture.compose(y, reinterpret_cast<uint16_t *>(lcd->getRow(y)));
        }
    }
};
Screen *createPc(ReturnCallback back, HighScoreCallback score, uint32_t, uint8_t option) {
    return new PcScreen(back, score, option);
}
