import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="3D Lilies Bouquet", layout="centered")
st.title("3D Lilies Bouquet")

with st.sidebar:
    st.header("Card Settings")
    note_text = st.text_input("Card text", "الف سلامه يا ليلو😍")
    card_bg = st.color_picker("Card color", "#f6efe2")
    card_ink = st.color_picker("Text color", "#c95b7a")

    st.divider()
    st.header("Bouquet Settings")
    point_size = st.slider("Point size", 1.2, 4.2, 2.2, 0.1)
    lily_count = st.slider("Lilies count", 7, 17, 13, 2)
    ribbon_color = st.color_picker("Ribbon color", "#e83e8c")
    auto_rotate = st.checkbox("Auto rotate", value=True)

safe_note = (
    (note_text or "")
    .replace("&", "&amp;")
    .replace("<", "&lt;")
    .replace(">", "&gt;")
    .replace('"', "&quot;")
)

html_code = f"""
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  html, body {{
    margin: 0;
    padding: 0;
    width: 100%;
    height: 100%;
    background: #050507;
    overflow: hidden;
    font-family: "Segoe UI", Tahoma, Arial, sans-serif;
  }}
  #stage {{
    position: relative;
    width: 100%;
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  canvas {{
    width: 100%;
    height: 100%;
    display: block;
    cursor: grab;
  }}
  canvas:active {{
    cursor: grabbing;
  }}
  .note-card {{
    position: absolute;
    left: 50%;
    top: 64%;
    transform: translate(-50%, -50%) rotate(-3deg);
    background: {card_bg};
    color: {card_ink};
    padding: 12px 20px;
    border-radius: 6px;
    border: 2px solid #dfd2be;
    box-shadow: 0 12px 28px rgba(0,0,0,0.65);
    font-size: 21px;
    font-weight: 700;
    text-align: center;
    line-height: 1.35;
    direction: rtl;
    pointer-events: none;
    z-index: 10;
    max-width: 230px;
    white-space: pre-line;
  }}
  .note-card::before {{
    content: "";
    position: absolute;
    top: -26px;
    left: 50%;
    width: 2px;
    height: 26px;
    background: #d8c8b4;
    transform: translateX(-50%);
  }}
</style>
</head>
<body>
<div id="stage">
  <canvas id="scene"></canvas>
  <div class="note-card">{safe_note}</div>
</div>

<script>
const canvas = document.getElementById("scene");
const ctx = canvas.getContext("2d");

const POINT_SIZE = {point_size};
const LILIES_COUNT = {lily_count};
const RIBBON_COLOR = {ribbon_color!r};
const AUTO_ROTATE = {str(auto_rotate).lower()};

function resize() {{
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  canvas.width = canvas.clientWidth * dpr;
  canvas.height = canvas.clientHeight * dpr;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
}}
resize();
window.addEventListener("resize", resize);

function mulberry32(seed) {{
  return function() {{
    let t = seed += 0x6D2B79F5;
    t = Math.imul(t ^ t >>> 15, t | 1);
    t ^= t + Math.imul(t ^ t >>> 7, t | 61);
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  }};
}}
const rng = mulberry32(77);

const pts = [];
function addPt(x, y, z, color, jitter = 0.025) {{
  pts.push({{
    x: x + (rng() - 0.5) * jitter,
    y: y + (rng() - 0.5) * jitter,
    z: z + (rng() - 0.5) * jitter,
    color
  }});
}}

// 1) Stems
for (let s = 0; s < 14; s++) {{
  const ang = (s / 14) * Math.PI * 2;
  const r0 = 0.14 + rng() * 0.14;
  for (let i = 0; i < 120; i++) {{
    const t = i / 120;
    const y = -3.3 + t * 4.2;
    const r = r0 * (1 - t * 0.2) + Math.sin(t * 6 + s) * 0.025;
    addPt(Math.cos(ang) * r, y, Math.sin(ang) * r, t < 0.35 ? "#3c7a38" : "#5ca84c", 0.02);
  }}
}}

// 2) Wrapping cone
for (let i = 0; i < 1800; i++) {{
  const h = rng();
  const y = -2.2 + h * 3.0;
  const radius = 0.42 + Math.pow(h, 0.85) * 1.65;
  const angle = (rng() - 0.5) * Math.PI * 1.35;
  const fold = Math.sin(angle * 7 + h * 5) * 0.07;
  const x = Math.sin(angle) * (radius + fold);
  const z = Math.cos(angle) * radius * 0.65;
  const palette = ["#f7f2fa", "#ebe0f2", "#ffffff", "#e5d5ea"];
  addPt(x, y, z, palette[Math.floor(rng() * palette.length)], 0.025);
}}

// 3) Ribbon
for (let i = 0; i < 1100; i++) {{
  const angle = rng() * Math.PI * 2;
  const y = -1.65 + (rng() - 0.5) * 0.45;
  const r = 0.86 + Math.sin(angle * 4) * 0.04;
  addPt(Math.cos(angle) * r, y, Math.sin(angle) * r * 0.78, RIBBON_COLOR, 0.02);
}}
for (const side of [-1, 1]) {{
  for (let i = 0; i < 240; i++) {{
    const t = rng() * Math.PI * 2;
    const x = side * (0.45 + Math.cos(t) * 0.42);
    const y = -1.78 + Math.sin(t) * 0.22;
    const z = 0.72 + (rng() - 0.5) * 0.2;
    addPt(x, y, z, RIBBON_COLOR, 0.025);
  }}
}}

// 4) Lilies
for (let l = 0; l < LILIES_COUNT; l++) {{
  const phi = l * 2.39996;
  const ring = Math.sqrt(l / LILIES_COUNT);
  const cx = Math.cos(phi) * (0.35 + ring * 1.6);
  const cy = 0.95 + (1 - ring) * 1.4 + (rng() - 0.5) * 0.42;
  const cz = Math.sin(phi) * (0.35 + ring * 1.2);

  for (let p = 0; p < 6; p++) {{
    const pAngle = phi + (p / 6) * Math.PI * 2;
    const tilt = 0.45 + rng() * 0.45;
    for (let k = 0; k < 110; k++) {{
      const u = rng();
      const v = (rng() - 0.5) * 2;
      const width = Math.sin(u * Math.PI) * 0.34;
      const len = u * 0.92;
      const curl = Math.pow(u, 2.2) * 0.32;

      const lx = Math.cos(pAngle) * len - Math.sin(pAngle) * (v * width);
      const lz = Math.sin(pAngle) * len + Math.cos(pAngle) * (v * width);
      const ly = Math.sin(u * Math.PI) * tilt * 0.45 - curl;

      let col = "#ffffff";
      if (u > 0.22 && u < 0.78 && Math.abs(v) < 0.42) {{
        col = rng() < 0.75 ? "#ff4da6" : "#d92682";
      }} else if (u < 0.2) {{
        col = "#9be36b";
      }}
      addPt(cx + lx, cy + ly, cz + lz, col, 0.018);
    }}
  }}

  for (let stIdx = 0; stIdx < 5; stIdx++) {{
    const a = (stIdx / 5) * Math.PI * 2;
    for (let k = 0; k < 18; k++) {{
      const t = k / 18;
      addPt(
        cx + Math.cos(a) * t * 0.28,
        cy + 0.05 + t * 0.46,
        cz + Math.sin(a) * t * 0.28,
        t > 0.82 ? "#ff9900" : "#f3e5ab",
        0.012
      );
    }}
  }}
}}

// 5) Leaves
for (let lf = 0; lf < 16; lf++) {{
  const a = (lf / 16) * Math.PI * 2 + 0.2;
  const baseR = 1.15 + rng() * 0.6;
  for (let k = 0; k < 65; k++) {{
    const u = rng();
    const v = (rng() - 0.5) * 2;
    const x = Math.cos(a) * (baseR + u * 0.62) - Math.sin(a) * v * 0.14 * Math.sin(u * Math.PI);
    const y = 0.25 + u * 1.3 + (rng() - 0.5) * 0.22;
    const z = Math.sin(a) * (baseR + u * 0.62) * 0.75;
    addPt(x, y, z, u > 0.6 ? "#47b347" : "#2b7a38", 0.02);
  }}
}}

let yaw = 0;
let dragging = false;
let lastX = 0;

canvas.addEventListener("pointerdown", (e) => {{
  dragging = true;
  lastX = e.clientX;
}});
window.addEventListener("pointerup", () => {{ dragging = false; }});
window.addEventListener("pointermove", (e) => {{
  if (!dragging) return;
  yaw += (e.clientX - lastX) * 0.01;
  lastX = e.clientX;
}});

function render() {{
  const w = canvas.clientWidth;
  const h = canvas.clientHeight;
  ctx.fillStyle = "#050507";
  ctx.fillRect(0, 0, w, h);

  if (AUTO_ROTATE && !dragging) yaw += 0.012;
  const cosY = Math.cos(yaw);
  const sinY = Math.sin(yaw);

  const projected = [];
  const fov = 6.2;
  const scale = Math.min(w, h) * 0.19;

  for (let i = 0; i < pts.length; i++) {{
    const p = pts[i];
    const rx = p.x * cosY - p.z * sinY;
    const rz = p.x * sinY + p.z * cosY;
    const zCam = rz + 7.6;
    if (zCam <= 0.4) continue;
    const factor = fov / zCam;
    projected.push({{
      sx: w * 0.5 + rx * scale * factor,
      sy: h * 0.52 - (p.y - 0.35) * scale * factor,
      z: zCam,
      r: Math.max(0.8, POINT_SIZE * factor * 0.85),
      color: p.color
    }});
  }}

  projected.sort((a, b) => b.z - a.z);
  for (let i = 0; i < projected.length; i++) {{
    const q = projected[i];
    ctx.fillStyle = q.color;
    ctx.fillRect(q.sx - q.r * 0.5, q.sy - q.r * 0.5, q.r, q.r);
  }}

  requestAnimationFrame(render);
}}
render();
</script>
</body>
</html>
"""

components.html(html_code, height=660)
