import os
import tempfile
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from PIL import Image, ImageDraw, ImageFont
import streamlit as st

st.set_page_config(page_title="باقة ورد بلدي 3D", layout="centered")
st.title("باقة ورد بلدي (أحمر وأبيض)")

with st.sidebar:
    st.header("إعدادات الكارت")
    note_text = st.text_input("الجملة اللي على الكارت", "الف سلامه يا ليلو😍")
    note_bg = st.color_picker("لون الكارت", "#fff8ee")
    note_text_color = st.color_picker("لون خط الكارت", "#4a101d")

    st.divider()
    st.header("إعدادات الباقة")
    red_ratio = st.slider("نسبة الورد الأحمر", 0.0, 1.0, 0.55, 0.05)
    num_roses = st.slider("عدد الوردات", 9, 25, 17, 2)
    elev = st.slider("زاوية الارتفاع", 5, 45, 22, 1)
    fps = st.select_slider("سلاسة الحركة (FPS)", options=[12, 18, 24], value=18)
    frames = st.select_slider("عدد الفريمات", options=[36, 48, 60], value=48)
    bg_color = st.color_picker("لون الخلفية", "#141114")


def _load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
        "/Library/Fonts/Arial Unicode.ttf",
        "C:\\Windows\\Fonts\\arial.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size=size)
            except OSError:
                continue
    return ImageFont.load_default()


def _render_card_texture(text: str, card_color: str, text_color: str) -> np.ndarray:
    w, h = 512, 320
    img = Image.new("RGB", (w, h), card_color)
    draw = ImageDraw.Draw(img)

    # إطار أنيق للكارت
    draw.rectangle([10, 10, w - 10, h - 10], outline="#d4b996", width=6)
    draw.rectangle([22, 22, w - 22, h - 22], outline="#e8d8c3", width=2)

    # ثقب صغير أعلى الكارت للخيط
    draw.ellipse([w // 2 - 10, 26, w // 2 + 10, 46], fill="#5a4636")

    clean_text = (text or "").strip()
    if clean_text:
        font = _load_font(44)
        display_text = clean_text
        try:
            import arabic_reshaper  # type: ignore
            from bidi.algorithm import get_display  # type: ignore

            display_text = get_display(arabic_reshaper.reshape(clean_text))
        except Exception:
            pass

        bbox = draw.textbbox((0, 0), display_text, font=font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        tx = (w - tw) / 2
        ty = (h - th) / 2 + 8

        draw.text((tx + 2, ty + 2), display_text, fill="#00000022", font=font)
        draw.text((tx, ty), display_text, fill=text_color, font=font)

    return np.asarray(img) / 255.0


def _draw_note_card(ax, text: str, card_color: str, text_color: str):
    # خيط يربط الكارت بالباقة
    ax.plot([0.0, 0.0], [0.42, 0.74], [-0.08, -0.14], color="#d8c3a5", lw=2.2)

    # إحداثيات الكارت الأمامي
    xs = np.linspace(-0.42, 0.42, 2)
    zs = np.linspace(-0.68, -0.14, 2)
    X, Z = np.meshgrid(xs, zs)
    Y = np.full_like(X, 0.74)

    # ظل خفيف خلف الكارت
    ax.plot_surface(
        X + 0.02,
        Y - 0.03,
        Z - 0.02,
        color="#000000",
        alpha=0.28,
        linewidth=0,
        shade=False,
    )

    # وجه الكارت مع النص
    tex = _render_card_texture(text, card_color, text_color)
    ax.plot_surface(
        X,
        Y,
        Z,
        rstride=1,
        cstride=1,
        facecolors=tex,
        shade=False,
        antialiased=True,
    )


@st.cache_data(show_spinner="جاري تجهيز الباقة والكارت...")
def build_bouquet_gif(
    red_ratio: float,
    num_roses: int,
    elev: int,
    fps: int,
    frames: int,
    bg_color: str,
    note_text: str,
    note_bg: str,
    note_text_color: str,
) -> bytes:
    fig = plt.figure(figsize=(6.5, 7.5), facecolor=bg_color)
    ax = fig.add_subplot(111, projection="3d")
    ax.set_facecolor(bg_color)

    rng = np.random.default_rng(101)

    # 1) سيقان خضراء
    stem_angles = np.linspace(0, 2 * np.pi, max(8, num_roses // 2), endpoint=False)
    for ang in stem_angles:
        t = np.linspace(-1.45, 0.35, 20)
        sx = 0.18 * np.cos(ang) + 0.22 * np.cos(ang) * (t + 1.45) / 1.8
        sy = 0.18 * np.sin(ang) + 0.22 * np.sin(ang) * (t + 1.45) / 1.8
        ax.plot(sx, sy, t, color="#2f6b3a", lw=3.2, alpha=0.9)

    # 2) ورق تغليف ناعم
    h = np.linspace(-1.25, 0.15, 24)
    theta = np.linspace(0, 2 * np.pi, 40)
    H, T = np.meshgrid(h, theta)
    R = 0.22 + 0.62 * (H + 1.25) / 1.4
    ax.plot_surface(
        R * np.cos(T),
        R * np.sin(T),
        H,
        color="#efe7dc",
        alpha=0.22,
        linewidth=0,
        shade=True,
    )

    # 3) أوراق شجر بلدي خضراء
    u_leaf = np.linspace(0, 1, 12)
    v_leaf = np.linspace(-1, 1, 12)
    UL, VL = np.meshgrid(u_leaf, v_leaf)
    for _ in range(12):
        yaw = rng.uniform(0, 2 * np.pi)
        tilt = rng.uniform(0.3, 1.0)
        base_r = rng.uniform(0.35, 0.75)
        bx, by, bz = base_r * np.cos(yaw), base_r * np.sin(yaw), rng.uniform(-0.35, 0.45)

        lw = 0.26 * np.sin(np.pi * UL) * (1 - VL**2)
        lx = lw * np.cos(yaw) - (VL * 0.08) * np.sin(yaw) + bx
        ly = lw * np.sin(yaw) + (VL * 0.08) * np.cos(yaw) + by
        lz = (UL * 0.45) * np.cos(tilt) + bz
        ax.plot_surface(lx, ly, lz, color="#3b7a44", alpha=0.85, linewidth=0, shade=True)

    # 4) ورد بلدي أحمر وأبيض
    red_palette = ["#9e1126", "#c4162f", "#d92638", "#7d0c1d"]
    white_palette = ["#fffaf5", "#f7efe6", "#efe3d5", "#ffffff"]

    u = np.linspace(0, 1, 14)
    v = np.linspace(-1, 1, 14)
    U, V = np.meshgrid(u, v)

    for i in range(num_roses):
        is_red = rng.random() < red_ratio
        palette = red_palette if is_red else white_palette

        layer = i / max(1, num_roses - 1)
        az = i * 2.39996 + rng.uniform(-0.2, 0.2)
        rad = 0.12 + 0.55 * np.sin(layer * np.pi * 0.85)
        cx = rad * np.cos(az)
        cy = rad * np.sin(az)
        cz = 0.35 + 0.75 * np.cos(layer * 1.1) + rng.uniform(-0.08, 0.12)

        for layer_idx, (scale, alpha_val) in enumerate([(0.14, 0.98), (0.21, 0.94), (0.27, 0.90)]):
            n_petals = 5 + layer_idx
            for p in range(n_petals):
                p_yaw = az + (2 * np.pi * p / n_petals) + layer_idx * 0.4
                cup = scale * np.sin(np.pi * U) * (1 - 0.35 * V**2)
                px = cup * np.cos(p_yaw) - (V * scale * 0.55) * np.sin(p_yaw) + cx
                py = cup * np.sin(p_yaw) + (V * scale * 0.55) * np.cos(p_yaw) + cy
                pz = (U * scale * 0.95) + cz + (layer_idx * 0.02)
                col = palette[(p + layer_idx + i) % len(palette)]
                ax.plot_surface(px, py, pz, color=col, alpha=alpha_val, linewidth=0, shade=True)

    # 5) شريط ربط أحمر بلدي
    t_rib = np.linspace(0, 2 * np.pi, 80)
    ax.plot(0.46 * np.cos(t_rib), 0.46 * np.sin(t_rib), -0.45, color="#b3132b", lw=8)

    # 6) كارت الرسالة
    _draw_note_card(ax, note_text, note_bg, note_text_color)

    ax.set_xlim(-1.15, 1.15)
    ax.set_ylim(-1.15, 1.15)
    ax.set_zlim(-1.4, 1.55)
    ax.axis("off")
    plt.subplots_adjust(left=0, right=1, top=1, bottom=0)

    def update(frame):
        ax.view_init(elev=elev, azim=frame * (360.0 / frames))
        return []

    ani = FuncAnimation(fig, update, frames=frames, interval=1000 / fps)

    with tempfile.NamedTemporaryFile(suffix=".gif", delete=False) as tmp:
        tmp_path = tmp.name

    try:
        writer = PillowWriter(fps=fps)
        ani.save(tmp_path, writer=writer)
        plt.close(fig)
        with open(tmp_path, "rb") as f:
            return f.read()
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


gif_bytes = build_bouquet_gif(
    red_ratio,
    num_roses,
    elev,
    fps,
    frames,
    bg_color,
    note_text,
    note_bg,
    note_text_color,
)
st.image(gif_bytes, use_container_width=True)
st.download_button(
    label="تحميل الباقة (GIF)",
    data=gif_bytes,
    file_name="baladi_bouquet_lelo.gif",
    mime="image/gif",
)
