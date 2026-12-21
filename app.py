import io
import math
import random
import streamlit as st
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import streamlit.components.v1 as components

st.set_page_config(page_title="باقة ورد بلدي", layout="centered")
st.title("باقة ورد بلدي (أحمر وأبيض)")

with st.sidebar:
    st.header("الكارت")
    note_text = st.text_input("الجملة", "الف سلامه يا ليلو😍")
    card_bg = st.color_picker("لون الكارت", "#fff8ee")
    ink_color = st.color_picker("لون الخط", "#5c1122")

    st.divider()
    st.header("الباقة")
    red_pct = st.slider("نسبة الورد الأحمر", 0.0, 1.0, 0.55, 0.05)
    rose_count = st.slider("عدد الوردات", 9, 23, 15, 2)
    wrap_color = st.color_picker("لون ورق التغليف", "#efe4d6")
    ribbon_color = st.color_picker("لون الشريط", "#b8142d")
    bg_color = st.color_picker("لون الخلفية", "#120f12")
    sway_speed = st.slider("سرعة التمايل", 0.4, 2.5, 1.1, 0.1)

# 1) عرض تفاعلي ناعم في المتصفح (أجمل شكل وأسرع معاينة)
safe_note = (note_text or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
html_scene = f"""
<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8" />
<style>
  html, body {{
    margin: 0; padding: 0; background: {bg_color};
    display: flex; justify-content: center; align-items: center;
    height: 100%; overflow: hidden; font-family: "Segoe UI", Tahoma, Arial, sans-serif;
  }}
  canvas {{ width: 100%; max-width: 520px; height: auto; border-radius: 18px; }}
</style>
</head>
<body>
<canvas id="c" width="760" height="880"></canvas>
<script>
const canvas = document.getElementById("c");
const ctx = canvas.getContext("2d");

const NOTE = {safe_note!r};
const CARD_BG = {card_bg!r};
const INK = {ink_color!r};
const WRAP = {wrap_color!r};
const RIBBON = {ribbon_color!r};
const BG = {bg_color!r};
const RED_PCT = {red_pct};
const COUNT = {rose_count};
const SPEED = {sway_speed};

function mulberry32(seed) {{
  return function() {{
    let t = seed += 0x6D2B79F5;
    t = Math.imul(t ^ t >>> 15, t | 1);
    t ^= t + Math.imul(t ^ t >>> 7, t | 61);
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  }}
}}
const rng = mulberry32(2026);

const roses = [];
for (let i = 0; i < COUNT; i++) {{
  const t = i / Math.max(1, COUNT - 1);
  const angle = i * 2.39996 + (rng() - 0.5) * 0.25;
  const spread = 18 + 135 * Math.sqrt(t);
  const x = Math.cos(angle) * spread;
  const y = -235 + t * 145 + (rng() - 0.5) * 24;
  const isRed = rng() < RED_PCT;
  const r = 34 + rng() * 14;
  const rot = rng() * Math.PI * 2;
  roses.push({{ x, y, r, isRed, rot, z: spread }});
}}
roses.sort((a, b) => a.z - b.z);

function drawRose(x, y, r, isRed, rot) {{
  ctx.save();
  ctx.translate(x, y);
  ctx.rotate(rot);

  const grad = ctx.createRadialGradient(-r*0.2, -r*0.2, r*0.1, 0, 0, r*1.15);
  if (isRed) {{
    grad.addColorStop(0, "#ff5c72");
    grad.addColorStop(0.45, "#c9142c");
    grad.addColorStop(1, "#5c0714");
  }} else {{
    grad.addColorStop(0, "#ffffff");
    grad.addColorStop(0.55, "#f7ece1");
    grad.addColorStop(1, "#d5c2b0");
  }}

  for (let layer = 2; layer >= 0; layer--) {{
    const petals = 5 + layer * 2;
    const rad = r * (0.42 + layer * 0.31);
    for (let p = 0; p < petals; p++) {{
      const a = (p / petals) * Math.PI * 2 + layer * 0.5;
      const px = Math.cos(a) * rad * 0.45;
      const py = Math.sin(a) * rad * 0.45;
      ctx.beginPath();
      ctx.ellipse(px, py, rad * 0.58, rad * 0.42, a, 0, Math.PI * 2);
      ctx.fillStyle = grad;
      ctx.fill();
      ctx.lineWidth = 1.4;
      ctx.strokeStyle = isRed ? "rgba(55,4,12,0.35)" : "rgba(155,125,105,0.35)";
      ctx.stroke();
    }}
  }}
  ctx.restore();
}}

function draw(t) {{
  ctx.fillStyle = BG;
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  // توهج خفيف خلف الباقة
  const glow = ctx.createRadialGradient(380, 340, 40, 380, 380, 340);
  glow.addColorStop(0, "rgba(210, 45, 70, 0.20)");
  glow.addColorStop(1, "rgba(0, 0, 0, 0)");
  ctx.fillStyle = glow;
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  const sway = Math.sin(t * 0.0016 * SPEED) * 0.055;
  ctx.save();
  ctx.translate(380, 450);
  ctx.rotate(sway);

  // سيقان خضراء
  ctx.strokeStyle = "#2f6d3a";
  ctx.lineWidth = 10;
  ctx.lineCap = "round";
  for (let i = -3; i <= 3; i++) {{
    ctx.beginPath();
    ctx.moveTo(i * 18, -160);
    ctx.quadraticCurveTo(i * 26, 60, i * 6, 290);
    ctx.stroke();
  }}

  // ورق التغليف الخلفي
  ctx.beginPath();
  ctx.moveTo(-210, -140);
  ctx.lineTo(210, -140);
  ctx.lineTo(36, 315);
  ctx.lineTo(-36, 315);
  ctx.closePath();
  ctx.fillStyle = "#cbb9a6";
  ctx.fill();

  // الورد
  for (const rs of roses) {{
    drawRose(rs.x, rs.y, rs.r, rs.isRed, rs.rot);
  }}

  // ورق التغليف الأمامي
  const wrapGrad = ctx.createLinearGradient(-220, -90, 220, 310);
  wrapGrad.addColorStop(0, WRAP);
  wrapGrad.addColorStop(1, "#d9c8b4");
  ctx.beginPath();
  ctx.moveTo(-225, -75);
  ctx.quadraticCurveTo(0, 15, 225, -75);
  ctx.lineTo(42, 325);
  ctx.lineTo(-42, 325);
  ctx.closePath();
  ctx.fillStyle = wrapGrad;
  ctx.fill();

  // شريط الستان الأحمر + فيونكة
  ctx.strokeStyle = RIBBON;
  ctx.lineWidth = 22;
  ctx.beginPath();
  ctx.moveTo(-115, 115);
  ctx.quadraticCurveTo(0, 148, 115, 115);
  ctx.stroke();

  ctx.fillStyle = RIBBON;
  ctx.beginPath();
  ctx.ellipse(-28, 134, 34, 16, -0.35, 0, Math.PI * 2);
  ctx.ellipse(28, 134, 34, 16, 0.35, 0, Math.PI * 2);
  ctx.fill();

  // كارت الرسالة المتدلي
  const cardSway = Math.sin(t * 0.0028 * SPEED + 0.8) * 0.11;
  ctx.save();
  ctx.translate(0, 138);
  ctx.rotate(cardSway);

  ctx.strokeStyle = "#e6d5be";
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.moveTo(0, 0);
  ctx.lineTo(0, 62);
  ctx.stroke();

  ctx.translate(0, 62);
  ctx.shadowColor = "rgba(0,0,0,0.35)";
  ctx.shadowBlur = 18;
  ctx.shadowOffsetY = 10;

  const cw = 290, ch = 126;
  ctx.fillStyle = CARD_BG;
  ctx.beginPath();
  ctx.roundRect(-cw/2, 0, cw, ch, 16);
  ctx.fill();

  ctx.shadowColor = "transparent";
  ctx.strokeStyle = "#d9be9c";
  ctx.lineWidth = 3;
  ctx.stroke();

  ctx.fillStyle = INK;
  ctx.font = "700 32px 'Segoe UI', Tahoma, Arial, sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(NOTE, 0, ch / 2 + 2);
  ctx.restore();

  ctx.restore();
  requestAnimationFrame(draw);
}}
requestAnimationFrame(draw);
</script>
</body>
</html>
"""

components.html(html_scene, height=620)

# 2) صورة ثابتة عالية الجودة للتحميل السريع
@st.cache_data
def make_card_preview(text: str, bg: str, ink: str) -> bytes:
    img = Image.new("RGB", (900, 500), bg)
    draw = ImageDraw.Draw(img)
    draw.rectangle([24, 24, 876, 476], outline="#d4b996", width=8)
    font = ImageFont.load_default()
    draw.text((450, 250), text, fill=ink, anchor="mm", font=font)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()

st.download_button(
    "تحميل صورة الكارت (PNG)",
    data=make_card_preview(note_text, card_bg, ink_color),
    file_name="card_lelo.png",
    mime="image/png",
)
