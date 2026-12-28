"use strict";

const SCREEN_WIDTH = 160;
const SCREEN_HEIGHT = 144;
const AUDIO_FRAMES = 4096;
const AUDIO_LATENCY_SEC = 0.1;
const MAX_UPDATE_SEC = 5 / 60;
const CPU_TICKS_PER_SECOND = 4194304;
const EVENT_NEW_FRAME = 1;
const EVENT_AUDIO_BUFFER_FULL = 2;
const EVENT_UNTIL_TICKS = 4;

const KEY_MAP = {
  ArrowUp: "up",
  KeyW: "up",
  ArrowDown: "down",
  KeyS: "down",
  ArrowLeft: "left",
  KeyA: "left",
  ArrowRight: "right",
  KeyD: "right",
  KeyZ: "a",
  KeyJ: "a",
  KeyX: "b",
  KeyK: "b",
  Enter: "start",
  ShiftLeft: "select",
  ShiftRight: "select",
  Backspace: "select",
  KeyP: "select",
};

const els = {
  canvas: document.getElementById("screen"),
  overlay: document.getElementById("screen-overlay"),
  powerLed: document.getElementById("power-led"),
  statusPill: document.getElementById("status-pill"),
  btnPause: document.getElementById("btn-pause"),
  btnReset: document.getElementById("btn-reset"),
  btnMute: document.getElementById("btn-mute"),
  btnClearSave: document.getElementById("btn-clear-save"),
  btnDownload: document.getElementById("btn-download"),
  gameGrid: document.getElementById("game-grid"),
  gameCount: document.getElementById("game-count"),
  detailsPanel: document.getElementById("details-panel"),
  detailTitle: document.getElementById("detail-title"),
  detailMeta: document.getElementById("detail-meta"),
  detailRepo: document.getElementById("detail-repo"),
  detailSummary: document.getElementById("detail-summary"),
  detailControlsWrap: document.getElementById("detail-controls-wrap"),
  detailControls: document.getElementById("detail-controls"),
};

const ctx2d = els.canvas.getContext("2d");
const imageData = ctx2d.createImageData(SCREEN_WIDTH, SCREEN_HEIGHT);

let binjgbPromise = null;
let audioCtx = null;
let emulator = null;
let catalog = [];
let currentGame = null;
let muted = false;

function makeWasmBuffer(mod, ptr, size) {
  return new Uint8Array(mod.HEAP8.buffer, ptr, size);
}

function getBinjgb() {
  if (!binjgbPromise) {
    binjgbPromise = Binjgb({
      locateFile: (path) => `vendor/binjgb/${path}`,
    });
  }
  return binjgbPromise;
}

function ensureAudioContext() {
  if (!audioCtx) {
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (AudioCtx) {
      audioCtx = new AudioCtx();
    }
  }
  if (audioCtx && audioCtx.state === "suspended") {
    audioCtx.resume().catch(() => {});
  }
  return audioCtx;
}

function saveKey(slug) {
  return `chromatic-club-sram:${slug}`;
}

function loadSavedRam(slug) {
  try {
    const b64 = localStorage.getItem(saveKey(slug));
    if (!b64) return null;
    const bin = atob(b64);
    const arr = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) arr[i] = bin.charCodeAt(i);
    return arr;
  } catch {
    return null;
  }
}

function persistRam(slug, bytes) {
  try {
    let bin = "";
    for (let i = 0; i < bytes.length; i++) bin += String.fromCharCode(bytes[i]);
    localStorage.setItem(saveKey(slug), btoa(bin));
  } catch {
    // Ignore quota or storage restrictions.
  }
}

class ClubEmulator {
  constructor(mod, romBuffer, slug) {
    this.mod = mod;
    this.slug = slug;
    this.paused = false;
    this.rafId = 0;
    this.lastSec = 0;
    this.audioStartSec = 0;
    this.saveDirty = false;
    this.lastSaveMs = 0;

    const size = (romBuffer.byteLength + 0x7fff) & ~0x7fff;
    this.romPtr = mod._malloc(size);
    const romView = makeWasmBuffer(mod, this.romPtr, size);
    romView.fill(0);
    romView.set(new Uint8Array(romBuffer));

    const sampleRate = audioCtx ? audioCtx.sampleRate : 44100;
    this.e = mod._emulator_new_simple(this.romPtr, size, sampleRate, AUDIO_FRAMES, 1);
    if (!this.e) {
      mod._free(this.romPtr);
      throw new Error("Could not load ROM.");
    }

    this.frameBuffer = makeWasmBuffer(
      mod,
      mod._get_frame_buffer_ptr(this.e),
      mod._get_frame_buffer_size(this.e)
    );
    this.audioBuffer = makeWasmBuffer(
      mod,
      mod._get_audio_buffer_ptr(this.e),
      mod._get_audio_buffer_capacity(this.e)
    );

    const saved = loadSavedRam(slug);
    if (saved) this.loadExtRam(saved);

    this.joypadSetters = {
      up: (v) => mod._set_joyp_up(this.e, v ? 1 : 0),
      down: (v) => mod._set_joyp_down(this.e, v ? 1 : 0),
      left: (v) => mod._set_joyp_left(this.e, v ? 1 : 0),
      right: (v) => mod._set_joyp_right(this.e, v ? 1 : 0),
      a: (v) => mod._set_joyp_A(this.e, v ? 1 : 0),
      b: (v) => mod._set_joyp_B(this.e, v ? 1 : 0),
      start: (v) => mod._set_joyp_start(this.e, v ? 1 : 0),
      select: (v) => mod._set_joyp_select(this.e, v ? 1 : 0),
    };
  }

  withFileData(fileDataPtr, cb) {
    const buf = makeWasmBuffer(
      this.mod,
      this.mod._get_file_data_ptr(fileDataPtr),
      this.mod._get_file_data_size(fileDataPtr)
    );
    try {
      return cb(fileDataPtr, buf);
    } finally {
      this.mod._file_data_delete(fileDataPtr);
    }
  }

  loadExtRam(bytes) {
    this.withFileData(this.mod._ext_ram_file_data_new(this.e), (ptr, buf) => {
      if (buf.length === bytes.length) {
        buf.set(bytes);
        this.mod._emulator_read_ext_ram(this.e, ptr);
      }
    });
  }

  saveExtRam() {
    this.withFileData(this.mod._ext_ram_file_data_new(this.e), (ptr, buf) => {
      this.mod._emulator_write_ext_ram(this.e, ptr);
      persistRam(this.slug, buf);
    });
  }

  setButton(name, pressed) {
    const fn = this.joypadSetters[name];
    if (fn) fn(pressed);
  }

  pushAudio() {
    if (muted || !audioCtx || audioCtx.state !== "running") return;
    const now = audioCtx.currentTime;
    const target = now + AUDIO_LATENCY_SEC;
    if (!this.audioStartSec || this.audioStartSec < now) {
      this.audioStartSec = target;
    }
    const buffer = audioCtx.createBuffer(2, AUDIO_FRAMES, audioCtx.sampleRate);
    const ch0 = buffer.getChannelData(0);
    const ch1 = buffer.getChannelData(1);
    const gain = 0.45 / 255;
    for (let i = 0; i < AUDIO_FRAMES; i++) {
      ch0[i] = (this.audioBuffer[2 * i] - 128) * gain;
      ch1[i] = (this.audioBuffer[2 * i + 1] - 128) * gain;
    }
    const src = audioCtx.createBufferSource();
    src.buffer = buffer;
    src.connect(audioCtx.destination);
    src.start(this.audioStartSec);
    this.audioStartSec += AUDIO_FRAMES / audioCtx.sampleRate;
  }

  pollGamepad() {
    const pads = navigator.getGamepads ? navigator.getGamepads() : [];
    const gp = pads && pads[0];
    if (!gp) return;
    const axisX = gp.axes[0] || 0;
    const axisY = gp.axes[1] || 0;
    const btn = (i) => Boolean(gp.buttons[i] && gp.buttons[i].pressed);
    this.setButton("up", btn(12) || axisY < -0.45);
    this.setButton("down", btn(13) || axisY > 0.45);
    this.setButton("left", btn(14) || axisX < -0.45);
    this.setButton("right", btn(15) || axisX > 0.45);
    this.setButton("a", btn(0) || btn(1));
    this.setButton("b", btn(2) || btn(3));
    this.setButton("select", btn(8));
    this.setButton("start", btn(9));
  }

  step = (ms) => {
    this.rafId = requestAnimationFrame(this.step);
    if (this.paused) return;

    this.pollGamepad();
    const sec = ms / 1000;
    const deltaSec = Math.min(Math.max(sec - (this.lastSec || sec), 0), MAX_UPDATE_SEC);
    this.lastSec = sec;

    const untilTicks = this.mod._emulator_get_ticks_f64(this.e) + deltaSec * CPU_TICKS_PER_SECOND;
    let guard = 0;
    while (guard++ < 10000) {
      const event = this.mod._emulator_run_until_f64(this.e, untilTicks);
      if (event & EVENT_NEW_FRAME) {
        imageData.data.set(this.frameBuffer);
        ctx2d.putImageData(imageData, 0, 0);
      }
      if (event & EVENT_AUDIO_BUFFER_FULL) {
        this.pushAudio();
      }
      if (event & EVENT_UNTIL_TICKS) {
        break;
      }
    }

    if (this.mod._emulator_was_ext_ram_updated(this.e)) {
      this.saveDirty = true;
    }
    if (this.saveDirty && ms - this.lastSaveMs > 1500) {
      this.saveExtRam();
      this.saveDirty = false;
      this.lastSaveMs = ms;
    }
  };

  start() {
    this.lastSec = 0;
    this.rafId = requestAnimationFrame(this.step);
  }

  destroy() {
    cancelAnimationFrame(this.rafId);
    if (this.saveDirty) this.saveExtRam();
    this.mod._emulator_delete(this.e);
    this.mod._free(this.romPtr);
  }
}

function setStatus(text, powered) {
  els.statusPill.textContent = text;
  els.powerLed.classList.toggle("on", Boolean(powered));
}

function updateToolbar(enabled) {
  els.btnPause.disabled = !enabled;
  els.btnReset.disabled = !enabled;
  els.btnMute.disabled = !enabled;
  els.btnClearSave.disabled = !enabled;
  els.btnPause.textContent = emulator && emulator.paused ? "Resume" : "Pause";
  els.btnMute.textContent = muted ? "Sound: Off" : "Sound: On";
}

function renderDetails(game) {
  els.detailsPanel.hidden = false;
  els.detailTitle.textContent = game.title;
  const authorHtml = game.authorUrl
    ? `<a href="${game.authorUrl}" target="_blank" rel="noopener">${game.author}</a>`
    : game.author;
  const lang = game.language ? ` · ${game.language}` : "";
  const kb = Math.round(game.romSize / 1024);
  els.detailMeta.innerHTML = `By ${authorHtml}${lang} · ${kb} KB`;
  els.detailRepo.href = game.repoUrl;
  els.detailSummary.textContent = game.summary;

  if (game.controls && game.controls.length) {
    els.detailControlsWrap.hidden = false;
    els.detailControls.innerHTML = game.controls
      .map((c) => `<tr><td>${escapeHtml(c.button)}</td><td>${escapeHtml(c.action)}</td></tr>`)
      .join("");
  } else {
    els.detailControlsWrap.hidden = true;
  }

  els.btnDownload.href = game.rom;
  els.btnDownload.download = game.romName;
  els.btnDownload.style.display = "inline-flex";
}

function escapeHtml(str) {
  return String(str)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

async function launchGame(game, updateHash = true) {
  currentGame = game;
  if (updateHash && location.hash !== `#${game.slug}`) {
    history.replaceState(null, "", `#${game.slug}`);
  }
  document.querySelectorAll(".game-card").forEach((el) => {
    el.classList.toggle("active", el.dataset.slug === game.slug);
  });
  renderDetails(game);

  if (emulator) {
    emulator.destroy();
    emulator = null;
  }

  els.overlay.textContent = `Loading ${game.title}...`;
  els.overlay.classList.remove("hidden");
  setStatus("Loading", false);

  try {
    ensureAudioContext();
    const [mod, res] = await Promise.all([getBinjgb(), fetch(game.rom)]);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const romBuffer = await res.arrayBuffer();
    emulator = new ClubEmulator(mod, romBuffer, game.slug);
    emulator.start();
    els.overlay.classList.add("hidden");
    setStatus("Running", true);
    updateToolbar(true);
  } catch (err) {
    els.overlay.textContent = `Could not load ${game.title}: ${err.message}`;
    setStatus("Error", false);
    updateToolbar(false);
  }
}

function renderCatalog() {
  els.gameCount.textContent = `${catalog.length} game${catalog.length === 1 ? "" : "s"}`;
  els.gameGrid.innerHTML = "";
  for (const game of catalog) {
    const card = document.createElement("button");
    card.type = "button";
    card.className = "game-card";
    card.dataset.slug = game.slug;
    card.innerHTML = `
      ${game.capture ? `<img class="game-thumb" src="${game.capture}" alt="${escapeHtml(game.title)}">` : ""}
      <div class="game-body">
        <div class="game-title">${escapeHtml(game.title)}</div>
        <div class="game-author">${escapeHtml(game.author)}</div>
        <div class="game-desc">${escapeHtml(game.summary)}</div>
      </div>
    `;
    card.addEventListener("click", () => launchGame(game));
    els.gameGrid.appendChild(card);
  }
}

window.addEventListener("keydown", (e) => {
  const key = KEY_MAP[e.code];
  if (!key || !emulator) return;
  if (["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", "Space"].includes(e.code)) {
    e.preventDefault();
  }
  ensureAudioContext();
  emulator.setButton(key, true);
});

window.addEventListener("keyup", (e) => {
  const key = KEY_MAP[e.code];
  if (!key || !emulator) return;
  emulator.setButton(key, false);
});

document.querySelectorAll("[data-key]").forEach((btn) => {
  const key = btn.dataset.key;
  const press = (e) => {
    e.preventDefault();
    ensureAudioContext();
    btn.classList.add("pressed");
    if (emulator) emulator.setButton(key, true);
  };
  const release = (e) => {
    e.preventDefault();
    btn.classList.remove("pressed");
    if (emulator) emulator.setButton(key, false);
  };
  btn.addEventListener("pointerdown", press);
  btn.addEventListener("pointerup", release);
  btn.addEventListener("pointerleave", release);
  btn.addEventListener("pointercancel", release);
});

els.btnPause.addEventListener("click", () => {
  if (!emulator) return;
  emulator.paused = !emulator.paused;
  setStatus(emulator.paused ? "Paused" : "Running", !emulator.paused);
  updateToolbar(true);
});

els.btnReset.addEventListener("click", () => {
  if (currentGame) launchGame(currentGame, false);
});

els.btnMute.addEventListener("click", () => {
  muted = !muted;
  ensureAudioContext();
  updateToolbar(Boolean(emulator));
});

els.btnClearSave.addEventListener("click", () => {
  if (!currentGame) return;
  localStorage.removeItem(saveKey(currentGame.slug));
  launchGame(currentGame, false);
});

window.addEventListener("hashchange", () => {
  const slug = location.hash.replace(/^#/, "");
  const target = catalog.find((g) => g.slug === slug);
  if (target && (!currentGame || currentGame.slug !== target.slug)) {
    launchGame(target, false);
  }
});

async function init() {
  try {
    const res = await fetch("games.json");
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    catalog = data.games || [];
    renderCatalog();
    const initialSlug = location.hash.replace(/^#/, "");
    const initial = catalog.find((g) => g.slug === initialSlug) || catalog[0];
    if (initial) {
      await launchGame(initial, Boolean(initialSlug));
    }
  } catch (err) {
    els.overlay.textContent = `Could not load catalog: ${err.message}`;
    setStatus("Error", false);
  }
}

init();
