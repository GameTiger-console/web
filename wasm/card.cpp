#include "drivers/saveflash.h"
#include "drivers/sdcard.h"
#include "engine/applink.h"
#include "engine/storage.h"
#include "fatfs/ff.h"
#include <cstring>
#include <emscripten.h>
#include <cstdlib>

constexpr uint32_t sectors = 2097152; // 1 GiB
EM_JS(int, transfer, (int write, int flash, double offset, uint8_t *data, int size), {
    const file = flash ? Module.flash : Module.card;
    const bytes = HEAPU8.subarray(data, data + size);
    return write ? file.write(bytes, {at : offset}) : file.read(bytes, {at : offset});
});
bool sdInit() { return true; }
uint32_t sdGetSectorCount() { return sectors; }
bool sdRead(uint32_t sector, uint8_t *data, uint32_t count) {
    return sector <= sectors && count <= sectors - sector &&
           transfer(0, 0, double(sector) * 512.0, data, count * 512) == count * 512;
}
bool sdWrite(uint32_t sector, const uint8_t *data, uint32_t count) {
    return sector <= sectors && count <= sectors - sector &&
           transfer(1, 0, double(sector) * 512.0, const_cast<uint8_t *>(data), count * 512) == count * 512;
}
void sdStartReadAhead() {}
void sdStopReadAhead() {}
bool sdReadAhead(uint32_t sector, uint8_t *data, uint32_t count) { return sdRead(sector, data, count); }

static uint8_t saves[SAVE_AREA_SIZE + GAME_SAVE_AREA_SIZE];
static uint8_t slot[ROM_AREA_SIZE];
static AppBundle bundle{};
const AppBundle *readAppBundle() { return &bundle; }
const uint8_t *readFlash(uint32_t) { return nullptr; }
const uint32_t *readOldHighScores() { return nullptr; }
const uint8_t *getRomAddress() { return slot; }
const uint8_t *readRomFlash(int sector) { return slot + sector * SAVE_SECTOR_SIZE; }
void eraseRomBlock(int block) { memset(slot + block * ROM_BLOCK_SIZE, 255, ROM_BLOCK_SIZE); }
void writeRomSector(int sector, const uint8_t *data) {
    memcpy(slot + sector * SAVE_SECTOR_SIZE, data, SAVE_SECTOR_SIZE);
}
static void changeSave(int offset, const uint8_t *data, int size) {
    if (data)
        memcpy(saves + offset, data, size);
    else
        memset(saves + offset, 255, size);
    if (transfer(1, 1, offset, saves + offset, size) != size)
        abort();
}
const uint8_t *readSavePage(int page) { return saves + page * SAVE_PAGE_SIZE; }
const uint8_t *readGameSector(int sector) { return saves + SAVE_AREA_SIZE + sector * SAVE_SECTOR_SIZE; }
void writeSavePage(int page, const uint8_t *data) { changeSave(page * SAVE_PAGE_SIZE, data, SAVE_PAGE_SIZE); }
void eraseSaveSector(int sector) { changeSave(sector * SAVE_SECTOR_SIZE, nullptr, SAVE_SECTOR_SIZE); }
void writeGamePage(int sector, int page, const uint8_t *data) {
    changeSave(SAVE_AREA_SIZE + sector * SAVE_SECTOR_SIZE + page * SAVE_PAGE_SIZE, data, SAVE_PAGE_SIZE);
}
void eraseGameSector(int sector) {
    changeSave(SAVE_AREA_SIZE + sector * SAVE_SECTOR_SIZE, nullptr, SAVE_SECTOR_SIZE);
}

extern "C" EMSCRIPTEN_KEEPALIVE int mountCard(int fresh) {
    memset(saves, 255, sizeof saves);
    transfer(0, 1, 0, saves, sizeof saves);
    if (fresh) {
        BYTE work[4096];
        MKFS_PARM format = {FM_FAT32, 0, 0, 0, 0};
        if (f_mkfs("", &format, work, sizeof work) != FR_OK)
            return 0;
    }
    return openStorage() == STORAGE_READY;
}
extern "C" EMSCRIPTEN_KEEPALIVE int makeDir(const char *path) { return f_mkdir(path); }
extern "C" EMSCRIPTEN_KEEPALIVE int putFile(const char *path, const uint8_t *bytes, unsigned size) {
    FIL file;
    FRESULT result = f_open(&file, path, FA_WRITE | FA_CREATE_NEW);
    if (result != FR_OK)
        return result;
    UINT written = 0;
    result = f_write(&file, bytes, size, &written);
    const FRESULT closed = f_close(&file);
    if (result == FR_OK && written == size && closed == FR_OK)
        return FR_OK;
    f_unlink(path);
    return result == FR_OK ? FR_DISK_ERR : result;
}
static FIL uploadFile;
static bool uploadOpen = false;
static char uploadPath[512];

extern "C" EMSCRIPTEN_KEEPALIVE int beginPut(const char *path) {
    if (uploadOpen) {
        f_close(&uploadFile);
        f_unlink(uploadPath);
        uploadOpen = false;
    }
    if (strlen(path) >= sizeof uploadPath)
        return FR_INVALID_NAME;
    FRESULT result = f_open(&uploadFile, path, FA_WRITE | FA_CREATE_NEW);
    if (result != FR_OK)
        return result;
    strcpy(uploadPath, path);
    uploadOpen = true;
    return FR_OK;
}
extern "C" EMSCRIPTEN_KEEPALIVE int writePut(const uint8_t *bytes, unsigned size) {
    if (!uploadOpen)
        return FR_INVALID_OBJECT;
    UINT written = 0;
    FRESULT result = f_write(&uploadFile, bytes, size, &written);
    if (result == FR_OK && written == size)
        return FR_OK;
    f_close(&uploadFile);
    f_unlink(uploadPath);
    uploadOpen = false;
    return result == FR_OK ? FR_DISK_ERR : result;
}
extern "C" EMSCRIPTEN_KEEPALIVE int endPut(int commit) {
    if (!uploadOpen)
        return FR_OK;
    FRESULT closed = f_close(&uploadFile);
    uploadOpen = false;
    if (!commit || closed != FR_OK) {
        f_unlink(uploadPath);
        return commit ? closed : FR_OK;
    }
    return FR_OK;
}
EM_JS(void, entry, (const char *name, int dir, double size),
      { Module.entries.push({name : UTF8ToString(name), dir : !!dir, size}); });
extern "C" EMSCRIPTEN_KEEPALIVE int listDir(const char *path) {
    DIR directory;
    FRESULT result = f_opendir(&directory, path);
    if (result != FR_OK)
        return result;
    FILINFO info;
    while ((result = f_readdir(&directory, &info)) == FR_OK && info.fname[0])
        entry(info.fname, info.fattrib & AM_DIR, info.fsize);
    f_closedir(&directory);
    return result;
}
