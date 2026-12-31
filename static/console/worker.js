import createConsole from './console.mjs';

const CARD_SIZE = 1024 * 1024 * 1024; // 1 GiB
const CHUNK_SIZE = 1024 * 1024; // 1 MiB
let core, keys = 0, pressed = 0, folder = '/', clock, sound = false, sampleCarry = 0;
const post = (type, data = {}) => postMessage({type, ...data});
const report = error => post('error', {text: String(error.message || error)});
function check(result) {
    if (result)
        throw Error(result === 8 ? 'A file with this name already exists.' : 'SD card error ' + result);
}
function list() {
    core.entries = [];
    check(core.ccall('listDir', 'number', ['string'], [folder]));
    post('directory', {folder, entries: core.entries});
}
function put(path, bytes) {
    const ptr = core._malloc(bytes.length || 1);
    if (!ptr) throw Error('Insufficient memory for this file.');
    try {
        core.HEAPU8.set(bytes, ptr);
        check(core.ccall('putFile', 'number', ['string', 'number', 'number'], [path, ptr, bytes.length]));
    } finally {
        core._free(ptr);
    }
}
async function putFileStream(path, file) {
    const chunkSize = Math.min(CHUNK_SIZE, file.size || 1);
    const ptr = core._malloc(chunkSize);
    if (!ptr) throw Error('Insufficient memory for this file.');
    let opened = false;
    try {
        check(core.ccall('beginPut', 'number', ['string'], [path]));
        opened = true;
        for (let offset = 0; offset < file.size; offset += CHUNK_SIZE) {
            const slice = new Uint8Array(await file.slice(offset, offset + CHUNK_SIZE).arrayBuffer());
            core.HEAPU8.set(slice, ptr);
            check(core.ccall('writePut', 'number', ['number', 'number'], [ptr, slice.length]));
            if (file.size >= CHUNK_SIZE) {
                const pct = Math.min(100, Math.round((offset + slice.length) * 100 / file.size));
                post('status', {text: `Writing ${file.name}… ${pct}%`});
            }
        }
        opened = false;
        check(core.ccall('endPut', 'number', ['number'], [1]));
    } catch (error) {
        if (opened) core.ccall('endPut', 'number', ['number'], [0]);
        throw error;
    } finally {
        core._free(ptr);
    }
}
async function start() {
    if (!navigator.storage?.getDirectory)
        throw Error(
            'This browser needs origin-private file storage. Open the console over HTTPS or localhost.');
    const root = await navigator.storage.getDirectory();
    const dir = await root.getDirectoryHandle('gametiger-v3', {create: true});
    const handle = async name => {
        try {
            return await (await dir.getFileHandle(name, {create: true})).createSyncAccessHandle();
        } catch (error) {
            if (error.name === 'NoModificationAllowedError')
                throw Error('Close the other GameTiger tab and restart to open this card.');
            throw error;
        }
    };
    core = await createConsole();
    core.card = await handle('card.img');
    core.flash = await handle('settings.bin');
    const fresh = core.card.getSize() !== CARD_SIZE;
    if (fresh) core.card.truncate(CARD_SIZE);
    // Initialise erased flash before sparse writes can introduce zero-filled gaps.
    if (!core.flash.getSize()) core.flash.write(new Uint8Array(65536 + 1114112).fill(255));
    if (!core._mountCard(fresh)) throw Error('Could not mount the GameTiger card.');
    if (fresh) {
        for (const path of ['/python', '/roms', '/videos', '/apps', '/saves', '/x86', '/x86/disks'])
            check(core.ccall('makeDir', 'number', ['string'], [path]));
        const response = await fetch('./buttons.py');
        if (!response.ok) throw Error('Could not load the starter script.');
        put('/python/buttons.py', new Uint8Array(await response.arrayBuffer()));
        core.card.flush();
    }
    core._boot();
    list();
    clock = performance.now();
    post('ready');
    tick();
}
let queue = Promise.resolve();
function enqueue(fn) {
    queue = queue.then(fn).catch(report);
}
async function tick() {
    enqueue(async () => {
        const now = performance.now();
        const dt = Math.max(1, Math.min(50, now - clock));
        const delta = Math.round(dt);
        clock = now;
        const sampledKeys = keys | pressed;
        pressed = 0;
        const ptr =
            await core.ccall('frame', 'number', ['number', 'number'], [delta, sampledKeys], {async: true});
        const pixels = core.HEAPU8.slice(ptr, ptr + 320 * 240 * 4);
        sampleCarry += dt * 21647 / 1000;
        const count = Math.min(2048, Math.floor(sampleCarry));
        sampleCarry -= count;
        const samples = count > 0 ? core._samples(count) : 0;
        const pcm = sound && samples ? core.HEAPU8.slice(samples, samples + count * 2) : null;
        postMessage({type: 'frame', pixels, pcm}, pcm ? [pixels.buffer, pcm.buffer] : [pixels.buffer]);
        setTimeout(tick, Math.max(0, 16.742 - (performance.now() - now)));
    });
}
onmessage = ({data}) => {
    if (data.type === 'start') return enqueue(start);
    if (data.type === 'keys') {
        pressed |= data.keys & ~keys;
        keys = data.keys;
        return;
    }
    if (data.type === 'sound') {
        sound = data.enabled;
        return;
    }
    enqueue(async () => {
        if (data.type === 'list') folder = data.folder;
        if (data.type === 'put') {
            for (const file of data.files) {
                if (file.size > CARD_SIZE) throw Error('File exceeds the card capacity.');
                if (/[\\/:]/.test(file.name)) throw Error('Invalid file name.');
                await putFileStream(data.folder.replace(/\/$/, '') + '/' + file.name, file);
                core.card.flush();
            }
        }
        list();
    });
};
