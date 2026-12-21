import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="3D Lilies Bouquet", layout="centered")
st.title("3D Lilies Bouquet")

with st.sidebar:
    st.header("Card Settings")
    note_text = st.text_input("Card text", "الف سلامه يا ليلو😍")
    card_bg = st.color_picker("Card color", "#f6efe2")
    card_ink = st.color_picker("Text color", "#c85a7a")

    st.divider()
    st.header("Bouquet Settings")
    point_size = st.slider("Point size", 1.4, 4.5, 2.7, 0.1)
    lily_count = st.slider("Lilies count", 9, 21, 17, 2)
    ribbon_color = st.color_picker("Ribbon color", "#ea4c99")
    auto_rotate = st.checkbox("Auto rotate", value=True)

raw_lines = [line.strip() for line in (note_text or "").splitlines() if line.strip()]
if len(raw_lines) == 1 and "يا " in raw_lines[0]:
    parts = raw_lines[0].split("يا ", 1)
    formatted_note = f"{parts[0].strip()}<br>يا {parts[1].strip()}"
else:
    formatted_note = "<br>".join(
        line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        for line in (raw_lines or ["الف سلامه<br>يا ليلو😍"])
    )

html_code = f"""
<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8" />
<style>
  html, body {{
    margin: 0;
    padding: 0;
    width: 100%;
    height: 100%;
    background: #060608;
    overflow: hidden;
    font-family: "Cairo", "Segoe UI", Tahoma, Arial, sans-serif;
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
    top: 56%;
    transform: translate(-50%, -50%) rotate(-4deg);
    background: {card_bg};
    color: {card_ink};
    padding: 13px 22px;
    border-radius: 5px;
    border: 1.5px solid #e2d5c3;
    box-shadow: 0 14px 32px rgba(0, 0, 0, 0.72);
    font-size: 24px;
    font-weight: 700;
    text-align: center;
    line-height: 1.28;
    direction: rtl;
    pointer-events: none;
    z-index: 20;
    min-width: 185px;
    max-width: 255px;
  }}
  .note-card::before {{
    content: "";
    position: absolute;
    top: -34px;
    left: 50%;
    width: 2px;
    height: 34px;
    background: rgba(235, 222, 205, 0.85);
    transform: translateX(-50%);
  }}
</style>
</head>
<body>
<div id="stage">
  <canvas id="scene"></canvas>
  <div class="note-card">{formatted_note}</div>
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
const rng = mulberry32(99);

const pts = [];
function addPt(x, y, z, color, jitter = 0.02) {{
  pts.push({{
    x: x + (rng() - 0.5) * jitter,
    y: y + (rng() - 0.5) * jitter,
    z: z + (rng() - 0.5) * jitter,
    color
  }});
}}

// 1) Dense stems
for (let s = 0; s < 18; s++) {{
  const ang = (s / 18) * Math.PI * 2;
  const r0 = 0.12 + rng() * 0.12;
  for (let i = 0; i < 150; i++) {{
    const t = i / 150;
    const y = -3.35 + t * 4.25;
    const r = r0 * (1 - t * 0.18) + Math.sin(t * 5 + s) * 0.02;
    addPt(Math.cos(ang) * r, y, Math.sin(ang) * r, t < 0.4 ? "#3a7d39" : "#67b854", 0.016);
  }}
}}

// 2) Full soft wrapping cone (front + back folds)
for (let i = 0; i < 3800; i++) {{
  const h = rng();
  const y = -2.15 + h * 2.85;
  const radius = 0.46 + Math.pow(h, 0.82) * 1.62;
  const angle = (rng() - 0.5) * Math.PI * 1.65;
  const fold = Math.sin(angle * 8 + h * 6) * 0.08;
  const x = Math.sin(angle) * (radius + fold);
  const z = Math.cos(angle) * radius * 0.62;
  const palette = ["#fbf7fd", "#efe5f5", "#ffffff", "#e5d7ec", "#f5eef8"];
  addPt(x, y, z, palette[Math.floor(rng() * palette.length)], 0.02);
}}

// 3) Ribbon band + bow
for (let i = 0; i < 1800; i++) {{
  const angle = rng() * Math.PI * 2;
  const y = -1.68 + (rng() - 0.5) * 0.46;
  const r = 0.88 + Math.sin(angle * 4) * 0.035;
  addPt(Math.cos(angle) * r, y, Math.sin(angle) * r * 0.76, RIBBON_COLOR, 0.018);
}}
for (const side of [-1, 1]) {{
  for (let i = 0; i < 340; i++) {{
    const t = rng() * Math.PI * 2;
    const x = side * (0.48 + Math.cos(t) * 0.44);
    const y = -1.8 + Math.sin(t) * 0.22;
    const z = 0.74 + (rng() - 0.5) * 0.18;
    addPt(x, y, z, RIBBON_COLOR, 0.02);
  }}
}}

// 4) Lush lilies
for (let l = 0; l < LILIES_COUNT; l++) {{
  const phi = l * 2.39996;
  const ring = Math.sqrt(l / LILIES_COUNT);
  const cx = Math.cos(phi) * (0.3 + ring * 1.68);
  const cy = 0.92 + (1 - ring) * 1.48 + (rng() - 0.5) * 0.36;
  const cz = Math.sin(phi) * (0.3 + ring * 1.22);

  for (let p = 0; p < 6; p++) {{
    const pAngle = phi + (p / 6) * Math.PI * 2;
    const tilt = 0.42 + rng() * 0.45;
    for (let k = 0; k < 155; k++) {{
      const u = rng();
      const v = (rng() - 0.5) * 2;
      const width = Math.sin(u * Math.PI) * 0.36;
      const len = u * 0.96;
      const curl = Math.pow(u, 2.15) * 0.34;

      const lx = Math.cos(pAngle) * len - Math.sin(pAngle) * (v * width);
      const lz = Math.sin(pAngle) * len + Math.cos(pAngle) * (v * width);
      const ly = Math.sin(u * Math.PI) * tilt * 0.46 - curl;

      let col = "#ffffff";
      if (u > 0.2 && u < 0.8 && Math.abs(v) < 0.45) {{
        col = rng() < 0.72 ? "#ff57ad" : "#d82b86";
      }} else if (u < 0.2) {{
        col = "#9ce36d";
      }}
      addPt(cx + lx, cy + ly, cz + lz, col, 0.015);
    }}
  }}

  for (let stIdx = 0; stIdx < 5; stIdx++) {{
    const a = (stIdx / 5) * Math.PI * 2;
    for (let k = 0; k < 22; k++) {{
      const t = k / 22;
      addPt(
        cx + Math.cos(a) * t * 0.28,
        cy + 0.05 + t * 0.48,
        cz + Math.sin(a) * t * 0.28,
        t > 0.8 ? "#ff9f1c" : "#f6e7ad",
        0.01
      );
    }}
  }}
}}

// 5) Accent leaves
for (let lf = 0; lf < 22; lf++) {{
  const a = (lf / 22) * Math.PI * 2 + 0.2;
  const baseR = 1.1 + rng() * 0.65;
  for (let k = 0; k < 90; k++) {{
    const u = rng();
    const v = (rng() - 0.5) * 2;
    const x = Math.cos(a) * (baseR + u * 0.65) - Math.sin(a) * v * 0.14 * Math.sin(u * Math.PI);
    const y = 0.25 + u * 1.35 + (rng() - 0.5) * 0.22;
    const z = Math.sin(a) * (baseR + u * 0.65) * 0.75;
    addPt(x, y, z, u > 0.58 ? "#4ec253" : "#2d833b", 0.018);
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
  ctx.fillStyle = "#060608";
  ctx.fillRect(0, 0, w, h);

  if (AUTO_ROTATE && !dragging) yaw += 0.008;
  const cosY = Math.cos(yaw);
  const sinY = Math.sin(yaw);

  const projected = [];
  const fov = 6.2;
  const scale = Math.min(w, h) * 0.195;

  for (let i = 0; i < pts.length; i++) {{
    const p = pts[i];
    const rx = p.x * cosY - p.z * sinY;
    const rz = p.x * sinY + p.z * cosY;
    const zCam = rz + 7.5;
    if (zCam <= 0.4) continue;
    const factor = fov / zCam;
    projected.push({{
      sx: w * 0.5 + rx * scale * factor,
      sy: h * 0.52 - (p.y - 0.32) * scale * factor,
      z: zCam,
      r: Math.max(0.9, POINT_SIZE * factor * 0.55),
      color: p.color
    }});
  }}

  projected.sort((a, b) => b.z - a.z);
  for (let i = 0; i < projected.length; i++) {{
    const q = projected[i];
    ctx.beginPath();
    ctx.arc(q.sx, q.sy, q.r, 0, Math.PI * 2);
    ctx.fillStyle = q.color;
    ctx.fill();
  }}

  requestAnimationFrame(render);
}}
render();
</script>
</body>
</html>
"""

components.html(html_code, height=660)
