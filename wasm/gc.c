#include "py/gc.h"
#include <emscripten.h>

static void scan(void *start, void *end) {
    gc_collect_root(start, ((uintptr_t)end - (uintptr_t)start) / sizeof(void *));
}

void gc_helper_collect_regs_and_stack(void) {
    emscripten_scan_stack(scan);
    emscripten_scan_registers(scan);
}
