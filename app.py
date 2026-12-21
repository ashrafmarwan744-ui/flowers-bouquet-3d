import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Lilies Bouquet 3D", layout="centered")
st.title("3D Lilies Bouquet")

with st.sidebar:
    st.header("Card Settings")
    note_text = st.text_input("Card text", "الف سلامه يا ليلو😍")
    card_bg = st.color_picker("Card color", "#f6efe2")
    card_ink = st.color_picker("Text color", "#c95b7a")

    st.divider()
    st.header("Bouquet Settings")
    point_size = st.slider("Point size", 1.2, 4.5, 2.3, 0.1)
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
  }}
  .note-card {{
    position: absolute;
    left: 50%;
    top: 63%;
    transform: translate(-50%, -50%) rotate(-3deg);
    background: {card_bg};
    color: {card_ink};
    padding: 14px 22px;
    border-radius: 6px;
    border: 2px solid #dfd2be;
    box-shadow: 0 12px 28px rgba(0,0,0,0.65);
    font-size: 22px;
    font-weight: 700;
    text-align: center;
    line-height: 1.35;
    direction: rtl;
    pointer-events: none;
    z-index: 10;
    max-width: 240px;
    white-space: pre-line;
  }}
  .note-card::before {{
    content: "";
    position: absolute;
    top: -28px;
    left: 50%;
    width: 2px;
    height: 28px;
    background: #d8c8b4;
    transform: translateX(-50%);
  }}
</style>
</head>
<body>
<div id="stage">
  <div class="note-card">{safe_note}</div>
</div>

<script type="module">
import * as THREE from "https://unpkg.com/three@0.160.0/build/three.module.js";
import {{ OrbitControls }} from "https://unpkg.com/three@0.160.0/examples/jsm/controls/OrbitControls.js";

const container = document.getElementById("stage");
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x050507);

const camera = new THREE.PerspectiveCamera(42, container.clientWidth / container.clientHeight, 0.1, 100);
camera.position.set(0, 0.5, 8.2);

const renderer = new THREE.WebGLRenderer({{ antialias: true }});
renderer.setSize(container.clientWidth, container.clientHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
container.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.autoRotate = {str(auto_rotate).lower()};
controls.autoRotateSpeed = 1.1;

function mulberry32(seed) {{
  return function() {{
    let t = seed += 0x6D2B79F5;
    t = Math.imul(t ^ t >>> 15, t | 1);
    t ^= t + Math.imul(t ^ t >>> 7, t | 61);
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  }};
}}
const rng = mulberry32(77);

const positions = [];
const colors = [];
const tmpColor = new THREE.Color();

function pushPoint(x, y, z, hex, jitter = 0.02) {{
  positions.push(
    x + (rng() - 0.5) * jitter,
    y + (rng() - 0.5) * jitter,
    z + (rng() - 0.5) * jitter
  );
  tmpColor.set(hex);
  colors.push(tmpColor.r, tmpColor.g, tmpColor.b);
}}

// 1) Stems (green point-cloud bundle)
const stemCount = 14;
for (let s = 0; s < stemCount; s++) {{
  const ang = (s / stemCount) * Math.PI * 2;
  const r0 = 0.14 + rng() * 0.16;
  for (let i = 0; i < 180; i++) {{
    const t = i / 180;
    const y = -3.4 + t * 4.5;
    const r = r0 * (1 - t * 0.25) + Math.sin(t * 6 + s) * 0.03;
    pushPoint(Math.cos(ang) * r, y, Math.sin(ang) * r, t < 0.35 ? "#3c7a38" : "#5ca84c", 0.03);
  }}
}}

// 2) Wrapping paper cone (soft white/lavender speckled mesh)
const wrapLayers = 2200;
for (let i = 0; i < wrapLayers; i++) {{
  const h = rng(); // 0 bottom -> 1 top
  const y = -2.25 + h * 3.1;
  const radius = 0.42 + Math.pow(h, 0.85) * 1.65;
  const angle = (rng() - 0.5) * Math.PI * 1.35;
  const fold = Math.sin(angle * 7 + h * 5) * 0.07;
  const x = Math.sin(angle) * (radius + fold);
  const z = Math.cos(angle) * radius * 0.65;
  const palette = ["#f7f2fa", "#ebe0f2", "#ffffff", "#e5d5ea"];
  pushPoint(x, y, z, palette[Math.floor(rng() * palette.length)], 0.03);
}}

// 3) Ribbon band (pink/magenta)
for (let i = 0; i < 1600; i++) {{
  const angle = rng() * Math.PI * 2;
  const y = -1.65 + (rng() - 0.5) * 0.46;
  const r = 0.86 + Math.sin(angle * 4) * 0.04;
  pushPoint(Math.cos(angle) * r, y, Math.sin(angle) * r * 0.78, "{ribbon_color}", 0.025);
}}
// Ribbon bow loops
for (let side of [-1, 1]) {{
  for (let i = 0; i < 360; i++) {{
    const t = rng() * Math.PI * 2;
    const x = side * (0.45 + Math.cos(t) * 0.45);
    const y = -1.78 + Math.sin(t) * 0.24;
    const z = 0.72 + (rng() - 0.5) * 0.22;
    pushPoint(x, y, z, "{ribbon_color}", 0.03);
  }}
}}

// 4) Stargazer-style Lilies (white petals with pink/magenta streaks & green/yellow centers)
const lilies = {lily_count};
for (let l = 0; l < lilies; l++) {{
  const phi = l * 2.39996;
  const ring = Math.sqrt(l / lilies);
  const cx = Math.cos(phi) * (0.35 + ring * 1.65);
  const cy = 0.95 + (1 - ring) * 1.45 + (rng() - 0.5) * 0.45;
  const cz = Math.sin(phi) * (0.35 + ring * 1.25);

  const petals = 6;
  for (let p = 0; p < petals; p++) {{
    const pAngle = phi + (p / petals) * Math.PI * 2;
    const tilt = 0.45 + rng() * 0.45;
    for (let k = 0; k < 170; k++) {{
      const u = rng(); // along petal
      const v = (rng() - 0.5) * 2; // across petal
      const width = Math.sin(u * Math.PI) * 0.34;
      const len = u * 0.95;
      const curl = Math.pow(u, 2.2) * 0.35;

      const lx = Math.cos(pAngle) * len - Math.sin(pAngle) * (v * width);
      const lz = Math.sin(pAngle) * len + Math.cos(pAngle) * (v * width);
      const ly = Math.sin(u * Math.PI) * tilt * 0.45 - curl;

      let col = "#ffffff";
      if (u > 0.22 && u < 0.78 && Math.abs(v) < 0.42) {{
        col = rng() < 0.75 ? "#ff4da6" : "#d92682";
      }} else if (u < 0.2) {{
        col = "#9be36b";
      }}
      pushPoint(cx + lx, cy + ly, cz + lz, col, 0.02);
    }}
  }}

  // Stamens (yellow/orange tips)
  for (let stIdx = 0; stIdx < 5; stIdx++) {{
    const a = (stIdx / 5) * Math.PI * 2;
    for (let k = 0; k < 24; k++) {{
      const t = k / 24;
      pushPoint(
        cx + Math.cos(a) * t * 0.28,
        cy + 0.05 + t * 0.48,
        cz + Math.sin(a) * t * 0.28,
        t > 0.82 ? "#ff9900" : "#f3e5ab",
        0.015
      );
    }}
  }}
}}

// 5) Accent green leaves around bouquet
for (let lf = 0; lf < 18; lf++) {{
  const a = (lf / 18) * Math.PI * 2 + 0.2;
  const baseR = 1.15 + rng() * 0.65;
  for (let k = 0; k < 90; k++) {{
    const u = rng();
    const v = (rng() - 0.5) * 2;
    const x = Math.cos(a) * (baseR + u * 0.65) - Math.sin(a) * v * 0.14 * Math.sin(u * Math.PI);
    const y = 0.25 + u * 1.35 + (rng() - 0.5) * 0.25;
    const z = Math.sin(a) * (baseR + u * 0.65) * 0.75;
    pushPoint(x, y, z, u > 0.6 ? "#47b347" : "#2b7a38", 0.025);
  }}
}}

const geometry = new THREE.BufferGeometry();
geometry.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
geometry.setAttribute("color", new THREE.Float32BufferAttribute(colors, 3));

const material = new THREE.PointsMaterial({{
  size: {point_size},
  vertexColors: true,
  transparent: true,
  opacity: 0.95,
}});

const points = new THREE.Points(geometry, material);
scene.add(points);

window.addEventListener("resize", () => {{
  camera.aspect = container.clientWidth / container.clientHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(container.clientWidth, container.clientHeight);
}});

function animate() {{
  requestAnimationFrame(animate);
  controls.update();
  renderer.render(scene, camera);
}}
animate();
</script>
</body>
</html>
"""

components.html(html_code, height=660)
