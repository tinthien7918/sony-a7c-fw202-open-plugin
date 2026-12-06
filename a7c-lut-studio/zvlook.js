/**
 * A7C LUT Studio — ZVLOOK01 Binary Encoder/Decoder & 3D .cube -> BIONZ X 4-Pipeline Fitter
 * MIT License — Compatible with Sony ILCE-7C (A7C 1) LookPicker.mod & zvc_fl4.ko
 * Format & fitting algorithm aligned with waisiwei17/sony-a7c-open-plugin (MIT a7c_pack_lut_bundle.py).
 */

export const SCHEMA = "zve10-look/1";
export const BUNDLE_MAGIC = "ZVLOOK01";
export const BUNDLE_VERSION = 1;
export const REC_SIZE = 2156;
export const HDR_SIZE = 20;
export const MIN_SLOTS = 1;
export const MAX_SLOTS = 18;
export const GRID_MASK = 0x007f7f7f;

export const STOCK_GAMMA96 = [
  15, 30, 47, 63, 80, 97, 113, 129, 145, 160, 174, 188, 201, 214, 226, 239,
  250, 262, 273, 285, 296, 307, 318, 329, 340, 351, 361, 372, 383, 393, 403, 413,
  431, 448, 464, 479, 493, 506, 518, 531, 542, 554, 565, 577, 588, 599, 609, 620,
  640, 658, 675, 691, 706, 720, 734, 746, 758, 769, 779, 788, 797, 806, 814, 821,
  850, 877, 898, 914, 929, 942, 953, 961, 972, 982, 989, 996, 1003, 1009, 1016, 1023,
  1023, 1023, 1023, 1023, 1023, 1023, 1023, 1023, 1023, 1023, 1023, 1023, 1023, 1023, 1023, 1023,
];

// ---- Standard IEEE 802.3 CRC32 (matches Python zlib.crc32) ----
const CRC_TABLE = new Uint32Array(256);
for (let i = 0; i < 256; i++) {
  let c = i;
  for (let k = 0; k < 8; k++) {
    c = (c & 1) ? (0xedb88320 ^ (c >>> 1)) : (c >>> 1);
  }
  CRC_TABLE[i] = c >>> 0;
}

export function crc32(bytes) {
  let crc = 0xffffffff;
  for (let i = 0; i < bytes.length; i++) {
    crc = CRC_TABLE[(crc ^ bytes[i]) & 0xff] ^ (crc >>> 8);
  }
  return (crc ^ 0xffffffff) >>> 0;
}

const clampInt = (v, lo, hi) => (v < lo ? lo : v > hi ? hi : v);
const clampFloat = (v, lo = 0.0, hi = 1.0) => (v < lo ? lo : v > hi ? hi : v);

function s7Encode(dy, dcb, dcr) {
  const enc = (x) => clampInt(x, -63, 63) & 0x7f;
  return ((enc(dcr) << 16) | (enc(dcb) << 8) | enc(dy)) >>> 0;
}

function s7Decode(word) {
  const dec = (b) => {
    const v = b & 0x7f;
    return v >= 64 ? v - 128 : v;
  };
  return [dec(word & 0xff), dec((word >>> 8) & 0xff), dec((word >>> 16) & 0xff)];
}

function srgbToYcbcr(r, g, b) {
  return [
    0.299 * r + 0.587 * g + 0.114 * b,
    -0.168736 * r - 0.331264 * g + 0.5 * b,
    0.5 * r - 0.418688 * g - 0.081312 * b,
  ];
}

function ycbcrToSrgb(y, cb, cr) {
  return [
    clampFloat(y + 1.402 * cr),
    clampFloat(y - 0.344136 * cb - 0.714136 * cr),
    clampFloat(y + 1.772 * cb),
  ];
}

function solve3x3(A, b) {
  const m = [
    [A[0][0], A[0][1], A[0][2], b[0]],
    [A[1][0], A[1][1], A[1][2], b[1]],
    [A[2][0], A[2][1], A[2][2], b[2]],
  ];
  for (let col = 0; col < 3; col++) {
    let piv = col;
    for (let r = col + 1; r < 3; r++) {
      if (Math.abs(m[r][col]) > Math.abs(m[piv][col])) piv = r;
    }
    [m[col], m[piv]] = [m[piv], m[col]];
    if (Math.abs(m[col][col]) < 1e-12) {
      return [col === 0 ? 1 : 0, col === 1 ? 1 : 0, col === 2 ? 1 : 0];
    }
    const inv = 1.0 / m[col][col];
    for (let j = col; j < 4; j++) m[col][j] *= inv;
    for (let r = 0; r < 3; r++) {
      if (r === col) continue;
      const f = m[r][col];
      for (let j = col; j < 4; j++) m[r][j] -= f * m[col][j];
    }
  }
  return [m[0][3], m[1][3], m[2][3]];
}

export function slugifyId(text, fallback = "custom-look") {
  const s = (text || "")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[^a-zA-Z0-9_-]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .toLowerCase();
  return (s || fallback).slice(0, 31);
}

// ---- 3D .cube parser & trilinear evaluator ----
export function parseCube(text) {
  let size = 0;
  let dmin = [0, 0, 0];
  let dmax = [1, 1, 1];
  let title = "";
  const entries = [];

  for (const raw of text.split(/\r?\n/)) {
    const line = raw.split("#", 1)[0].trim();
    if (!line) continue;
    const toks = line.split(/\s+/);
    const head = toks[0].toUpperCase();
    if (head === "TITLE") {
      title = line.slice(5).trim().replace(/^"|"$/g, "");
      continue;
    }
    if (head === "LUT_3D_SIZE") {
      size = parseInt(toks[1], 10);
      continue;
    }
    if (head === "LUT_1D_SIZE") {
      throw new Error("1D .cube LUT is not supported; please use a 3D .cube LUT.");
    }
    if (head === "DOMAIN_MIN" && toks.length === 4) {
      dmin = [parseFloat(toks[1]), parseFloat(toks[2]), parseFloat(toks[3])];
      continue;
    }
    if (head === "DOMAIN_MAX" && toks.length === 4) {
      dmax = [parseFloat(toks[1]), parseFloat(toks[2]), parseFloat(toks[3])];
      continue;
    }
    if (toks.length === 3) {
      const r = Number(toks[0]), g = Number(toks[1]), b = Number(toks[2]);
      if (!Number.isNaN(r) && !Number.isNaN(g) && !Number.isNaN(b)) {
        entries.push([r, g, b]);
      }
    }
  }
  if (size < 2) throw new Error("Missing or invalid LUT_3D_SIZE in .cube file.");
  if (entries.length !== size * size * size) {
    throw new Error(`.cube entry count ${entries.length} != ${size}^3 (${size ** 3}).`);
  }
  return { size, dmin, dmax, title, entries };
}

export function evalCube(cube, r, g, b) {
  const { size, dmin, dmax, entries } = cube;
  const norm = (v, lo, hi) => {
    const span = Math.abs(hi - lo) > 1e-9 ? hi - lo : 1.0;
    return clampFloat((v - lo) / span) * (size - 1);
  };
  const fr = norm(r, dmin[0], dmax[0]);
  const fg = norm(g, dmin[1], dmax[1]);
  const fb = norm(b, dmin[2], dmax[2]);
  const r0 = Math.min(Math.floor(fr), size - 2);
  const g0 = Math.min(Math.floor(fg), size - 2);
  const b0 = Math.min(Math.floor(fb), size - 2);
  const dr = fr - r0, dg = fg - g0, db = fb - b0;

  const at = (ri, gi, bi) => entries[(bi * size + gi) * size + ri];
  const c000 = at(r0, g0, b0), c100 = at(r0 + 1, g0, b0);
  const c010 = at(r0, g0 + 1, b0), c110 = at(r0 + 1, g0 + 1, b0);
  const c001 = at(r0, g0, b0 + 1), c101 = at(r0 + 1, g0, b0 + 1);
  const c011 = at(r0, g0 + 1, b0 + 1), c111 = at(r0 + 1, g0 + 1, b0 + 1);

  const out = [0, 0, 0];
  for (let c = 0; c < 3; c++) {
    const c00 = c000[c] * (1 - dr) + c100[c] * dr;
    const c10 = c010[c] * (1 - dr) + c110[c] * dr;
    const c01 = c001[c] * (1 - dr) + c101[c] * dr;
    const c11 = c011[c] * (1 - dr) + c111[c] * dr;
    const c0 = c00 * (1 - dg) + c10 * dg;
    const c1 = c01 * (1 - dg) + c11 * dg;
    out[c] = clampFloat(c0 * (1 - db) + c1 * db);
  }
  return out;
}

/**
 * Fit any RGB->RGB function fn(r,g,b)->[ro,go,bo] into a valid Sony BIONZ X 4-pipeline recipe.
 */
export function fitColorFnToRecipe(fn, name, lookId = null) {
  const cleanName = (name || "Custom Look").trim().slice(0, 31) || "Custom Look";
  const cleanId = slugifyId(lookId || cleanName);

  // 1. Monotonic 96-point neutral tone curve anchored to STOCK_GAMMA96
  const gamma96 = [];
  let prev = 0;
  for (const sVal of STOCK_GAMMA96) {
    const t = sVal / 1023.0;
    const [ro, go, bo] = fn(t, t, t);
    const luma = 0.2126 * ro + 0.7152 * go + 0.0722 * bo;
    const gInt = clampInt(Math.round(luma * 1023.0), prev, 1023);
    gamma96.push(gInt);
    prev = gInt;
  }

  // 2. Least-squares 3x3 color matrix over 4x4x4 lattice
  const xtx = [[0, 0, 0], [0, 0, 0], [0, 0, 0]];
  const xty = [[0, 0, 0], [0, 0, 0], [0, 0, 0]];
  const pts = [0.15, 0.38, 0.62, 0.85];
  for (const r of pts) {
    for (const g of pts) {
      for (const b of pts) {
        const vec = [r, g, b];
        const [ro, go, bo] = fn(r, g, b);
        const lumaIn = 0.2126 * r + 0.7152 * g + 0.0722 * b;
        const [rn, gn, bn] = fn(lumaIn, lumaIn, lumaIn);
        const lumaN = 0.2126 * rn + 0.7152 * gn + 0.0722 * bn;
        const scale = lumaN > 1e-4 ? lumaIn / lumaN : 1.0;
        const tgt = [clampFloat(ro * scale), clampFloat(go * scale), clampFloat(bo * scale)];
        for (let i = 0; i < 3; i++) {
          for (let j = 0; j < 3; j++) xtx[i][j] += vec[i] * vec[j];
          for (let ch = 0; ch < 3; ch++) xty[ch][i] += vec[i] * tgt[ch];
        }
      }
    }
  }
  for (let i = 0; i < 3; i++) xtx[i][i] += 1e-3;

  const matrix = [];
  for (let ch = 0; ch < 3; ch++) {
    const row = solve3x3(xtx, xty[ch]);
    const rsum = row[0] + row[1] + row[2];
    const normScale = Math.abs(rsum) > 1e-3 ? 1024.0 / rsum : 1024.0;
    for (const v of row) matrix.push(clampInt(Math.round(v * normScale), -4096, 4096));
  }

  // 3. Neutral chroma coef
  const coef = [0, 0, 0, 0, 128, 128, 128, 128];

  // 4. 5x9x9 Y/Cb/Cr residual color grid (405 entries)
  const grid405 = [];
  let hasNonzero = false;
  for (let yi = 0; yi < 5; yi++) {
    const yIn = yi * 0.25;
    for (let cbi = -4; cbi <= 4; cbi++) {
      const cbIn = cbi * 0.1;
      for (let cri = -4; cri <= 4; cri++) {
        const crIn = cri * 0.1;
        const [rIn, gIn, bIn] = ycbcrToSrgb(yIn, cbIn, crIn);
        const [ro, go, bo] = fn(rIn, gIn, bIn);
        const pmR = clampFloat((matrix[0] * rIn + matrix[1] * gIn + matrix[2] * bIn) / 1024.0);
        const pmG = clampFloat((matrix[3] * rIn + matrix[4] * gIn + matrix[5] * bIn) / 1024.0);
        const pmB = clampFloat((matrix[6] * rIn + matrix[7] * gIn + matrix[8] * bIn) / 1024.0);
        const [yTgt, cbTgt, crTgt] = srgbToYcbcr(ro, go, bo);
        const [yMat, cbMat, crMat] = srgbToYcbcr(pmR, pmG, pmB);
        const dy = clampInt(Math.round((yTgt - yMat) * 64.0), -63, 63);
        const dcb = clampInt(Math.round((cbTgt - cbMat) * 127.0), -63, 63);
        const dcr = clampInt(Math.round((crTgt - crMat) * 127.0), -63, 63);
        const word = s7Encode(dy, dcb, dcr);
        if (word !== 0) hasNonzero = true;
        grid405.push(word);
      }
    }
  }

  return {
    schema: SCHEMA,
    id: cleanId,
    name: cleanName,
    revision: 1,
    matrix,
    coef,
    gamma96,
    grid_enabled: hasNonzero,
    grid405,
  };
}

export function convertCubeTextToRecipe(text, fileName) {
  const cube = parseCube(text);
  const stem = fileName.replace(/\.cube$/i, "");
  const displayName = (cube.title || stem).slice(0, 31);
  const recipe = fitColorFnToRecipe((r, g, b) => evalCube(cube, r, g, b), displayName, stem);
  recipe._cube = cube; // Keep exact 3D cube for ultra-accurate canvas preview
  return recipe;
}

// ---- ZVLOOK01 Binary Encoder & Decoder (exact match to a7c_pack_lut_bundle.py) ----
const utf8Enc = new TextEncoder();
const utf8Dec = new TextDecoder("utf-8");

export function encodeRecord(r) {
  const buf = new ArrayBuffer(REC_SIZE);
  const u8 = new Uint8Array(buf);
  const dv = new DataView(buf);

  const idBytes = utf8Enc.encode(r.id.trim()).slice(0, 31);
  const nameBytes = utf8Enc.encode(r.name.trim()).slice(0, 63);
  u8.set(idBytes, 0);
  u8.set(nameBytes, 32);
  dv.setUint32(96, r.revision >>> 0, true);
  dv.setUint32(100, r.grid_enabled ? 1 : 0, true);
  dv.setUint32(104, 0, true);
  dv.setUint32(108, 0xa00, true);

  for (let i = 0; i < 9; i++) dv.setInt16(112 + i * 2, r.matrix[i], true);
  // 2 bytes padding at 130..131 (already 0)
  for (let i = 0; i < 8; i++) dv.setInt16(132 + i * 2, r.coef[i], true);
  for (let i = 0; i < 96; i++) dv.setUint32(148 + i * 4, r.gamma96[i] >>> 0, true);
  for (let i = 0; i < 405; i++) dv.setUint32(532 + i * 4, (r.grid405[i] & GRID_MASK) >>> 0, true);

  const recCrc = crc32(u8.subarray(0, REC_SIZE - 4));
  dv.setUint32(REC_SIZE - 4, recCrc, true);
  return u8;
}

export function packBundle(recipes) {
  if (recipes.length < MIN_SLOTS || recipes.length > MAX_SLOTS) {
    throw new Error(`Bundle must have ${MIN_SLOTS}..${MAX_SLOTS} looks (got ${recipes.length}).`);
  }
  const bodyLen = HDR_SIZE + recipes.length * REC_SIZE;
  const out = new Uint8Array(bodyLen + 4);
  const dv = new DataView(out.buffer);

  out.set(utf8Enc.encode(BUNDLE_MAGIC), 0);
  dv.setUint32(8, BUNDLE_VERSION, true);
  dv.setUint32(12, recipes.length, true);
  dv.setUint32(16, REC_SIZE, true);

  const seenIds = new Set();
  for (let i = 0; i < recipes.length; i++) {
    const rec = { ...recipes[i] };
    // Ensure unique look_id automatically if user added duplicates
    let uid = slugifyId(rec.id || rec.name, `look-${i + 1}`);
    let suffix = 2;
    while (seenIds.has(uid)) {
      const s = `-${suffix++}`;
      uid = uid.slice(0, 31 - s.length) + s;
    }
    seenIds.add(uid);
    rec.id = uid;
    out.set(encodeRecord(rec), HDR_SIZE + i * REC_SIZE);
  }

  const fcrc = crc32(out.subarray(0, bodyLen));
  dv.setUint32(bodyLen, fcrc, true);
  return out;
}

export function decodeBundle(bytes) {
  const u8 = bytes instanceof Uint8Array ? bytes : new Uint8Array(bytes);
  if (u8.length < HDR_SIZE + REC_SIZE + 4) throw new Error("File is too small to be a ZVLOOK01 bundle.");
  const dv = new DataView(u8.buffer, u8.byteOffset, u8.byteLength);
  const magic = utf8Dec.decode(u8.subarray(0, 8));
  if (magic !== BUNDLE_MAGIC) throw new Error(`Invalid magic "${magic}" (expected ZVLOOK01).`);
  const ver = dv.getUint32(8, true);
  const count = dv.getUint32(12, true);
  const rsz = dv.getUint32(16, true);
  if (ver !== BUNDLE_VERSION || rsz !== REC_SIZE) throw new Error(`Unsupported version=${ver} recSize=${rsz}.`);
  const bodyLen = HDR_SIZE + count * REC_SIZE;
  if (u8.length !== bodyLen + 4) throw new Error(`Size mismatch: ${u8.length} != ${bodyLen + 4}.`);
  const storedCrc = dv.getUint32(bodyLen, true);
  const calcCrc = crc32(u8.subarray(0, bodyLen));
  if (storedCrc !== calcCrc) throw new Error("Bundle CRC32 checksum mismatch.");

  const looks = [];
  for (let i = 0; i < count; i++) {
    const off = HDR_SIZE + i * REC_SIZE;
    const recU8 = u8.subarray(off, off + REC_SIZE);
    const rdv = new DataView(u8.buffer, u8.byteOffset + off, REC_SIZE);
    const rcStored = rdv.getUint32(REC_SIZE - 4, true);
    const rcCalc = crc32(recU8.subarray(0, REC_SIZE - 4));
    if (rcStored !== rcCalc) throw new Error(`Slot ${i + 1} CRC32 mismatch.`);

    const readCstr = (start, maxLen) => {
      let end = start;
      while (end < start + maxLen && recU8[end] !== 0) end++;
      return utf8Dec.decode(recU8.subarray(start, end));
    };
    const id = readCstr(0, 32);
    const name = readCstr(32, 64);
    const revision = rdv.getUint32(96, true);
    const grid_enabled = rdv.getUint32(100, true) !== 0;
    const matrix = [];
    for (let k = 0; k < 9; k++) matrix.push(rdv.getInt16(112 + k * 2, true));
    const coef = [];
    for (let k = 0; k < 8; k++) coef.push(rdv.getInt16(132 + k * 2, true));
    const gamma96 = [];
    for (let k = 0; k < 96; k++) gamma96.push(rdv.getUint32(148 + k * 4, true));
    const grid405 = [];
    for (let k = 0; k < 405; k++) grid405.push(rdv.getUint32(532 + k * 4, true));

    looks.push({ schema: SCHEMA, id, name, revision, matrix, coef, gamma96, grid_enabled, grid405 });
  }
  return { version: ver, count, fileCrc32: storedCrc, looks };
}

// ---- Real-Time Software Preview Evaluator for Recipe (simulates BIONZ X ISP!) ----
export function buildPreviewEvaluator(recipe) {
  if (recipe._cube) {
    return (r, g, b) => evalCube(recipe._cube, r, g, b);
  }
  // Build 256-entry tone curve LUT mapping STOCK_GAMMA96 -> recipe.gamma96
  const toneLut = new Float32Array(256);
  for (let i = 0; i < 256; i++) {
    const x = (i / 255) * 1023;
    let idx = 0;
    while (idx < 79 && STOCK_GAMMA96[idx + 1] < x) idx++;
    const x0 = STOCK_GAMMA96[idx], x1 = STOCK_GAMMA96[idx + 1] || 1023;
    const t = x1 > x0 ? clampFloat((x - x0) / (x1 - x0)) : 0;
    const y = recipe.gamma96[idx] * (1 - t) + recipe.gamma96[idx + 1] * t;
    toneLut[i] = clampFloat(y / 1023.0);
  }
  const m = recipe.matrix.map((v) => v / 1024.0);
  const useGrid = recipe.grid_enabled;
  const grid = recipe.grid405;

  return (r, g, b) => {
    let mr = clampFloat(m[0] * r + m[1] * g + m[2] * b);
    let mg = clampFloat(m[3] * r + m[4] * g + m[5] * b);
    let mb = clampFloat(m[6] * r + m[7] * g + m[8] * b);

    if (useGrid) {
      const [y, cb, cr] = srgbToYcbcr(mr, mg, mb);
      const yi = clampInt(Math.round(y * 4), 0, 4);
      const cbi = clampInt(Math.round(cb / 0.1) + 4, 0, 8);
      const cri = clampInt(Math.round(cr / 0.1) + 4, 0, 8);
      const [dy, dcb, dcr] = s7Decode(grid[(yi * 9 + cbi) * 9 + cri]);
      [mr, mg, mb] = ycbcrToSrgb(
        clampFloat(y + dy / 64.0),
        clampFloat(cb + dcb / 127.0, -0.5, 0.5),
        clampFloat(cr + dcr / 127.0, -0.5, 0.5)
      );
    }

    return [
      toneLut[clampInt(Math.round(mr * 255), 0, 255)],
      toneLut[clampInt(Math.round(mg * 255), 0, 255)],
      toneLut[clampInt(Math.round(mb * 255), 0, 255)],
    ];
  };
}

// ---- Procedural Starter Open-Source Film Looks (instant test without needing .cube files!) ----
function sCurve(x, contrast = 0.0, lift = 0.0, rolloff = 0.0) {
  let y = x;
  if (contrast !== 0) {
    y = y + contrast * Math.sin(Math.PI * 2 * y) * -0.14;
  }
  y = lift + y * (1.0 - lift - rolloff);
  return clampFloat(y);
}

export function createStarterFilmLooks() {
  const defs = [
    {
      id: "portra-400",
      name: "Kodak Portra 400",
      fn: (r, g, b) => {
        // Warm skin tones, gentle lifted blacks, pastel cyan skies
        const lr = sCurve(r, 0.18, 0.025, 0.01);
        const lg = sCurve(g, 0.16, 0.022, 0.015);
        const lb = sCurve(b, 0.12, 0.032, 0.045);
        return [
          clampFloat(lr * 1.03 + lg * 0.02 - lb * 0.03),
          clampFloat(lr * 0.01 + lg * 0.99 + lb * 0.01),
          clampFloat(lr * -0.02 + lg * 0.05 + lb * 0.94),
        ];
      },
    },
    {
      id: "kodak-gold-200",
      name: "Kodak Gold 200",
      fn: (r, g, b) => {
        // Golden warmth, rich sunlit yellows, cozy vintage shadows
        const lr = sCurve(r, 0.28, 0.02, 0.0);
        const lg = sCurve(g, 0.25, 0.015, 0.01);
        const lb = sCurve(b, 0.22, 0.01, 0.07);
        return [
          clampFloat(lr * 1.08 + lg * 0.03 - lb * 0.06),
          clampFloat(lr * 0.04 + lg * 0.98 - lb * 0.02),
          clampFloat(lr * -0.04 + lg * 0.04 + lb * 0.91),
        ];
      },
    },
    {
      id: "cinestill-800t",
      name: "CineStill 800T",
      fn: (r, g, b) => {
        // Tungsten cool teal shadows, glowing warm highlights
        const lr = sCurve(r, 0.35, 0.015, 0.0);
        const lg = sCurve(g, 0.32, 0.025, 0.01);
        const lb = sCurve(b, 0.28, 0.055, 0.02);
        return [
          clampFloat(lr * 1.04 - lg * 0.02 - lb * 0.02),
          clampFloat(-lr * 0.01 + lg * 1.01 + lb * 0.02),
          clampFloat(-lr * 0.03 + lg * 0.06 + lb * 1.04),
        ];
      },
    },
    {
      id: "kodak-2383",
      name: "Kodak 2383 Cinema",
      fn: (r, g, b) => {
        // Deep cinematic S-curve, teal shadows, warm skin highlights
        const lr = sCurve(r, 0.55, 0.01, 0.01);
        const lg = sCurve(g, 0.52, 0.015, 0.015);
        const lb = sCurve(b, 0.48, 0.025, 0.04);
        return [
          clampFloat(lr * 1.07 - lg * 0.03 - lb * 0.04),
          clampFloat(lr * 0.01 + lg * 0.98 + lb * 0.02),
          clampFloat(-lr * 0.05 + lg * 0.08 + lb * 0.96),
        ];
      },
    },
    {
      id: "fuji-eterna",
      name: "Fuji Eterna Cinema",
      fn: (r, g, b) => {
        // Low-contrast soft cinema roll-off, muted greens & gentle blues
        const lr = sCurve(r, -0.15, 0.045, 0.03);
        const lg = sCurve(g, -0.15, 0.048, 0.025);
        const lb = sCurve(b, -0.15, 0.052, 0.035);
        const l = 0.299 * lr + 0.587 * lg + 0.114 * lb;
        const sat = 0.80;
        return [
          clampFloat(l + (lr - l) * sat),
          clampFloat(l + (lg - l) * sat * 1.02),
          clampFloat(l + (lb - l) * sat * 0.98),
        ];
      },
    },
    {
      id: "fuji-reala-ace",
      name: "Fuji Reala Ace",
      fn: (r, g, b) => {
        // Crisp faithful color with punchy shadows & clean highlights
        const lr = sCurve(r, 0.36, 0.008, 0.01);
        const lg = sCurve(g, 0.36, 0.010, 0.01);
        const lb = sCurve(b, 0.34, 0.012, 0.018);
        return [
          clampFloat(lr * 1.03 - lg * 0.01 - lb * 0.02),
          clampFloat(lr * 0.01 + lg * 1.01 - lb * 0.01),
          clampFloat(-lr * 0.02 + lg * 0.03 + lb * 0.99),
        ];
      },
    },
    {
      id: "leica-mono",
      name: "Leica High-Contrast BW",
      fn: (r, g, b) => {
        // Rich punchy monochrome weighted for dramatic skies & bright skin
        const y = clampFloat(0.34 * r + 0.54 * g + 0.12 * b);
        const c = sCurve(y, 0.65, 0.005, 0.0);
        return [c, c, c];
      },
    },
    {
      id: "arri-natural",
      name: "ARRI Natural Rec709",
      fn: (r, g, b) => {
        // Smooth organic highlight roll-off & balanced natural color
        const roll = (x) => clampFloat((x * 1.12) / (1.0 + 0.14 * x));
        const lr = sCurve(roll(r), 0.22, 0.012, 0.015);
        const lg = sCurve(roll(g), 0.22, 0.012, 0.015);
        const lb = sCurve(roll(b), 0.20, 0.015, 0.022);
        return [
          clampFloat(lr * 1.02 + lg * 0.01 - lb * 0.02),
          clampFloat(lr * 0.0 + lg * 1.0 + lb * 0.01),
          clampFloat(-lr * 0.01 + lg * 0.02 + lb * 0.98),
        ];
      },
    },
    // ---- Iconic Fujifilm, Canon, Ricoh GR & Hasselblad Looks (Clean, Zero Yellow Cast) ----
    {
      id: "fuji-velvia",
      name: "Fuji Velvia Vivid",
      fn: (r, g, b) => {
        // Punchy rich slide film: deep blues, vibrant greens, vivid magentas
        const lr = sCurve(r, 0.44, 0.0, 0.0);
        const lg = sCurve(g, 0.44, 0.0, 0.0);
        const lb = sCurve(b, 0.46, 0.0, 0.0);
        const l = 0.299 * lr + 0.587 * lg + 0.114 * lb;
        const sat = 1.32;
        return [
          clampFloat(l + (lr - l) * sat * 1.04),
          clampFloat(l + (lg - l) * sat * 1.02),
          clampFloat(l + (lb - l) * sat * 1.06),
        ];
      },
    },
    {
      id: "fuji-classic-chrome",
      name: "Fuji Classic Chrome",
      fn: (r, g, b) => {
        // Documentary muted saturation, crisp contrast, subtle cyan sky & deeper reds
        const lr = sCurve(r, 0.34, 0.012, 0.015);
        const lg = sCurve(g, 0.32, 0.014, 0.012);
        const lb = sCurve(b, 0.30, 0.018, 0.015);
        const l = 0.299 * lr + 0.587 * lg + 0.114 * lb;
        const sat = 0.78;
        const sr = l + (lr - l) * sat;
        const sg = l + (lg - l) * sat;
        const sb = l + (lb - l) * sat;
        return [
          clampFloat(sr * 1.01 - sg * 0.01),
          clampFloat(sg * 0.99 + sb * 0.02),
          clampFloat(-sr * 0.02 + sg * 0.03 + sb * 1.01),
        ];
      },
    },
    {
      id: "fuji-classic-neg",
      name: "Fuji Classic Neg",
      fn: (r, g, b) => {
        // High contrast street film: crisp shadows, rosy skin highlights, deep emerald greens
        const lr = sCurve(r, 0.52, 0.008, 0.012);
        const lg = sCurve(g, 0.50, 0.010, 0.018);
        const lb = sCurve(b, 0.48, 0.016, 0.012);
        return [
          clampFloat(lr * 1.05 - lg * 0.03 + lb * 0.01),
          clampFloat(-lr * 0.02 + lg * 0.98 + lb * 0.03),
          clampFloat(lr * 0.01 - lg * 0.02 + lb * 1.02),
        ];
      },
    },
    {
      id: "fuji-astia-soft",
      name: "Fuji Astia Soft",
      fn: (r, g, b) => {
        // Smooth skin tones, soft highlights, vibrant yet gentle colors
        const lr = sCurve(r, 0.14, 0.012, 0.018);
        const lg = sCurve(g, 0.14, 0.012, 0.016);
        const lb = sCurve(b, 0.14, 0.015, 0.012);
        const l = 0.299 * lr + 0.587 * lg + 0.114 * lb;
        const sat = 1.12;
        return [
          clampFloat((l + (lr - l) * sat) * 1.01),
          clampFloat((l + (lg - l) * sat) * 0.995),
          clampFloat((l + (lb - l) * sat) * 1.015),
        ];
      },
    },
    {
      id: "canon-portrait",
      name: "Canon Portrait Pink",
      fn: (r, g, b) => {
        // Signature Canon rosy-fair skin, removes Sony green/yellow cast, clean whites
        const lr = sCurve(r, 0.16, 0.010, 0.008);
        const lg = sCurve(g, 0.16, 0.008, 0.014);
        const lb = sCurve(b, 0.15, 0.012, 0.006);
        return [
          clampFloat(lr * 1.04 - lg * 0.03 + lb * 0.01),
          clampFloat(-lr * 0.01 + lg * 0.98 + lb * 0.02),
          clampFloat(lr * 0.02 - lg * 0.02 + lb * 1.03),
        ];
      },
    },
    {
      id: "canon-landscape",
      name: "Canon Landscape Blue",
      fn: (r, g, b) => {
        // Deep vivid azure sky & fresh lively greens, crisp punch
        const lr = sCurve(r, 0.34, 0.0, 0.005);
        const lg = sCurve(g, 0.34, 0.0, 0.005);
        const lb = sCurve(b, 0.38, 0.0, 0.0);
        const l = 0.299 * lr + 0.587 * lg + 0.114 * lb;
        const sat = 1.24;
        return [
          clampFloat(l + (lr - l) * sat * 0.98),
          clampFloat(l + (lg - l) * sat * 1.06),
          clampFloat(l + (lb - l) * sat * 1.10),
        ];
      },
    },
    {
      id: "canon-clean",
      name: "Canon Clean Natural",
      fn: (r, g, b) => {
        // Pure neutral whites, balanced pleasant skin, zero yellow cast
        const lr = sCurve(r, 0.20, 0.005, 0.008);
        const lg = sCurve(g, 0.20, 0.005, 0.010);
        const lb = sCurve(b, 0.20, 0.008, 0.005);
        return [
          clampFloat(lr * 1.02 - lg * 0.01),
          clampFloat(lg * 0.99 + lb * 0.01),
          clampFloat(lr * 0.01 - lg * 0.01 + lb * 1.02),
        ];
      },
    },
    {
      id: "ricoh-positive",
      name: "Ricoh Positive Film",
      fn: (r, g, b) => {
        // Iconic GR Positive Film: deep contrast, rich dense colors, crisp blacks
        const lr = sCurve(r, 0.58, 0.0, 0.005);
        const lg = sCurve(g, 0.56, 0.0, 0.008);
        const lb = sCurve(b, 0.54, 0.004, 0.006);
        const l = 0.299 * lr + 0.587 * lg + 0.114 * lb;
        const sat = 1.22;
        return [
          clampFloat(l + (lr - l) * sat * 1.05),
          clampFloat(l + (lg - l) * sat * 0.98),
          clampFloat(l + (lb - l) * sat * 1.04),
        ];
      },
    },
    {
      id: "ricoh-negative",
      name: "Ricoh Negative Film",
      fn: (r, g, b) => {
        // Airy Japanese street look: soft shadows, pastel clean tones, slightly cool tint
        const lr = sCurve(r, 0.12, 0.028, 0.015);
        const lg = sCurve(g, 0.12, 0.030, 0.012);
        const lb = sCurve(b, 0.10, 0.036, 0.008);
        const l = 0.299 * lr + 0.587 * lg + 0.114 * lb;
        const sat = 0.86;
        return [
          clampFloat((l + (lr - l) * sat) * 0.99),
          clampFloat((l + (lg - l) * sat) * 1.005),
          clampFloat((l + (lb - l) * sat) * 1.025),
        ];
      },
    },
    {
      id: "hasselblad-natural",
      name: "Hasselblad Natural",
      fn: (r, g, b) => {
        // Ultra-clean color separation, luminous skin, smooth highlight rolloff
        const lr = sCurve(r, 0.24, 0.006, 0.012);
        const lg = sCurve(g, 0.24, 0.006, 0.012);
        const lb = sCurve(b, 0.24, 0.008, 0.010);
        return [
          clampFloat(lr * 1.05 - lg * 0.03 - lb * 0.01),
          clampFloat(-lr * 0.01 + lg * 1.03 - lb * 0.01),
          clampFloat(-lr * 0.01 - lg * 0.01 + lb * 1.04),
        ];
      },
    },
  ];
  return defs.map((d) => fitColorFnToRecipe(d.fn, d.name, d.id));
}
