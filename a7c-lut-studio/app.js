import {
  MAX_SLOTS,
  STOCK_GAMMA96,
  buildPreviewEvaluator,
  convertCubeTextToRecipe,
  createStarterFilmLooks,
  decodeBundle,
  packBundle,
  slugifyId,
} from "./zvlook.js";

const I18N = {
  vi: {
    subtitle: "Công cụ mã nguồn mở chuyển đổi .cube & đóng gói .bin (/ZVC/) cho Sony α7C",
    scanDev: "🔍 Quét thiết bị",
    loadStarter: "✨ Nạp bộ 18 màu mẫu",
    bundleTitle: "Gói màu (ZVLOOK01)",
    importBtn: "📂 Import .cube/.bin",
    dropTitle: "Kéo thả file .cube hoặc .bin vào đây",
    dropHint: "Hoặc bấm để chọn (hỗ trợ 3D .cube 17³/33³/65³ và gói .bin có sẵn)",
    exportBtn: "⬇ Lưu .bin",
    secLut: "🎨 1. Nạp màu LUT (Không cần Driver)",
    secMod: "🛠️ 2. Cài đặt phần mềm Mod (Riêng biệt — dùng Zadig USB)",
    saveSdBtn: "🎨 1-Click Nạp màu vào Thẻ SD / Máy ảnh",
    installAutoBootBtn: "⚡ Cài Auto-Boot (Rút pin không mất)",
    restoreStockBtn: "🔄 Về zin 100%",
    modTip: 'Hỗ trợ <b>FW 2.02</b> &amp; <b>FW 2.03</b> (Zadig <code>libusb-win32</code>). Bật <b>Bluetooth = ON</b> trên máy ảnh.',
    sdTip: 'Cắm dây USB vào máy ảnh A7C (driver mặc định) hoặc cắm thẻ SD → bấm nút Xanh → trên máy ảnh mở <b>Look Picker → Import → Scan → Load</b>.',
    uploadPhoto: "📷 Chọn ảnh của bạn",
    origBadge: "Gốc (Stock)",
    strength: "Độ đậm (Strength):",
    splitLabel: "So sánh A/B:",
    curveTitle: "Đường cong Tone Curve (BIONZ X 96 điểm)",
    matrixTitle: "Ma trận màu 3×3 (÷1024)",
    sdMgrTitle: "📂 Gói màu đang có trong Máy ảnh / Thẻ SD (/ZVC/)",
    sdMgrRefresh: "🔄 Quét /ZVC/",
  },
  en: {
    subtitle: "Open-source .cube converter & ZVLOOK01 .bin packer (/ZVC/) for Sony α7C",
    scanDev: "🔍 Scan Device",
    loadStarter: "✨ Load 18 Pro Film Looks",
    bundleTitle: "Look Bundle (ZVLOOK01)",
    importBtn: "📂 Import .cube/.bin",
    dropTitle: "Drop .cube or .bin files here",
    dropHint: "Or click to browse (supports 17³/33³/65³ 3D .cube & existing .bin packs)",
    exportBtn: "⬇ Save .bin",
    secLut: "🎨 1. Load LUT Colors (No Driver Needed)",
    secMod: "🛠️ 2. Install Camera Mod Firmware (Separate — Zadig USB)",
    saveSdBtn: "🎨 1-Click Save Colors to SD / Camera",
    installAutoBootBtn: "⚡ Install Auto-Boot (Survives battery pull)",
    restoreStockBtn: "🔄 Restore 100% Stock",
    modTip: 'Supports <b>FW 2.02</b> &amp; <b>FW 2.03</b> (Zadig <code>libusb-win32</code>). Enable <b>Bluetooth = ON</b> on camera.',
    sdTip: 'Plug USB into A7C (standard Mass Storage) or insert SD card → click Green button → on camera open <b>Look Picker → Import → Scan → Load</b>.',
    uploadPhoto: "📷 Upload Photo",
    origBadge: "Original (Stock)",
    strength: "Strength:",
    splitLabel: "A/B Split:",
    curveTitle: "BIONZ X Tone Curve (96-pt Gamma)",
    matrixTitle: "3×3 Color Matrix (÷1024)",
    sdMgrTitle: "📂 Packs on Camera / SD Card (/ZVC/)",
    sdMgrRefresh: "🔄 Scan /ZVC/",
  },
};

let lang = "vi";
let looks = [];
let selectedIdx = 0;
let strength = 1.0;
let splitPct = 50;
let sourceImageData = null;
let gradedImageData = null;
let gradedLookRef = null;
let rafPending = false;

const $ = (id) => document.getElementById(id);
const canvas = $("previewCanvas");
const ctx = canvas.getContext("2d", { willReadFrequently: true });

function setToast(msg, isErr = false) {
  const el = $("statusToast");
  el.textContent = msg;
  el.className = isErr ? "status-toast err" : "status-toast";
}

function applyI18n() {
  const dict = I18N[lang];
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const k = el.getAttribute("data-i18n");
    if (dict[k]) el.innerHTML = dict[k];
  });
}

// ---- Generate built-in studio test image (sky + sunset + foliage + skin + ColorChecker) ----
function drawStudioTestImage() {
  const W = 900, H = 600;
  canvas.width = W;
  canvas.height = H;

  // Sky gradient
  const sky = ctx.createLinearGradient(0, 0, 0, H * 0.56);
  sky.addColorStop(0, "#1c4e80");
  sky.addColorStop(0.55, "#5b9bd5");
  sky.addColorStop(1, "#f6c18b");
  ctx.fillStyle = sky;
  ctx.fillRect(0, 0, W, H * 0.56);

  // Sun glow
  const sun = ctx.createRadialGradient(W * 0.72, H * 0.36, 12, W * 0.72, H * 0.36, 170);
  sun.addColorStop(0, "rgba(255, 248, 220, 0.95)");
  sun.addColorStop(0.4, "rgba(255, 198, 120, 0.45)");
  sun.addColorStop(1, "rgba(255, 180, 100, 0)");
  ctx.fillStyle = sun;
  ctx.fillRect(0, 0, W, H * 0.6);

  // Hills & foliage
  ctx.fillStyle = "#2b4d38";
  ctx.beginPath();
  ctx.moveTo(0, H * 0.52);
  ctx.quadraticCurveTo(W * 0.28, H * 0.38, W * 0.55, H * 0.53);
  ctx.quadraticCurveTo(W * 0.8, H * 0.62, W, H * 0.46);
  ctx.lineTo(W, H);
  ctx.lineTo(0, H);
  ctx.closePath();
  ctx.fill();

  const ground = ctx.createLinearGradient(0, H * 0.54, 0, H);
  ground.addColorStop(0, "#3b6b3e");
  ground.addColorStop(0.5, "#6b543a");
  ground.addColorStop(1, "#1e1b18");
  ctx.fillStyle = ground;
  ctx.fillRect(0, H * 0.55, W, H * 0.45);

  // Portrait skin-tone spheres (light, medium, deep)
  const skins = [
    { x: 165, y: 270, c1: "#fce2d2", c2: "#c98b6c" },
    { x: 300, y: 270, c1: "#e6b48f", c2: "#8f593c" },
    { x: 435, y: 270, c1: "#9e6645", c2: "#3b2216" },
  ];
  for (const s of skins) {
    const g = ctx.createRadialGradient(s.x - 16, s.y - 16, 6, s.x, s.y, 52);
    g.addColorStop(0, s.c1);
    g.addColorStop(1, s.c2);
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(s.x, s.y, 50, 0, Math.PI * 2);
    ctx.fill();
  }

  // 18-patch ColorChecker & Grayscale ramp at bottom
  const patches = [
    "#735244", "#c29682", "#627a9d", "#576c43", "#8580b1", "#67bdaa",
    "#d67e2c", "#505ba6", "#c15a63", "#5e3c6c", "#9dbc40", "#e0a32e",
    "#383d96", "#469449", "#af363c", "#e7c71f", "#bb5695", "#0885a1",
  ];
  const pw = 42, ph = 42, gap = 6;
  const startX = (W - (patches.length * (pw + gap) - gap)) / 2;
  patches.forEach((col, i) => {
    ctx.fillStyle = col;
    ctx.fillRect(startX + i * (pw + gap), H - 115, pw, ph);
  });

  // Grayscale ramp
  const gGrad = ctx.createLinearGradient(startX, 0, W - startX, 0);
  gGrad.addColorStop(0, "#050505");
  gGrad.addColorStop(1, "#fafafa");
  ctx.fillStyle = gGrad;
  ctx.fillRect(startX, H - 58, W - startX * 2, 26);

  sourceImageData = ctx.getImageData(0, 0, W, H);
  gradedImageData = null;
  gradedLookRef = null;
}

function ensureGradedBuffer(look) {
  if (!sourceImageData || !look) {
    gradedImageData = null;
    gradedLookRef = null;
    return;
  }
  if (gradedLookRef === look && gradedImageData && gradedImageData.width === sourceImageData.width) {
    return;
  }
  const { width: W, height: H, data: src } = sourceImageData;
  const out = new Uint8ClampedArray(src.length);
  const evalFn = buildPreviewEvaluator(look);

  // Build fast 33x33x33 RGB LUT once (~35k evals -> <8ms) so 1080p photo grading is instant!
  const N = 33;
  const lut = new Uint8Array(N * N * N * 3);
  let p = 0;
  for (let bi = 0; bi < N; bi++) {
    const b = bi / (N - 1);
    for (let gi = 0; gi < N; gi++) {
      const g = gi / (N - 1);
      for (let ri = 0; ri < N; ri++) {
        const r = ri / (N - 1);
        const [ro, go, bo] = evalFn(r, g, b);
        lut[p++] = Math.round(ro * 255);
        lut[p++] = Math.round(go * 255);
        lut[p++] = Math.round(bo * 255);
      }
    }
  }

  const scale = (N - 1) / 255;
  for (let i = 0; i < src.length; i += 4) {
    const ri = Math.round(src[i] * scale);
    const gi = Math.round(src[i + 1] * scale);
    const bi = Math.round(src[i + 2] * scale);
    const idx = ((bi * N + gi) * N + ri) * 3;
    out[i] = lut[idx];
    out[i + 1] = lut[idx + 1];
    out[i + 2] = lut[idx + 2];
    out[i + 3] = 255;
  }
  gradedImageData = new ImageData(out, W, H);
  gradedLookRef = look;
}

function scheduleRenderPreview() {
  if (rafPending) return;
  rafPending = true;
  requestAnimationFrame(() => {
    rafPending = false;
    renderPreview();
  });
}

function renderPreview() {
  if (!sourceImageData) return;
  const { width: W, height: H, data: src } = sourceImageData;
  const look = looks[selectedIdx];
  const splitX = Math.round((splitPct / 100) * W);

  $("splitLine").style.left = `${splitPct}%`;
  $("lookBadge").textContent = look ? `${look.name} (${Math.round(strength * 100)}%)` : "None";
  $("previewTitle").textContent = look ? `${look.name}` : "Preview";

  if (!look || strength <= 0) {
    ctx.putImageData(sourceImageData, 0, 0);
    return;
  }

  ensureGradedBuffer(look);
  const grd = gradedImageData.data;
  const out = ctx.createImageData(W, H);
  const dst = out.data;

  if (strength >= 0.999) {
    for (let y = 0; y < H; y++) {
      const row = y * W * 4;
      const mid = row + splitX * 4;
      const end = row + W * 4;
      dst.set(src.subarray(row, mid), row);
      dst.set(grd.subarray(mid, end), mid);
    }
  } else {
    const s = strength;
    const invS = 1 - s;
    for (let y = 0; y < H; y++) {
      const row = y * W * 4;
      const mid = row + splitX * 4;
      dst.set(src.subarray(row, mid), row);
      for (let i = mid; i < row + W * 4; i += 4) {
        dst[i] = (src[i] * invS + grd[i] * s) | 0;
        dst[i + 1] = (src[i + 1] * invS + grd[i + 1] * s) | 0;
        dst[i + 2] = (src[i + 2] * invS + grd[i + 2] * s) | 0;
        dst[i + 3] = 255;
      }
    }
  }
  ctx.putImageData(out, 0, 0);
}

function renderInspector() {
  const look = looks[selectedIdx];
  const svg = $("curveSvg");
  const mGrid = $("matrixGrid");
  if (!look) {
    svg.innerHTML = "";
    mGrid.innerHTML = "";
    return;
  }

  // Draw Stock curve (dashed) & Look gamma96 (amber)
  const ptsStock = STOCK_GAMMA96.slice(0, 80).map((v, i) => `${(i / 79) * 240 + 10},${120 - (v / 1023) * 110}`).join(" ");
  const ptsLook = look.gamma96.slice(0, 80).map((v, i) => `${(i / 79) * 240 + 10},${120 - (v / 1023) * 110}`).join(" ");
  svg.innerHTML = `
    <line x1="10" y1="120" x2="250" y2="10" stroke="#334155" stroke-dasharray="3 3" stroke-width="1"/>
    <polyline points="${ptsStock}" fill="none" stroke="#64748b" stroke-width="1.5" stroke-dasharray="4 3"/>
    <polyline points="${ptsLook}" fill="none" stroke="#f59e0b" stroke-width="2.2"/>
  `;

  mGrid.innerHTML = look.matrix
    .map((v) => `<div class="matrix-cell">${(v / 1024).toFixed(3)}</div>`)
    .join("");
}

function renderList() {
  const list = $("lookList");
  $("slotCounter").textContent = `${looks.length} / ${MAX_SLOTS}`;
  $("btnExport").disabled = looks.length === 0;

  if (selectedIdx >= looks.length) selectedIdx = Math.max(0, looks.length - 1);

  list.innerHTML = "";
  looks.forEach((look, idx) => {
    const item = document.createElement("div");
    item.className = "look-item" + (idx === selectedIdx ? " active" : "");
    item.innerHTML = `
      <div class="look-num">${String(idx + 1).padStart(2, "0")}</div>
      <input class="look-name-input" type="text" maxlength="31" value="${look.name.replace(/"/g, "&quot;")}" />
      <div class="look-actions">
        <button class="ghost" data-act="up" title="Up">↑</button>
        <button class="ghost" data-act="down" title="Down">↓</button>
        <button class="ghost" data-act="del" title="Remove">✕</button>
      </div>
    `;
    item.addEventListener("click", (e) => {
      if (e.target.tagName === "BUTTON") return;
      selectedIdx = idx;
      renderList();
      renderPreview();
      renderInspector();
    });
    const inp = item.querySelector("input");
    inp.addEventListener("input", () => {
      look.name = inp.value || `Look ${idx + 1}`;
      look.id = slugifyId(look.name, `look-${idx + 1}`);
      if (idx === selectedIdx) $("lookBadge").textContent = `${look.name} (${Math.round(strength * 100)}%)`;
    });
    item.querySelector('[data-act="up"]').addEventListener("click", () => {
      if (idx > 0) {
        [looks[idx - 1], looks[idx]] = [looks[idx], looks[idx - 1]];
        selectedIdx = idx - 1;
        renderList();
        renderPreview();
        renderInspector();
      }
    });
    item.querySelector('[data-act="down"]').addEventListener("click", () => {
      if (idx < looks.length - 1) {
        [looks[idx + 1], looks[idx]] = [looks[idx], looks[idx + 1]];
        selectedIdx = idx + 1;
        renderList();
        renderPreview();
        renderInspector();
      }
    });
    item.querySelector('[data-act="del"]').addEventListener("click", () => {
      looks.splice(idx, 1);
      renderList();
      renderPreview();
      renderInspector();
    });
    list.appendChild(item);
  });
}

async function handleFiles(fileList) {
  let added = 0;
  for (const file of fileList) {
    if (looks.length >= MAX_SLOTS) {
      setToast(`Đã đạt tối đa ${MAX_SLOTS} màu / gói!`, true);
      break;
    }
    try {
      if (/\.cube$/i.test(file.name)) {
        const text = await file.text();
        const rec = convertCubeTextToRecipe(text, file.name);
        looks.push(rec);
        added++;
      } else if (/\.bin$/i.test(file.name)) {
        const ab = await file.arrayBuffer();
        const bundle = decodeBundle(new Uint8Array(ab));
        for (const rec of bundle.looks) {
          if (looks.length >= MAX_SLOTS) break;
          looks.push(rec);
          added++;
        }
      }
    } catch (err) {
      setToast(`${file.name}: ${err.message}`, true);
    }
  }
  if (added > 0) {
    selectedIdx = looks.length - 1;
    setToast(`Đã thêm ${added} màu phim! (${looks.length}/${MAX_SLOTS})`);
    renderList();
    renderPreview();
    renderInspector();
  }
}

// ---- Wire UI Events ----
const dz = $("dropzone");
const fi = $("fileInput");
dz.addEventListener("click", () => fi.click());
$("btnImportFile").addEventListener("click", () => fi.click());
fi.addEventListener("change", () => { handleFiles(fi.files); fi.value = ""; });
dz.addEventListener("dragover", (e) => { e.preventDefault(); dz.classList.add("dragover"); });
dz.addEventListener("dragleave", () => dz.classList.remove("dragover"));
dz.addEventListener("drop", (e) => {
  e.preventDefault();
  dz.classList.remove("dragover");
  handleFiles(e.dataTransfer.files);
});

$("btnLoadStarter").addEventListener("click", () => {
  const starters = createStarterFilmLooks();
  let added = 0;
  for (const s of starters) {
    if (looks.length >= MAX_SLOTS) break;
    looks.push(s);
    added++;
  }
  selectedIdx = Math.max(0, looks.length - added);
  setToast(`Đã thêm ${added} màu phim mẫu (Kodak / Fuji / Leica / ARRI)!`);
  renderList();
  renderPreview();
  renderInspector();
});

$("btnExport").addEventListener("click", async () => {
  try {
    const bytes = packBundle(looks);
    let fname = ($("bundleName").value || "my_films.bin").trim();
    if (!fname.toLowerCase().endsWith(".bin")) fname += ".bin";

    // Native Desktop (.exe) Save Dialog via PyWebView
    if (window.pywebview && window.pywebview.api && window.pywebview.api.save_bin) {
      let binary = "";
      for (let i = 0; i < bytes.length; i++) binary += String.fromCharCode(bytes[i]);
      const res = await window.pywebview.api.save_bin(fname, btoa(binary));
      if (res && res.ok) {
        setToast(`Đã lưu ${res.path} (${(res.bytes / 1024).toFixed(1)} KiB, ${looks.length} màu)!`);
      } else if (res && !res.cancelled) {
        setToast(res.error || "Lưu file thất bại", true);
      }
      return;
    }

    if (window.showSaveFilePicker) {
      const handle = await window.showSaveFilePicker({
        suggestedName: fname,
        types: [{ description: "Sony A7C ZVLOOK01 Bundle", accept: { "application/octet-stream": [".bin"] } }],
      });
      const writable = await handle.createWritable();
      await writable.write(bytes);
      await writable.close();
      setToast(`Đã lưu ${fname} (${(bytes.length / 1024).toFixed(1)} KiB, ${looks.length} màu) thành công!`);
      return;
    }
    const blob = new Blob([bytes], { type: "application/octet-stream" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = fname;
    a.click();
    URL.revokeObjectURL(url);
    setToast(`Đã tải xuống ${fname} (${(bytes.length / 1024).toFixed(1)} KiB, ${looks.length} màu)!`);
  } catch (err) {
    if (err.name !== "AbortError") setToast(err.message, true);
  }
});

function bytesToBase64(bytes) {
  let binary = "";
  for (let i = 0; i < bytes.length; i++) binary += String.fromCharCode(bytes[i]);
  return btoa(binary);
}

function base64ToBytes(b64) {
  const bin = atob(b64);
  const u8 = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
  return u8;
}

async function refreshSdPacks() {
  const box = $("sdPacksBox");
  if (!box) return;
  if (!window.pywebview?.api?.list_sd_packs) {
    box.innerHTML = "ℹ️ Chức năng quản lý thẻ SD hoạt động trong bản app <b>.exe</b>.";
    return;
  }
  box.innerHTML = "⏳ Đang đọc thư mục /ZVC/ trên thẻ SD / máy ảnh...";
  try {
    const res = await window.pywebview.api.list_sd_packs();
    if (!res || !res.drive) {
      box.innerHTML = "⚪ Chưa thấy thẻ SD / máy ảnh A7C (cắm dây USB chế độ Mass Storage hoặc cắm thẻ SD vào PC).";
      return;
    }
    const packs = res.packs || [];
    if (packs.length === 0) {
      box.innerHTML = `✅ Đã nhận <b>${res.drive}</b> — Thư mục <code>/ZVC/</code> hiện đang trống. Bấm nút Xanh bên trái để nạp gói màu đầu tiên!`;
      return;
    }
    box.innerHTML = "";
    packs.forEach((p) => {
      const card = document.createElement("div");
      card.style.cssText = "background:rgba(0,0,0,0.28);border:1px solid var(--border);border-radius:8px;padding:8px 10px;margin-bottom:8px";
      const warnHtml = p.warn_long_name
        ? `<span style="color:var(--accent);font-size:11px;margin-left:6px">⚠️ Tên dài &gt;8 ký tự (nên bấm Mở sửa để lưu lại chuẩn 8.3)</span>`
        : "";
      const head = document.createElement("div");
      head.style.cssText = "display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:6px";
      head.innerHTML = `<div><strong style="color:var(--text)">${p.name}</strong> <span class="pill" style="margin-left:4px">${p.valid ? `${p.count} màu` : "Lỗi file"} · ${(p.bytes / 1024).toFixed(1)} KiB</span>${warnHtml}</div>`;

      const btns = document.createElement("div");
      btns.style.cssText = "display:flex;gap:6px";

      const btnEdit = document.createElement("button");
      btnEdit.textContent = "✏️ Mở sửa";
      btnEdit.style.cssText = "padding:4px 9px;font-size:11.5px";
      btnEdit.addEventListener("click", async () => {
        try {
          const r = await window.pywebview.api.read_sd_pack(p.name);
          if (!r || !r.ok) { setToast(r?.error || "Không đọc được file", true); return; }
          const decoded = decodeBundle(base64ToBytes(r.b64));
          looks = Array.isArray(decoded) ? decoded : (decoded.looks || []);
          selectedIdx = 0;
          gradedLookRef = null;
          $("bundleName").value = p.name;
          renderList();
          renderPreview();
          renderInspector();
          $("lookList")?.scrollTo({ top: 0, behavior: "smooth" });
          setToast(`✅ Đã mở ${p.name} (${looks.length} màu) lên danh sách bên trái — bấm ✕ xóa màu thừa, thêm .cube mới rồi bấm nút Xanh để lưu đè!`);
        } catch (err) {
          setToast(err.message, true);
        }
      });

      const btnDel = document.createElement("button");
      btnDel.textContent = "🗑️ Xóa";
      btnDel.style.cssText = "padding:4px 9px;font-size:11.5px;color:#ff8a8a;border-color:rgba(255,90,90,0.35)";
      btnDel.addEventListener("click", async () => {
        if (!confirm(`Xóa vĩnh viễn gói màu ${p.name} khỏi thẻ SD (/ZVC/)?`)) return;
        const r = await window.pywebview.api.delete_sd_pack(p.name);
        if (r && r.ok) {
          setToast(`🗑️ Đã xóa ${p.name} khỏi thẻ SD!`);
          refreshSdPacks();
        } else {
          setToast(r?.error || "Xóa thất bại", true);
        }
      });

      btns.appendChild(btnEdit);
      btns.appendChild(btnDel);
      head.appendChild(btns);
      card.appendChild(head);

      const chips = document.createElement("div");
      chips.style.cssText = "display:flex;flex-wrap:wrap;gap:4px";
      if (p.looks && p.looks.length > 0) {
        p.looks.forEach((nm, idx) => {
          const sp = document.createElement("span");
          sp.style.cssText = "background:rgba(255,255,255,0.06);border:1px solid rgba(255,255,255,0.09);border-radius:5px;padding:2px 6px;font-size:11px;color:var(--text)";
          sp.textContent = `${idx + 1}. ${nm}`;
          chips.appendChild(sp);
        });
      } else {
        chips.innerHTML = `<span style="color:var(--danger);font-size:11px">Không giải mã được danh sách màu trong file này.</span>`;
      }
      card.appendChild(chips);
      box.appendChild(card);
    });
  } catch (err) {
    box.innerHTML = `<span style="color:var(--danger)">Lỗi quét /ZVC/: ${err.message}</span>`;
  }
}

$("btnRefreshSdPacks")?.addEventListener("click", refreshSdPacks);

function getSelectedFw() {
  return $("fwTargetSelect")?.value || "2.02";
}

function updateModDriverBox(res) {
  const mbox = $("modDriverStatusBox");
  if (!mbox) return;
  const fw = getSelectedFw();
  const ver = res.libusb0_ver ? `v${res.libusb0_ver}` : "";
  if (fw === "2.03") {
    const trState = res.fw203_registered
      ? (lang === "en" ? `<span style="color:var(--emerald)">✅ FW 2.03 CameraTransport registered</span>` : `<span style="color:var(--emerald)">✅ Đã gắn CameraTransport FW 2.03</span>`)
      : (lang === "en" ? `<span style="color:var(--accent)">⚠️ FW 2.03 mode: call <code>register_fw203_transport()</code> to attach your transport</span>` : `<span style="color:var(--accent)">⚠️ Chế độ FW 2.03: cần đăng ký <code>register_fw203_transport()</code> từ bên ngoài</span>`);
    const payState = res.fw203_payloads_ready
      ? (lang === "en" ? "build_fw203 ready ✓" : "build_fw203 sẵn sàng ✓")
      : (lang === "en" ? "build_fw203 missing" : "thiếu build_fw203/");
    mbox.innerHTML = `${trState} · <code>${payState}</code>`;
    return;
  }
  if (res.zadig_ready) {
    const tag = res.is_zadig_28
      ? `<b>Zadig 2.8 (${ver} — Chuẩn ✓)</b>`
      : ver
        ? `<b>libusb-win32 ${ver}</b> <span style="color:var(--accent)">(Khuyên dùng Zadig 2.8 nếu gặp lỗi)</span>`
        : `<b>Zadig libusb-win32</b>`;
    mbox.innerHTML = `<span style="color:var(--emerald)">✅ Đã nhận <b>${res.cam_detail}</b> · ${tag} — Sẵn sàng bấm Mod / Về zin!</span>`;
  } else if (res.driver_mode === "stock") {
    mbox.innerHTML = `<span style="color:var(--accent)">⚠️ Máy ảnh đang chạy <b>driver gốc Windows</b> (chỉ nạp được màu LUT). Hãy bấm <b>🔧 Mở Zadig 2.8</b> cài <code>libusb-win32</code> rồi bấm <b>Quét thiết bị</b> trước khi cài Mod / Về zin!</span>`;
  } else {
    mbox.innerHTML = `<span>⚪ Chưa thấy Sony A7C (<code>054C:0D29</code> / <code>054C:0336</code>) với driver <b>Zadig 2.8 (libusb-win32)</b>.${ver ? ` (Đã có libusb0 ${ver})` : ""}</span>`;
  }
}

let usbPollBusy = false;
let usbActionActive = false;

async function pollCameraUsb() {
  const box = $("camUsbLiveBox");
  if (!box || usbPollBusy || usbActionActive || !window.pywebview?.api?.check_camera_usb) return;
  usbPollBusy = true;
  try {
    const res = await window.pywebview.api.check_camera_usb();
    const fw = getSelectedFw();
    if (res && res.connected) {
      if (res.mode === "stock_msc") {
        box.innerHTML = lang === "en"
          ? `<span style="color:var(--accent)">🟡 Connected Sony α7C · Driver: <b>Stock Windows Mass Storage</b> (${res.drive}) · Ready for LUTs (install Zadig for Mod / Restore)</span>`
          : `<span style="color:var(--accent)">🟡 Đã nhận Sony α7C · Driver: <b>Windows gốc (Mass Storage)</b> (${res.drive}) · Nạp LUT OK (cần Zadig để cài Mod / Về zin)</span>`;
      } else {
        const modeLbl = res.mode === "service" ? "Service Mode" : "Mass Storage";
        const fwNote = fw === "2.03"
          ? (res.fw203_ready
            ? (lang === "en" ? " · Target: <b>FW 2.03 Ready ✓</b>" : " · Đang chọn: <b>FW 2.03 Sẵn sàng ✓</b>")
            : (lang === "en" ? " · <span style=\"color:var(--accent)\">FW 2.03 transport not registered</span>" : " · <span style=\"color:var(--accent)\">Chưa gắn transport FW 2.03</span>"))
          : (lang === "en" ? " · Target: <b>FW 2.02 Ready ✓</b>" : " · Đang chọn: <b>FW 2.02 Sẵn sàng ✓</b>");
        box.innerHTML = lang === "en"
          ? `<span style="color:var(--emerald)">🟢 Connected Sony α7C · Driver: <b>${res.driver}</b> (<code>${res.pid}</code> · ${modeLbl})${fwNote}</span>`
          : `<span style="color:var(--emerald)">🟢 Đã nhận Sony α7C · Driver: <b>${res.driver}</b> (<code>${res.pid}</code> · ${modeLbl})${fwNote}</span>`;
      }
    } else {
      box.innerHTML = lang === "en"
        ? `<span>⚪ Sony α7C not detected (Power on camera &amp; connect USB cable)</span>`
        : `<span>⚪ Chưa thấy máy ảnh Sony α7C (Hãy bật máy và cắm cáp USB)</span>`;
    }
  } catch (_) {
    // ignore transient poll errors
  } finally {
    usbPollBusy = false;
  }
}

$("fwTargetSelect")?.addEventListener("change", () => {
  runScanDevices();
  pollCameraUsb();
});

async function ensureZadigDriverReady(actionLabel) {
  if (!window.pywebview?.api?.scan_devices) return true;
  const res = await window.pywebview.api.scan_devices();
  updateModDriverBox(res);
  if (res.zadig_ready) return true;

  if (res.driver_mode === "stock") {
    alert(
      `⚠️ KHÔNG THỂ CHẠY "${actionLabel}" KHI ĐANG DÙNG DRIVER GỐC WINDOWS!\n\n` +
      `Máy ảnh Sony A7C hiện đang nhận ổ đĩa bằng driver gốc (chỉ dùng để nạp màu LUT).\n\n` +
      `Cách chuyển sang driver Zadig:\n` +
      `1. Mở Zadig → Options → List All Devices → chọn "ILCE-7C" (054C:0D29)\n` +
      `2. Chọn driver "libusb-win32" → bấm Replace Driver\n` +
      `3. Quay lại app bấm "🔍 Quét thiết bị" rồi bấm "${actionLabel}"!`
    );
  } else {
    alert(
      `⚠️ CHƯA NHẬN ĐƯỢC MÁY ẢNH SONY A7C QUA DRIVER ZADIG!\n\n` +
      `Trạng thái hiện tại: ${res.cam_detail || "Chưa thấy thiết bị 054C"}\n\n` +
      `Kiểm tra lại:\n` +
      `• Bật nguồn máy ảnh, USB Connection = Mass Storage, Bluetooth = ON\n` +
      `• Cắm thẳng cáp USB-C vào PC (không qua hub)\n` +
      `• Mở Zadig → cài driver "libusb-win32" cho ILCE-7C (054C:0D29 và 054C:0336)\n` +
      `• Sau đó bấm "🔍 Quét thiết bị" rồi thử lại!`
    );
  }
  setToast(`⚠️ Cần cài driver Zadig (libusb-win32) trước khi chạy ${actionLabel}!`, true);
  return false;
}

async function runScanDevices() {
  const box = $("deviceStatusBox");
  if (!window.pywebview?.api?.scan_devices) {
    box.innerHTML = "ℹ️ Chế độ trình duyệt web — dùng bản <b>.exe</b> để quét thẻ SD &amp; Sony A7C.";
    return;
  }
  box.innerHTML = "⏳ Đang quét thẻ SD và cổng USB Sony A7C...";
  try {
    const res = await window.pywebview.api.scan_devices();
    updateModDriverBox(res);
    const camOk = res.zadig_ready;
    const sdLine = res.sd_drives && res.sd_drives.length > 0
      ? `<span style="color:var(--emerald)">✅ Đã nhận Máy ảnh A7C / Thẻ SD: <b>${res.sd_drives.join(", ")}</b> — Bấm nút Xanh để nạp 1-Click!</span>`
      : camOk
        ? `<span style="color:var(--accent)">⚠️ Máy ảnh đang dùng driver Zadig (Windows ẩn ổ đĩa) — gỡ Zadig để cắm là nhận ổ đĩa, hoặc cắm thẻ SD qua đầu đọc thẻ!</span>`
        : `<span>⚪ Chưa thấy máy ảnh A7C / thẻ SD — hãy cắm dây USB (chế độ Mass Storage) hoặc cắm thẻ SD vào PC rồi bấm <b>Quét thiết bị</b>.</span>`;
    box.innerHTML = sdLine;
    refreshSdPacks();
  } catch (err) {
    box.innerHTML = `<span style="color:var(--danger)">Lỗi quét thiết bị: ${err.message}</span>`;
  }
}

$("btnScanDev").addEventListener("click", runScanDevices);
$("btnOpenZadig")?.addEventListener("click", async () => {
  if (!window.pywebview?.api?.open_zadig) return;
  const r = await window.pywebview.api.open_zadig();
  if (r && r.launched) {
    setToast(`🔧 Đã mở ${r.launched} — chọn Options → List All Devices → ILCE-7C → libusb-win32 → Replace Driver!`);
  } else if (r && r.opened_url) {
    setToast("🌐 Đã mở trang tải Zadig 2.8 chính thức (đặt file zadig-2.8.exe cạnh app để mở nhanh 1-click)!");
  } else if (r && r.error) {
    setToast(r.error, true);
  }
});

$("btnSaveSD").addEventListener("click", async () => {
  try {
    if (!window.pywebview?.api?.save_to_sd) {
      setToast("Chức năng này hoạt động trong bản app .exe!", true);
      return;
    }
    const bytes = packBundle(looks);
    let fname = ($("bundleName").value || "my_films.bin").trim();
    if (!fname.toLowerCase().endsWith(".bin")) fname += ".bin";
    setToast("Đang dò thẻ nhớ SD...");
    const res = await window.pywebview.api.save_to_sd(fname, bytesToBase64(bytes));
    if (res && res.ok) {
      setToast(`✅ Đã nạp ${looks.length} màu vào ${res.path} (${(res.bytes / 1024).toFixed(1)} KiB)! Rút cáp → Look Picker → Import → Scan → chọn ${res.filename || fname} → Load!`);
      refreshSdPacks();
    } else {
      setToast(res?.error || "Không tìm thấy thẻ SD", true);
    }
  } catch (err) {
    setToast(err.message, true);
  }
});

$("btnInstallAutoBoot")?.addEventListener("click", async () => {
  const btn = $("btnInstallAutoBoot");
  const fw = getSelectedFw();
  try {
    if (fw === "2.02") {
      if (!window.pywebview?.api?.install_auto_boot) {
        setToast("Chức năng cài Auto-Boot hoạt động trong bản app .exe!", true);
        return;
      }
      if (!(await ensureZadigDriverReady("Kiểu 2: Cài Auto-Boot"))) return;
    } else if (!window.pywebview?.api?.fw203_install_autoboot) {
      setToast("Chức năng cài Auto-Boot FW 2.03 hoạt động trong bản app .exe!", true);
      return;
    }
    const ok = confirm(
      lang === "en"
        ? `⚡ TYPE 2: INSTALL AUTO-BOOT (Sony α7C FW ${fw})\n\n• Battery > 50%, Bluetooth = ON, Airplane Mode = OFF\n• Do NOT unplug USB for 5–10s\n• Automatic backup saved to Documents\\A7C-LUT-Studio-Backup\n\nContinue?`
        : `⚡ CÀI ĐẶT KIỂU 2: AUTO-BOOT (Sony α7C FW ${fw} — Rút pin không mất Mod)\n\n• Pin > 50%, đã bật Bluetooth = ON & tắt Airplane Mode\n• KHÔNG rút cáp USB trong 5–10 giây khi đang cài\n• App tự động sao lưu vào Documents\\A7C-LUT-Studio-Backup trước khi ghi\n\nBạn muốn tiếp tục cài Auto-Boot?`
    );
    if (!ok) return;
    btn.disabled = true;
    usbActionActive = true;
    setToast(lang === "en" ? `⏳ Backing up & installing FW ${fw} Auto-Boot (DO NOT unplug)...` : `⏳ Đang sao lưu & cài đặt Auto-Boot FW ${fw} (KHÔNG rút cáp)...`);
    const res = fw === "2.03"
      ? await window.pywebview.api.fw203_install_autoboot()
      : await window.pywebview.api.install_auto_boot();
    if (res && res.ok) {
      setToast(
        lang === "en"
          ? `✅ FW ${fw} AUTO-BOOT INSTALLED! Backup: ${res.backup_dir}. Unplug USB → power off → pull battery 10s → power on!`
          : `✅ CÀI AUTO-BOOT FW ${fw} THÀNH CÔNG! Đã sao lưu tại ${res.backup_dir}. Hãy rút cáp → tắt máy → tháo pin 10 giây → lắp pin bật lại!`
      );
    } else {
      setToast(res?.error || "Cài Auto-Boot thất bại", true);
    }
  } catch (err) {
    setToast(err.message, true);
  } finally {
    usbActionActive = false;
    btn.disabled = false;
  }
});

$("btnRestoreStock")?.addEventListener("click", async () => {
  const btn = $("btnRestoreStock");
  const fw = getSelectedFw();
  try {
    if (fw === "2.02") {
      if (!window.pywebview?.api?.uninstall_auto_boot) {
        setToast("Chức năng Về zin 100% hoạt động trong bản app .exe!", true);
        return;
      }
      if (!(await ensureZadigDriverReady("Về zin 100%"))) return;
    } else if (!window.pywebview?.api?.fw203_uninstall_autoboot) {
      setToast("Chức năng Về zin FW 2.03 hoạt động trong bản app .exe!", true);
      return;
    }
    const ok = confirm(
      lang === "en"
        ? `🔄 RESTORE 100% STOCK (Sony α7C FW ${fw})\n\nRemoves /etc/ld.so.preload and /setting/a7c_boot completely.\nContinue?`
        : `🔄 VỀ ZIN 100% (Sony α7C FW ${fw})\n\nApp sẽ xóa hoàn toàn /etc/ld.so.preload và /setting/a7c_boot trên máy ảnh.\n\nBạn chắc chắn muốn gỡ Mod và đưa máy về zin 100%?`
    );
    if (!ok) return;
    btn.disabled = true;
    usbActionActive = true;
    setToast(lang === "en" ? `⏳ Restoring FW ${fw} camera to 100% stock...` : `⏳ Đang gỡ sạch Auto-Boot FW ${fw} và đưa máy ảnh về zin...`);
    const res = fw === "2.03"
      ? await window.pywebview.api.fw203_uninstall_autoboot()
      : await window.pywebview.api.uninstall_auto_boot();
    if (res && res.ok) {
      setToast(
        lang === "en"
          ? `✅ FW ${fw} RESTORED TO 100% STOCK! Unplug USB → power off → pull battery 10s.`
          : `✅ ĐÃ VỀ ZIN 100% (FW ${fw})! Hãy rút cáp USB → tắt máy → tháo pin 10 giây → lắp lại là nguyên bản!`
      );
    } else {
      setToast(res?.error || "Gỡ Auto-Boot thất bại", true);
    }
  } catch (err) {
    setToast(err.message, true);
  } finally {
    usbActionActive = false;
    btn.disabled = false;
  }
});

$("btnUploadPhoto").addEventListener("click", () => $("photoInput").click());
$("photoInput").addEventListener("change", () => {
  const f = $("photoInput").files[0];
  if (!f) return;
  const img = new Image();
  img.onload = () => {
    const maxW = 1080;
    const scale = Math.min(1, maxW / img.width);
    canvas.width = Math.round(img.width * scale);
    canvas.height = Math.round(img.height * scale);
    ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
    sourceImageData = ctx.getImageData(0, 0, canvas.width, canvas.height);
    gradedImageData = null;
    gradedLookRef = null;
    renderPreview();
    URL.revokeObjectURL(img.src);
  };
  img.src = URL.createObjectURL(f);
});

$("strengthSlider").addEventListener("input", (e) => {
  strength = Number(e.target.value) / 100;
  $("strengthVal").textContent = `${e.target.value}%`;
  scheduleRenderPreview();
});

$("splitSlider").addEventListener("input", (e) => {
  splitPct = Number(e.target.value);
  $("splitVal").textContent = `${splitPct}%`;
  scheduleRenderPreview();
});

$("btnLang").addEventListener("click", () => {
  lang = lang === "vi" ? "en" : "vi";
  applyI18n();
});

// ---- Boot with studio image & 8 starter film looks ready to test ----
applyI18n();
drawStudioTestImage();
looks = createStarterFilmLooks();
selectedIdx = 0;
renderList();
renderPreview();
renderInspector();
setToast("Sẵn sàng 18 màu phim (Fuji, Canon, Ricoh, Kodak, Leica, ARRI)! Cắm máy ảnh / thẻ SD rồi bấm nút Xanh để nạp.");
window.addEventListener("pywebviewready", () => {
  runScanDevices();
  pollCameraUsb();
});
setTimeout(() => {
  if (window.pywebview?.api?.scan_devices) runScanDevices();
  if (window.pywebview?.api?.check_camera_usb) pollCameraUsb();
}, 600);
setInterval(pollCameraUsb, 2000);

// === UNIFIED EN/VI SYNC & FW 2.03 PLUGIN PICKER ===
function detectActiveLang() {
  const txt = document.body ? document.body.innerText : "";
  return txt.includes("1-Click Save Colors") ? "en" : "vi";
}

const _EXACT_I18N_MAP = [
  [
    "Chưa thấy máy ảnh A7C / thẻ SD — hãy cắm dây USB (chế độ Mass Storage) hoặc cắm thẻ SD vào PC rồi bấm Quét thiết bị.",
    "A7C camera / SD card not detected — connect USB cable (Mass Storage mode) or insert SD card into PC and click Scan Device."
  ],
  [
    "Chưa thấy thẻ SD / máy ảnh A7C (cắm dây USB chế độ Mass Storage hoặc cắm thẻ SD vào PC).",
    "SD card / A7C camera not detected (connect USB cable in Mass Storage mode or insert SD card into PC)."
  ],
  [
    "Sẵn sàng 18 màu phim (Fuji, Canon, Ricoh, Kodak, Leica, ARRI)! Cắm máy ảnh / thẻ SD rồi bấm nút Xanh để nạp.",
    "Ready with 18 film looks (Fuji, Canon, Ricoh, Kodak, Leica, ARRI)! Connect camera / SD card and click the Green button to load."
  ]
];

function syncAllUiLanguages() {
  const lang = detectActiveLang();

  // 1. Dịch nút Chọn thư mục Plugin FW 2.03
  const bar = document.getElementById("fw203PluginBar");
  const btn = document.getElementById("btnPickFw203Plugin");
  if (bar) {
    const fw = (typeof getSelectedFw === "function") ? getSelectedFw() : "2.03";
    bar.style.display = (fw === "2.03") ? "block" : "none";
  }
  if (btn) {
    btn.textContent = lang === "en"
      ? "📂 Select FW 2.03 Plugin Folder (plugins/)"
      : "📂 Chọn thư mục Plugin FW 2.03 (plugins/)";
  }

  // 2. Dịch toàn bộ các dòng trạng thái còn sót lại (chuẩn hóa khoảng trắng)
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, null);
  let node;
  while ((node = walker.nextNode())) {
    const raw = node.nodeValue;
    if (!raw || !raw.trim()) continue;
    const norm = raw.replace(/\s+/g, " ").trim();
    for (const [viStr, enStr] of _EXACT_I18N_MAP) {
      if (lang === "en" && norm === viStr) {
        node.nodeValue = raw.replace(raw.trim(), enStr);
      } else if (lang === "vi" && norm === enStr) {
        node.nodeValue = raw.replace(raw.trim(), viStr);
      }
    }
    if (lang === "en" && norm.startsWith("✅ Đã gắn thành công Plugin FW 2.03:")) {
      node.nodeValue = raw.replace("✅ Đã gắn thành công Plugin FW 2.03:", "✅ FW 2.03 Plugin folder linked:");
    } else if (lang === "vi" && norm.startsWith("✅ FW 2.03 Plugin folder linked:")) {
      node.nodeValue = raw.replace("✅ FW 2.03 Plugin folder linked:", "✅ Đã gắn thành công Plugin FW 2.03:");
    }
  }
}

setInterval(syncAllUiLanguages, 400);
document.addEventListener("click", () => setTimeout(syncAllUiLanguages, 50));
document.addEventListener("change", () => setTimeout(syncAllUiLanguages, 50));

document.getElementById("btnPickFw203Plugin")?.addEventListener("click", async () => {
  const lang = detectActiveLang();
  const api = window.pywebview && window.pywebview.api;
  if (!api || typeof api.select_fw203_plugin_dir !== "function") {
    setToast(lang === "en"
      ? "⏳ Initializing API bridge, please click again in 1 second..."
      : "⏳ Giao diện đang khởi tạo cầu nối API, hãy bấm lại sau 1 giây...", true);
    return;
  }
  const res = await api.select_fw203_plugin_dir();
  if (res?.cancelled) return;
  if (res?.ok) {
    setToast(lang === "en"
      ? "✅ FW 2.03 Plugin folder linked: " + res.plugin_dir
      : "✅ Đã gắn thành công Plugin FW 2.03: " + res.plugin_dir);
  } else {
    setToast(lang === "en"
      ? "❌ Failed to load FW 2.03 Plugin: " + (res?.error || "Missing cam.py / pmca")
      : "❌ Lỗi nạp Plugin FW 2.03: " + (res?.error || "Không tìm thấy cam.py / pmca"), true);
  }
});

// === TRANSLATE REMAINING HTML STATUS BOX ===
setInterval(() => {
  const isEn = document.body && document.body.innerText.includes("1-Click Save Colors");
  document.querySelectorAll("div, span, p").forEach(el => {
    if (el.children.length <= 2) {
      const t = (el.innerText || "").replace(/\s+/g, " ").trim();
      if (isEn && t.includes("Chưa thấy máy ảnh A7C / thẻ SD")) {
        el.innerHTML = el.innerHTML
          .replace("Chưa thấy máy ảnh A7C / thẻ SD — hãy cắm dây USB (chế độ Mass Storage) hoặc cắm thẻ SD vào PC rồi bấm", "A7C camera / SD card not detected — connect USB cable (Mass Storage mode) or insert SD card into PC and click")
          .replace("Quét thiết bị", "Scan Device");
      } else if (!isEn && t.includes("A7C camera / SD card not detected")) {
        el.innerHTML = el.innerHTML
          .replace("A7C camera / SD card not detected — connect USB cable (Mass Storage mode) or insert SD card into PC and click", "Chưa thấy máy ảnh A7C / thẻ SD — hãy cắm dây USB (chế độ Mass Storage) hoặc cắm thẻ SD vào PC rồi bấm")
          .replace("Scan Device", "Quét thiết bị");
      }
    }
  });
}, 400);
