const el = id => document.getElementById(id);
const worker = new Worker(new URL('./worker.js', import.meta.url), {type: 'module'});
const ctx = el('lcd').getContext('2d');
let folder = '/', ready = false, audio, playAt = 0;
const send = (type, data = {}) => worker.postMessage({type, ...data});
const sources = new Map(), buttons = [];
function update() {
    const pressed = new Set(sources.values());
    let keys = 0;
    buttons.forEach((button, i) => {
        button.classList.toggle('active', pressed.has(i));
        if (pressed.has(i)) keys |= 1 << i;
    });
    send('keys', {keys});
}
const layout = [
    ['Up', '▲', 29, 64], ['Down', '▼', 30, 90], ['Left', '◀', 16, 77], ['Right', '▶', 43, 77],
    ['A', 'A', 84, 69], ['B', 'B', 74, 84.5], ['Start', 'Start', 63, 61.5], ['Select', 'Select', 50, 61.5]
];
for (const [i, [name, label, x, y]] of layout.entries()) {
    const button = document.createElement('button');
    button.textContent = label;
    button.setAttribute('aria-label', name);
    button.style.left = x + '%';
    button.style.top = y + '%';
    if (i >= 6) button.className = 'small';
    button.onpointerdown = e => {
        button.setPointerCapture(e.pointerId);
        sources.set(e.pointerId, i);
        update();
    };
    button.onlostpointercapture = e => {
        sources.delete(e.pointerId);
        update();
    };
    button.onclick = e => {
        if (e.detail === 0) {
            sources.set('click', i);
            update();
            setTimeout(() => {
                sources.delete('click');
                update();
            }, 80);
        }
    };
    el('pcb').append(button);
    buttons.push(button);
}
const codes = ['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'KeyX', 'KeyZ', 'Enter', 'Escape'];
function keyboard(e, down) {
    const i = codes.indexOf(e.code);
    if (i < 0 || (down && e.code === 'Enter' && e.target.closest('button,input,label'))) return;
    e.preventDefault();
    if (down)
        sources.set(e.code, i);
    else
        sources.delete(e.code);
    update();
}
onkeydown = e => keyboard(e, true);
onkeyup = e => keyboard(e, false);
onblur = () => {
    sources.clear();
    update();
};
el('restart').onclick = () => location.reload();
el('sound').onclick = async () => {
    audio ||= new AudioContext();
    if (el('sound').textContent === 'Mute') {
        send('sound', {enabled: false});
        await audio.suspend();
        el('sound').textContent = 'Enable sound';
    } else {
        await audio.resume();
        send('sound', {enabled: true});
        el('sound').textContent = 'Mute';
    }
};
function play(bytes) {
    if (!audio || audio.state !== 'running') return;
    const pcm = new Int16Array(bytes.buffer);
    if (!pcm.length) return;
    const buffer = audio.createBuffer(1, pcm.length, 21647);
    buffer.getChannelData(0).set(Float32Array.from(pcm, v => v / 32768));
    const source = audio.createBufferSource();
    source.buffer = buffer;
    source.connect(audio.destination);
    if (playAt < audio.currentTime || playAt > audio.currentTime + .2) playAt = audio.currentTime + .035;
    source.start(playAt);
    playAt += buffer.duration;
}
function showDirectory(data) {
    folder = data.folder;
    el('path').textContent = folder;
    el('up').disabled = folder === '/';
    el('files').replaceChildren();
    for (const file of data.entries.sort(
             (a, b) => Number(b.dir) - Number(a.dir) || a.name.localeCompare(b.name))) {
        const li = document.createElement('li');
        if (file.dir) {
            const b = document.createElement('button');
            b.textContent = file.name + '/';
            b.onclick = () => send('list', {folder: folder.replace(/\/$/, '') + '/' + file.name});
            li.append(b);
        } else {
            const label = file.size >= 1024 * 1024
                ? (file.size / (1024 * 1024)).toFixed(1) + ' MB'
                : Math.ceil(file.size / 1024) + ' KB';
            li.textContent = file.name + ' · ' + label;
        }
        el('files').append(li);
    }
    el('status').textContent = '';
}
worker.onmessage = ({data}) => {
    if (data.type === 'frame') {
        ctx.putImageData(new ImageData(new Uint8ClampedArray(data.pixels.buffer), 320, 240), 0, 0);
        if (data.pcm) play(data.pcm);
    } else if (data.type === 'ready') {
        ready = true;
        el('upload').disabled = false;
    } else if (data.type === 'directory')
        showDirectory(data);
    else if (data.type === 'status')
        el('status').textContent = data.text;
    else if (data.type === 'error')
        el('status').textContent = data.text;
};
worker.onerror = e => el('status').textContent = e.message;
el('up').onclick = () => send('list', {folder: folder.slice(0, folder.lastIndexOf('/')) || '/'});
function importFiles(files) {
    if (!ready || !files.length) return;
    el('status').textContent = 'Writing to card…';
    send('put', {folder, files: Array.from(files)});
}
el('upload').onchange = e => {
    importFiles(e.target.files);
    e.target.value = '';
};
el('card').ondragover = e => {
    e.preventDefault();
    el('card').classList.add('drag');
};
el('card').ondragleave = () => el('card').classList.remove('drag');
el('card').ondrop = e => {
    e.preventDefault();
    el('card').classList.remove('drag');
    importFiles(e.dataTransfer.files);
};
send('start');
