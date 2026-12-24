import base64
import os
from io import BytesIO

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components
from PIL import Image, ImageDraw
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Image as PdfImage, Paragraph, SimpleDocTemplate, Spacer, Table

st.set_page_config(
    page_title="LINALAB Studio | Linear Algebra Playground",
    page_icon="L",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Harmonious Earth-Tone Palette
GREEN = "#4F6F52"      # Sage Forest Green (Vector A / Original)
ORANGE = "#C07F4C"     # Warm Terracotta Amber (Vector B / Transformed)
ESPRESSO = "#2C1E16"   # Deep Espresso (Result / Headings)
GRID_COLOR = "#D5CBC0" # Soft Readable Grid
AXIS_COLOR = "#6E5D4F" # Clear Axis Line
BG = "#FAF6F0"         # Clean Warm Cream

# ---------------------------------------------------------------- STYLE
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Poppins:wght@500;600;700&display=swap');

html { scroll-behavior: smooth; }
.stApp, [data-testid="stHeader"] {
    background-color: #FAF6F0;
    color: #2C1E16;
    font-family: 'Plus Jakarta Sans', sans-serif;
}
#MainMenu, footer, header { visibility: hidden; }
.block-container { max-width: 1280px; padding-top: 1.5rem; padding-bottom: 4rem; }
p, label, li { color: #2C1E16; font-family: 'Plus Jakarta Sans', sans-serif; }
h1, h2, h3, h4 {
    font-family: 'Poppins', sans-serif !important;
    color: #2C1E16 !important;
    letter-spacing: -0.02em;
}

/* Hero Banner ONLY has the subtle Mathematics Grid Background */
.hero {
    background-color: #F2EBE1;
    background-image:
        linear-gradient(to right, rgba(79, 111, 82, 0.09) 1px, transparent 1px),
        linear-gradient(to bottom, rgba(79, 111, 82, 0.09) 1px, transparent 1px);
    background-size: 24px 24px;
    border: 1.5px solid #D8CBB8;
    border-radius: 22px;
    text-align: center;
    padding: 2.1rem 2rem;
    margin-bottom: 1.5rem;
}
.hero img { width: 74px; height: 74px; object-fit: contain; border-radius: 16px; margin-bottom: .5rem; }
.hero h1 {
    font-family: 'Poppins', sans-serif !important;
    font-size: 2.55rem !important;
    font-weight: 700 !important;
    line-height: 1.15 !important;
    margin: 0.25rem 0 0.35rem !important;
}
.hero .eyebrow {
    font-family: 'Poppins', sans-serif;
    text-transform: uppercase;
    letter-spacing: 0.14em;
    font-size: 0.76rem;
    color: #4F6F52;
    font-weight: 600;
    margin: 0;
}

/* Result Box */
.result {
    background: #F2EBE1;
    border: 1.5px solid #D8CBB8;
    border-left: 5px solid #4F6F52;
    border-radius: 14px;
    padding: 0.9rem 1.2rem;
    margin: 0.45rem 0 1rem 0;
    font-family: 'Poppins', sans-serif;
    font-size: 1.1rem;
    font-weight: 600;
    color: #2C1E16;
}

/* Section Step Label */
.step-label {
    font-family: 'Poppins', sans-serif;
    font-size: 0.78rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #4F6F52;
    margin: 0.95rem 0 0.25rem 0;
}

/* Clean Step Explanation Note Box */
.step-note {
    background: #FFFFFF;
    border-left: 3.5px solid #C07F4C;
    border-top: 1px solid #E5DACB;
    border-right: 1px solid #E5DACB;
    border-bottom: 1px solid #E5DACB;
    border-radius: 0 10px 10px 0;
    padding: 0.55rem 0.9rem;
    margin: -0.35rem 0 0.85rem 0;
    font-size: 0.86rem;
    color: #4A392E;
    line-height: 1.5;
}
.step-note strong { color: #2C1E16; }

/* Minimal Vector Color Dot Badge */
.vec-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    font-family: 'Poppins', sans-serif;
    font-size: 0.9rem;
    font-weight: 600;
    color: #2C1E16;
    margin: 0.4rem 0 0.2rem 0;
}
.vec-dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    display: inline-block;
}

/* Graph Guide Box */
.graph-guide {
    background: #FFFFFF;
    border: 1px solid #DFD3C3;
    border-radius: 12px;
    padding: 0.85rem 1rem;
    margin-top: 0.65rem;
    font-size: 0.82rem;
    color: #4A392E;
    line-height: 1.6;
}
.graph-guide strong { color: #2C1E16; }

/* Clickable Overview Boxes */
[data-testid="stExpander"] {
    background: #FFFFFF !important;
    border: 1.5px solid #2C1E16 !important;
    border-radius: 14px !important;
    box-shadow: 3px 3px 0px #2C1E16 !important;
    margin-bottom: 0.9rem !important;
    transition: transform 0.15s ease, box-shadow 0.15s ease, border-color 0.15s ease !important;
    overflow: hidden;
}
[data-testid="stExpander"]:hover {
    transform: translate(-2px, -2px);
    box-shadow: 5px 5px 0px #4F6F52 !important;
    border-color: #4F6F52 !important;
}
[data-testid="stExpander"] summary {
    font-family: 'Poppins', sans-serif !important;
    font-weight: 600 !important;
    font-size: 0.98rem !important;
    color: #2C1E16 !important;
    padding: 0.8rem 1.2rem !important;
}

/* Spotlight + Tilt Card */
.card {
    position: relative;
    overflow: hidden;
    background: #FFFFFF;
    border: 1.5px solid #D8CBB8;
    border-radius: 20px;
    padding: 1.6rem 1.3rem;
    text-align: center;
    transform-style: preserve-3d;
    transition: transform 0.18s ease-out, border-color 0.25s ease, box-shadow 0.25s ease;
    will-change: transform;
}
.card::before {
    content: "";
    position: absolute;
    inset: 0;
    background: radial-gradient(260px circle at var(--mx, 50%) var(--my, 50%), rgba(79, 111, 82, 0.11), transparent 65%);
    opacity: 0;
    transition: opacity 0.25s ease;
    pointer-events: none;
}
.card:hover::before { opacity: 1; }
.card:hover { border-color: #4F6F52; box-shadow: 0 18px 40px rgba(44, 30, 22, 0.08); }
.team-name {
    font-family: 'Poppins', sans-serif !important;
    font-weight: 600 !important;
    font-size: 1.08rem !important;
    line-height: 1.25 !important;
    margin: 0.1rem 0 0.7rem !important;
    color: #2C1E16 !important;
}
.team-meta {
    background: #FAF6F0;
    border: 1px solid #E2D6C5;
    border-radius: 12px;
    padding: 0.65rem 0.85rem;
    text-align: left;
    font-size: 0.85rem;
    line-height: 1.55;
}
.team-meta div { display: flex; justify-content: space-between; gap: 0.5rem; }
.team-meta span { color: #4F6F52; font-weight: 600; }
.team-meta strong { color: #2C1E16; font-weight: 600; }

/* Scroll reveal */
.reveal { opacity: 0; transform: translateY(18px); transition: opacity 0.55s ease, transform 0.55s ease; }
.reveal.visible { opacity: 1; transform: translateY(0); }

/* Sidebar Navigation Buttons (Active button slightly scales up) */
.stButton button, .stDownloadButton button {
    font-family: 'Poppins', sans-serif !important;
    border-radius: 12px !important;
    padding: 0.65rem 1.05rem !important;
    font-weight: 600 !important;
    font-size: 0.88rem !important;
    transition: transform 0.2s cubic-bezier(0.22, 1, 0.36, 1), background 0.2s ease, box-shadow 0.2s ease !important;
}
.stButton button[kind="secondary"] {
    background: #FFFFFF !important;
    border: 1.5px solid #D8CBB8 !important;
    color: #2C1E16 !important;
}
.stButton button[kind="secondary"] p { color: #2C1E16 !important; }
.stButton button[kind="secondary"]:hover {
    border-color: #4F6F52 !important;
    transform: scale(1.02) translateX(3px) !important;
}
.stButton button[kind="primary"] {
    background: #2C1E16 !important;
    border: 1.5px solid #2C1E16 !important;
    box-shadow: 4px 4px 0px #4F6F52 !important;
    transform: scale(1.05) !important;
}
.stDownloadButton button {
    background: #2C1E16 !important;
    border: 1.5px solid #2C1E16 !important;
    box-shadow: 3px 3px 0px #4F6F52 !important;
}
.stButton button[kind="primary"] p, .stDownloadButton button p { color: #FAF6F0 !important; }
.stButton button[kind="primary"]:hover, .stDownloadButton button:hover {
    background: #4F6F52 !important;
    border-color: #4F6F52 !important;
    transform: scale(1.05) !important;
}

/* Dropdown */
div[data-baseweb="select"] > div {
    border-radius: 12px !important;
    border-color: #D8CBB8 !important;
    background: #FFFFFF !important;
}
div[data-baseweb="select"] > div:hover { border-color: #4F6F52 !important; }

/* Custom Cursor & Back to Top */
#linalab-cursor-dot, #linalab-cursor-ring {
    position: fixed; top: 0; left: 0; pointer-events: none; z-index: 99999;
    transform: translate(-50%, -50%); border-radius: 50%;
}
#linalab-cursor-dot { width: 8px; height: 8px; background: #4F6F52; }
#linalab-cursor-ring {
    width: 34px; height: 34px; border: 1.5px solid rgba(192, 127, 76, 0.7);
    transition: width 0.2s ease, height 0.2s ease, border-color 0.2s ease;
}
#linalab-back-top {
    position: fixed; right: 24px; bottom: 24px; z-index: 9999;
    width: 44px; height: 44px; border-radius: 50%;
    border: 1px solid #D8CBB8; background: #2C1E16; color: #FAF6F0;
    font-size: 16px; cursor: pointer; opacity: 0; pointer-events: none;
    transition: opacity 0.25s ease, transform 0.2s ease, background 0.2s ease;
    box-shadow: 0 10px 25px rgba(44, 30, 22, 0.2);
}
#linalab-back-top.show { opacity: 1; pointer-events: auto; }
#linalab-back-top:hover { background: #C07F4C; transform: translateY(-3px); }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------- INTERACTIVE FX + SOFT SOUNDS
components.html("""
<script>
(function() {
  const doc = window.parent.document;
  const win = window.parent;

  if (win.__linalabFXLoaded) return;
  win.__linalabFXLoaded = true;

  let audioCtx = null;
  function getCtx() {
    if (!audioCtx) audioCtx = new (win.AudioContext || win.webkitAudioContext)();
    if (audioCtx.state === 'suspended') audioCtx.resume();
    return audioCtx;
  }

  function playDug() {
    try {
      const ctx = getCtx();
      const now = ctx.currentTime;
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(145, now);
      osc.frequency.exponentialRampToValueAtTime(48, now + 0.11);
      gain.gain.setValueAtTime(0.28, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.13);
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start(now);
      osc.stop(now + 0.14);
    } catch (e) {}
  }

  function playPop() {
    try {
      const ctx = getCtx();
      const now = ctx.currentTime;
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(360, now);
      osc.frequency.exponentialRampToValueAtTime(190, now + 0.07);
      gain.gain.setValueAtTime(0.2, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.08);
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start(now);
      osc.stop(now + 0.09);
    } catch (e) {}
  }

  function playWhoosh() {
    try {
      const ctx = getCtx();
      const now = ctx.currentTime;
      const dur = 0.22;
      const bufferSize = Math.floor(ctx.sampleRate * dur);
      const buffer = ctx.createBuffer(1, bufferSize, ctx.sampleRate);
      const data = buffer.getChannelData(0);
      for (let i = 0; i < bufferSize; i++) data[i] = Math.random() * 2 - 1;

      const noise = ctx.createBufferSource();
      noise.buffer = buffer;

      const filter = ctx.createBiquadFilter();
      filter.type = 'lowpass';
      filter.frequency.setValueAtTime(220, now);
      filter.frequency.exponentialRampToValueAtTime(750, now + 0.11);
      filter.frequency.exponentialRampToValueAtTime(180, now + dur);

      const gain = ctx.createGain();
      gain.gain.setValueAtTime(0.001, now);
      gain.gain.linearRampToValueAtTime(0.1, now + 0.09);
      gain.gain.exponentialRampToValueAtTime(0.001, now + dur);

      noise.connect(filter);
      filter.connect(gain);
      gain.connect(ctx.destination);
      noise.start(now);
      noise.stop(now + dur + 0.02);
    } catch (e) {}
  }

  doc.addEventListener('pointerdown', (e) => {
    const t = e.target;
    if (t.closest('button[kind="primary"], button[kind="secondary"]')) {
      playWhoosh();
      playDug();
    } else if (t.closest('[data-testid="stExpander"] summary, [data-baseweb="select"], input, label')) {
      playPop();
    } else {
      playDug();
    }
  }, { passive: true });

  const dot = doc.createElement('div'); dot.id = 'linalab-cursor-dot';
  const ring = doc.createElement('div'); ring.id = 'linalab-cursor-ring';
  doc.body.appendChild(dot); doc.body.appendChild(ring);
  let rx = 0, ry = 0, mx = 0, my = 0;
  doc.addEventListener('mousemove', (e) => {
    mx = e.clientX; my = e.clientY;
    dot.style.left = mx + 'px'; dot.style.top = my + 'px';
  });
  function animateRing() {
    rx += (mx - rx) * 0.18;
    ry += (my - ry) * 0.18;
    ring.style.left = rx + 'px'; ring.style.top = ry + 'px';
    win.requestAnimationFrame(animateRing);
  }
  animateRing();

  const topBtn = doc.createElement('button');
  topBtn.id = 'linalab-back-top';
  topBtn.innerHTML = '↑';
  topBtn.title = 'Back to top';
  topBtn.onclick = () => {
    playWhoosh();
    const scroller = doc.querySelector('[data-testid="stAppViewContainer"]') || win;
    scroller.scrollTo({ top: 0, behavior: 'smooth' });
  };
  doc.body.appendChild(topBtn);

  function bindScroll() {
    const scroller = doc.querySelector('[data-testid="stAppViewContainer"]');
    if (!scroller) return;
    scroller.addEventListener('scroll', () => {
      if (scroller.scrollTop > 200) topBtn.classList.add('show');
      else topBtn.classList.remove('show');
    }, { passive: true });
  }
  bindScroll();

  const observer = new win.IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) entry.target.classList.add('visible');
    });
  }, { threshold: 0.1 });

  function enhanceElements() {
    doc.querySelectorAll('.card').forEach(card => {
      if (card.dataset.fx) return;
      card.dataset.fx = '1';
      card.classList.add('reveal');
      observer.observe(card);
      card.addEventListener('mousemove', (e) => {
        const rect = card.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const y = e.clientY - rect.top;
        card.style.setProperty('--mx', x + 'px');
        card.style.setProperty('--my', y + 'px');
        const rotY = ((x / rect.width) - 0.5) * 10;
        const rotX = ((y / rect.height) - 0.5) * -10;
        card.style.transform = `perspective(700px) rotateX(${rotX}deg) rotateY(${rotY}deg) translateY(-4px)`;
      });
      card.addEventListener('mouseleave', () => { card.style.transform = ''; });
    });

    doc.querySelectorAll('.stDownloadButton button').forEach(btn => {
      if (btn.dataset.mag) return;
      btn.dataset.mag = '1';
      btn.addEventListener('mousemove', (e) => {
        const r = btn.getBoundingClientRect();
        const dx = (e.clientX - (r.left + r.width / 2)) * 0.18;
        const dy = (e.clientY - (r.top + r.height / 2)) * 0.18;
        btn.style.transform = `translate(${dx}px, ${dy}px)`;
      });
      btn.addEventListener('mouseleave', () => { btn.style.transform = ''; });
    });
  }

  new win.MutationObserver(enhanceElements).observe(doc.body, { childList: true, subtree: true });
  setTimeout(enhanceElements, 300);
})();
</script>
""", height=0, width=0)


# ---------------------------------------------------------------- HELPERS
@st.cache_data(show_spinner=False)
def data_uri(paths, color="#E8DCCB"):
    for path in paths:
        if os.path.exists(path):
            with open(path, "rb") as f:
                kind = "png" if path.lower().endswith("png") else "jpeg"
                return f"data:image/{kind};base64,{base64.b64encode(f.read()).decode()}"
    img = Image.new("RGB", (300, 300), color)
    d = ImageDraw.Draw(img)
    d.ellipse((45, 45, 255, 255), fill=GREEN)
    d.ellipse((95, 95, 205, 205), fill="#FAF6F0")
    return f"data:image/png;base64,{base64.b64encode(png_bytes(img)).decode()}"


def png_bytes(img):
    buf = BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def fig_bytes(fig):
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    return buf.getvalue()


def num(x):
    return f"{round(float(x), 3) + 0:g}"


def vec(v):
    return "[" + ", ".join(num(x) for x in v) + "]"


def bm(M):
    M = np.asarray(M)
    if M.ndim == 1:
        M = M.reshape(-1, 1)
    rows = r" \\ ".join(" & ".join(num(x) for x in row) for row in M)
    return r"\begin{bmatrix}" + rows + r"\end{bmatrix}"


def result_box(text):
    st.markdown(f'<div class="result">{text}</div>', unsafe_allow_html=True)


def step_label(text):
    st.markdown(f'<div class="step-label">{text}</div>', unsafe_allow_html=True)


def note_box(text):
    st.markdown(f'<div class="step-note">{text}</div>', unsafe_allow_html=True)


def make_pdf(title, lines, images, table=None):
    buf, css = BytesIO(), getSampleStyleSheet()
    story = [
        Paragraph(title, css["Title"]),
        Paragraph("LINALAB Studio - Group 9, Industrial Engineering Class 3, President University", css["Normal"]),
        Spacer(1, 14),
    ]
    for line in lines:
        story += [Paragraph(line, css["BodyText"]), Spacer(1, 4)]
    if table:
        story += [
            Spacer(1, 8),
            Table(table, style=[("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#6E5D4F"))]),
        ]
    for data in images:
        w, h = Image.open(BytesIO(data)).size
        scale = min(420 / w, 300 / h)
        story += [Spacer(1, 12), PdfImage(BytesIO(data), width=w * scale, height=h * scale)]
    SimpleDocTemplate(buf, pagesize=A4).build(story)
    return buf.getvalue()


# ---------------------------------------------------------------- VECTOR LOGIC (100% ENGLISH)
OPS = [
    "Addition (A + B)",
    "Subtraction (A - B)",
    "Scalar Multiplication (k · A)",
    "Dot Product (A · B)",
    "Cross Product (A × B) — 3D only",
    "Vector Magnitude & Unit Vector",
    "Angle Between Two Vectors",
    "Vector Projection (proj_B A)",
]


def solve(op, a, b, k):
    i = OPS.index(op)
    axes = "xyz"[:len(a)]
    if i in (0, 1):
        s = "+" if i == 0 else "-"
        r = a + b if i == 0 else a - b
        steps = [
            (rf"\vec A = {bm(a)}, \quad \vec B = {bm(b)}",
             "Write both input vectors in column matrix form."),
            (rf"\vec r = {bm(a)} {s} {bm(b)} = \begin{{bmatrix}} " + r" \\ ".join(f"{num(x)} {s} ({num(y)})" for x, y in zip(a, b)) + rf" \end{{bmatrix}} = {bm(r)}",
             " · ".join(f"<strong>r<sub>{c}</sub></strong> = {num(x)} {s} ({num(y)}) = <strong>{num(z)}</strong>" for c, x, y, z in zip(axes, a, b, r))),
        ]
        plain = [f"r_{c} = ({num(x)}) {s} ({num(y)}) = {num(z)}" for c, x, y, z in zip(axes, a, b, r)]
        meaning = (
            "Total displacement obtained by moving along A, then shifting B to the head of A (tip-to-tail / parallelogram diagonal)."
            if i == 0
            else "The vector pointing directly from the head of B to the head of A."
        )
        return dict(formula=rf"\vec r = \vec A {s} \vec B", steps=steps, plain=plain,
                    result=f"A {s} B = {vec(r)}", meaning=meaning, vector=r)

    if i == 2:
        r = k * a
        steps = [
            (rf"k = {num(k)}, \quad \vec A = {bm(a)}",
             "Write the scalar k and vector A in column form."),
            (rf"\vec r = {num(k)} \cdot {bm(a)} = \begin{{bmatrix}} " + r" \\ ".join(f"{num(k)} \cdot ({num(x)})" for x in a) + rf" \end{{bmatrix}} = {bm(r)}",
             " · ".join(f"<strong>r<sub>{c}</sub></strong> = {num(k)} × ({num(x)}) = <strong>{num(z)}</strong>" for c, x, z in zip(axes, a, r))),
        ]
        plain = [f"r_{c} = ({num(k)}) × ({num(x)}) = {num(z)}" for c, x, z in zip(axes, a, r)]
        way = "same direction" if k > 0 else "opposite direction" if k < 0 else "zero vector"
        return dict(formula=r"\vec r = k\vec A", steps=steps, plain=plain, result=f"kA = {vec(r)}",
                    meaning=f"Length scaled by {num(abs(k))} with {way}.", vector=r)

    dot = float(a @ b)
    terms = " + ".join(f"({num(x)})({num(y)})" for x, y in zip(a, b))
    products = " + ".join(f"({num(x * y)})" for x, y in zip(a, b))
    ma, mb = float(np.linalg.norm(a)), float(np.linalg.norm(b))

    if i == 3:
        meaning = (
            "Vectors are perpendicular (orthogonal, 90°)." if np.isclose(dot, 0)
            else "Angle between A and B is acute (< 90°)." if dot > 0
            else "Angle between A and B is obtuse (> 90°)."
        )
        steps = [
            (rf"\vec A \cdot \vec B = {bm(a)} \cdot {bm(b)} = {terms}",
             "Step 1: Pair each matching component of A and B for multiplication."),
            (rf"\vec A \cdot \vec B = {products} = {num(dot)}",
             "Step 2: Multiply each pair, then add all products together to get a single scalar."),
        ]
        return dict(formula=r"\vec A \cdot \vec B = \sum A_i B_i", steps=steps,
                    plain=[f"{terms} = {products} = {num(dot)}"], result=f"A · B = {num(dot)}",
                    meaning=meaning, vector=None)

    if i == 4:
        if len(a) == 2:
            return "Switch the dimension to 3D to compute and visualize the cross product."
        r = np.cross(a, b)
        cx_t1, cx_t2 = a[1]*b[2], a[2]*b[1]
        cy_t1, cy_t2 = a[2]*b[0], a[0]*b[2]
        cz_t1, cz_t2 = a[0]*b[1], a[1]*b[0]
        plain = [
            f"r_x = ({num(a[1])})({num(b[2])}) - ({num(a[2])})({num(b[1])}) = {num(cx_t1)} - {num(cx_t2)} = {num(r[0])}",
            f"r_y = ({num(a[2])})({num(b[0])}) - ({num(a[0])})({num(b[2])}) = {num(cy_t1)} - {num(cy_t2)} = {num(r[1])}",
            f"r_z = ({num(a[0])})({num(b[1])}) - ({num(a[1])})({num(b[0])}) = {num(cz_t1)} - {num(cz_t2)} = {num(r[2])}",
        ]
        steps = [
            (rf"\vec A \times \vec B = \begin{{bmatrix}} ({num(a[1])})({num(b[2])}) - ({num(a[2])})({num(b[1])}) \\ ({num(a[2])})({num(b[0])}) - ({num(a[0])})({num(b[2])}) \\ ({num(a[0])})({num(b[1])}) - ({num(a[1])})({num(b[0])}) \end{{bmatrix}}",
             "Step 1: Substitute A and B components into the 3D cross-product determinant formula."),
            (rf"= \begin{{bmatrix}} {num(cx_t1)} - ({num(cx_t2)}) \\ {num(cy_t1)} - ({num(cy_t2)}) \\ {num(cz_t1)} - ({num(cz_t2)}) \end{{bmatrix}} = {bm(r)}",
             f"Step 2: Simplify each row — <strong>r<sub>x</sub> = {num(r[0])}</strong> · <strong>r<sub>y</sub> = {num(r[1])}</strong> · <strong>r<sub>z</sub> = {num(r[2])}</strong>."),
        ]
        meaning = f"Perpendicular to both A and B; its length ({num(np.linalg.norm(r))}) equals the area of the parallelogram spanned by A and B."
        return dict(
            formula=r"\vec A \times \vec B = \begin{bmatrix} A_yB_z - A_zB_y \\ A_zB_x - A_xB_z \\ A_xB_y - A_yB_x \end{bmatrix}",
            steps=steps, plain=plain, result=f"A × B = {vec(r)}", meaning=meaning, vector=r,
        )

    if i == 5:
        if ma == 0:
            return "A zero vector has magnitude 0 and no defined unit vector."
        u = a / ma
        squares = " + ".join(f"({num(x)})^2" for x in a)
        sq_vals = " + ".join(f"{num(x ** 2)}" for x in a)
        sum_sq = float(np.sum(a ** 2))
        steps = [
            (rf"\|\vec A\| = \sqrt{{{squares}}} = \sqrt{{{sq_vals}}} = \sqrt{{{num(sum_sq)}}} = {num(ma)}",
             "Step 1 (Magnitude): Square each component, sum them, then take the square root."),
            (rf"\hat u = \frac{{1}}{{{num(ma)}}} {bm(a)} = \begin{{bmatrix}} " + r" \\ ".join(rf"\frac{{{num(x)}}}{{{num(ma)}}}" for x in a) + rf" \end{{bmatrix}} = {bm(u)}",
             f"Step 2 (Unit Vector): Divide each component of A by |A| = {num(ma)} so the resulting vector has length 1."),
        ]
        return dict(formula=r"\|\vec A\| = \sqrt{\sum A_i^2},\quad \hat u = \frac{\vec A}{\|\vec A\|}",
                    steps=steps,
                    plain=[f"|A| = sqrt({squares}) = sqrt({num(sum_sq)}) = {num(ma)}", f"u = A / |A| = {vec(u)}"],
                    result=f"|A| = {num(ma)}  |  u = {vec(u)}",
                    meaning="Magnitude measures vector length; unit vector preserves direction with length 1.",
                    vector=u)

    if i == 6:
        if ma == 0 or mb == 0:
            return "The angle is undefined when either vector is the zero vector."
        cos = float(np.clip(dot / (ma * mb), -1, 1))
        deg = float(np.degrees(np.arccos(cos)))
        kind = "a right angle (90°)" if np.isclose(deg, 90) else "an acute angle (< 90°)" if deg < 90 else "an obtuse angle (> 90°)"
        steps = [
            (rf"\vec A \cdot \vec B = {terms} = {num(dot)}",
             "Step 1: Compute the dot product of A and B."),
            (rf"\|\vec A\| = {num(ma)}, \quad \|\vec B\| = {num(mb)}",
             "Step 2: Compute the magnitude (length) of each vector."),
            (rf"\cos\theta = \frac{{{num(dot)}}}{{({num(ma)})({num(mb)})}} = \frac{{{num(dot)}}}{{{num(ma * mb)}}} = {cos:.4f}",
             "Step 3: Substitute into the cosine formula and simplify."),
            (rf"\theta = \arccos({cos:.4f}) = {deg:.2f}^\circ",
             "Step 4: Apply inverse cosine (arccos) to get the angle in degrees."),
        ]
        return dict(formula=r"\cos\theta = \frac{\vec A \cdot \vec B}{\|\vec A\|\,\|\vec B\|}",
                    steps=steps,
                    plain=[f"A·B = {num(dot)}", f"|A| = {num(ma)}, |B| = {num(mb)}",
                           f"cos(theta) = {cos:.4f}", f"theta = {deg:.2f}°"],
                    result=f"θ = {deg:.2f}°", meaning=f"Vectors A and B form {kind}.", vector=None)

    if mb == 0:
        return "Vector B cannot be the zero vector when computing a projection."
    s = dot / mb ** 2
    r = s * b
    steps = [
        (rf"\vec A \cdot \vec B = {terms} = {num(dot)}",
         "Step 1: Compute the dot product A · B."),
        (rf"\|\vec B\|^2 = " + " + ".join(f"({num(x)})^2" for x in b) + rf" = {num(mb ** 2)}",
         "Step 2: Compute the squared magnitude of vector B."),
        (rf"k = \frac{{\vec A \cdot \vec B}}{{\|\vec B\|^2}} = \frac{{{num(dot)}}}{{{num(mb ** 2)}}} = {num(s)}",
         "Step 3: Divide A · B by |B|² to find the projection scalar k."),
        (rf"\text{{proj}}_{{\vec B}}\vec A = {num(s)} \cdot {bm(b)} = {bm(r)}",
         f"Step 4: Multiply scalar k = {num(s)} by vector B."),
    ]
    return dict(formula=r"\text{proj}_{\vec B}\vec A = \frac{\vec A \cdot \vec B}{\|\vec B\|^2}\vec B",
                steps=steps,
                plain=[f"A·B = {num(dot)}", f"|B|^2 = {num(mb ** 2)}", f"k = {num(s)}", f"projection = {vec(r)}"],
                result=f"proj_B A = {vec(r)}",
                meaning="The orthogonal shadow of vector A lying along vector B.", vector=r)


def vector_plots(items):
    is3d = len(items[0][1]) == 3
    lim = max(5, max(np.abs(v).max() for _, v, _ in items)) * 1.35
    fig = go.Figure()
    mfig = plt.figure(figsize=(6, 4.5))
    max_ = mfig.add_subplot(111, projection="3d" if is3d else None)
    for name, v, color in items:
        xyz = [[0, float(c)] for c in v]
        label = f"{name} {vec(v)}"
        common = dict(name=label, mode="lines+markers+text", text=["", vec(v)],
                      textposition="top center", line=dict(color=color, width=6 if is3d else 3.5))
        if is3d:
            fig.add_trace(go.Scatter3d(x=xyz[0], y=xyz[1], z=xyz[2], marker=dict(size=5, symbol="diamond"), **common))
            max_.quiver(0, 0, 0, *v, color=color, label=label)
        else:
            try:
                fig.add_trace(go.Scatter(x=xyz[0], y=xyz[1], marker=dict(size=[0, 14], symbol="arrow", angleref="previous"), **common))
            except ValueError:
                fig.add_trace(go.Scatter(x=xyz[0], y=xyz[1], marker=dict(size=[0, 10], symbol="circle"), **common))
            max_.quiver(0, 0, *v, angles="xy", scale_units="xy", scale=1, color=color, label=label)
    max_.set_xlim(-lim, lim)
    max_.set_ylim(-lim, lim)
    max_.set_xlabel("X")
    max_.set_ylabel("Y")
    if is3d:
        max_.set_zlim(-lim, lim)
        max_.set_zlabel("Z")
        axis = dict(range=[-lim, lim], gridcolor=GRID_COLOR, zerolinecolor=AXIS_COLOR, showbackground=False)
        fig.update_layout(scene=dict(xaxis=dict(title="X", **axis), yaxis=dict(title="Y", **axis),
                                     zaxis=dict(title="Z", **axis), aspectmode="cube"))
    else:
        max_.set_aspect("equal")
        max_.grid(color=GRID_COLOR, alpha=0.6)
        fig.update_xaxes(title="X", range=[-lim, lim], gridcolor=GRID_COLOR, zeroline=True,
                         zerolinecolor=AXIS_COLOR, zerolinewidth=1.8, fixedrange=False)
        fig.update_yaxes(title="Y", range=[-lim, lim], gridcolor=GRID_COLOR, zeroline=True,
                         zerolinecolor=AXIS_COLOR, zerolinewidth=1.8, scaleanchor="x", fixedrange=False)
    max_.legend()
    fig.update_layout(
        height=390, paper_bgcolor=BG, plot_bgcolor="#FFFFFF", font_color=ESPRESSO,
        dragmode="pan",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(l=8, r=8, t=28, b=8),
    )
    return fig, fig_bytes(mfig)


# ---------------------------------------------------------------- IMAGE LOGIC
def demo_image():
    if os.path.exists("assets/demo.png"):
        return Image.open("assets/demo.png")
    img = Image.new("RGB", (360, 300), "#F2EBE1")
    d = ImageDraw.Draw(img)
    d.rectangle((90, 130, 270, 260), fill=ORANGE)
    d.polygon([(70, 130), (180, 40), (290, 130)], fill=GREEN)
    d.rectangle((160, 190, 200, 260), fill=ESPRESSO)
    d.ellipse((295, 20, 340, 65), fill="#E3A857")
    return img


def warp(img, M):
    w, h = img.size
    to_screen = np.array([[1, 0, w / 2], [0, -1, h / 2], [0, 0, 1]])
    mat = to_screen @ M @ np.linalg.inv(to_screen)
    if abs(np.linalg.det(mat)) < 1e-9:
        return None
    inv = np.linalg.inv(mat)
    return img.transform((w, h), Image.AFFINE, tuple(inv[:2].ravel()),
                         resample=Image.BICUBIC, fillcolor=(250, 246, 240))


# ---------------------------------------------------------------- CLEAN LEFT NAVIGATION
logo = data_uri(["assets/logo.png", "logo.png"])
PAGES = [
    "01. Overview & Team",
    "02. Vector Operations",
    "03. Geometric Transforms",
]
if "active_page" not in st.session_state or st.session_state.active_page not in PAGES:
    st.session_state.active_page = PAGES[0]

nav_col, main_col = st.columns([1, 3.6], gap="large")

with nav_col:
    st.markdown(
        f'<div style="background:#F2EBE1; border:1.5px solid #2C1E16; border-radius:18px; '
        f'padding:1.2rem 1rem; text-align:center; margin-bottom:1rem; box-shadow:3px 3px 0px #4F6F52;">'
        f'<img src="{logo}" style="width:60px; height:60px; border-radius:14px; margin-bottom:0.4rem;">'
        f'<h3 style="margin:0; font-weight:700;">LINALAB</h3>'
        f'<p style="font-size:0.78rem; margin:0.2rem 0 0; font-weight:600; color:#4F6F52;">Group 9 · IE Class 3</p>'
        f'</div>',
        unsafe_allow_html=True,
    )
    for p in PAGES:
        is_active = st.session_state.active_page == p
        if st.button(
            p,
            key=f"nav_{p}",
            use_container_width=True,
            type="primary" if is_active else "secondary",
        ):
            st.session_state.active_page = p
            st.rerun()

page = st.session_state.active_page

# ---------------------------------------------------------------- MAIN CONTENT AREA
with main_col:
    st.markdown(
        f'<div class="hero reveal visible"><img src="{logo}"><p class="eyebrow"> President University · Industrial Engineering (Batch 2025) · Class 3 · Group 9</p>'
        '<h1>LINALAB Studio</h1><p style="font-weight:500; opacity:0.85;">Linear Algebra Interactive Playground</p></div>',
        unsafe_allow_html=True,
    )

    # PAGE 1: OVERVIEW & TEAM
    if page == PAGES[0]:
        st.markdown("### Meet Group 9")
        st.write("This project was developed by the following team members:")

        team = [
            ("Selin Anjelia Tambunan", "Class 3 · IEN", "Group 9", "004202500077", "Selin"),
            ("Damar Aji Laksono", "Class 3 · IEN", "Group 9", "004202500149", "Damar"),
            ("Kelia Maura Simanjuntak", "Class 3 · IEN", "Group 9", "004202500050", "Kelia"),
        ]
        cols = st.columns(3, gap="medium")
        for col, (name, cls, grp, sid, f) in zip(cols, team):
            photo = data_uri([f"assets/{f}.jpeg", f"assets/{f.lower()}.jpg", f"{f}.jpeg", f"{f.lower()}.jpg"])
            with col:
                st.markdown(
                    f'<div class="card" style="margin-bottom:1.8rem;">'
                    f'<img src="{photo}" style="width:150px; height:150px; object-fit:cover; border-radius:18px; margin-bottom:0.9rem;">'
                    f'<h4 class="team-name">{name}</h4>'
                    f'<div class="team-meta">'
                    f'<div><span>Class</span><strong>{cls}</strong></div>'
                    f'<div><span>Group</span><strong>{grp}</strong></div>'
                    f'<div><span>SID</span><strong>{sid}</strong></div>'
                    f'</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

        st.markdown("### Project Overview")
        st.caption("Click any section below to explore what LINALAB Studio offers.")

        with st.expander("02. Vector Operations & Visualization", expanded=True):
            st.markdown("""
            Includes all **8 required vector operations** with interactive **2D and 3D plotting**:
            - **Addition, Subtraction, Scalar Multiplication, and Dot Product**
            - **Cross Product (3D), Vector Magnitude & Unit Vector, Angle Between Two Vectors, and Vector Projection**
            - Displays **formulas, matrix notation `[ ]`, step-by-step calculations, plain-English interpretations, and PDF export**.
            """)

        with st.expander("03. Geometric Transformations — 3×3 Homogeneous Matrices"):
            st.markdown("""
            Upload any **PNG or JPG image** (or use the built-in house demo image) and explore all **5 required transformations**:
            - **Rotation, Scaling, Reflection (X-axis, Y-axis, y = x), Shearing, and Translation**
            - Shows the **original image, interactive parameters, transformation matrix `[T]`, step-by-step multiplication `[T] · [P] = [P']`, and transformed image**
            - Includes **corner coordinate table, zoomable coordinate-plane view, PNG download, and PDF report export**.
            """)

    # PAGE 2: VECTOR OPERATIONS (Coordinate Plane on LEFT + Graph Guide, Math on RIGHT)
    elif page == PAGES[1]:
        left, right = st.columns([1.08, 1.38], gap="large")
        with left:
            st.markdown("### Vector Input")
            dim = st.radio("Dimension", ["2D", "3D"], horizontal=True)
            op = st.selectbox("Operation", OPS)
            k = st.number_input("Scalar (k)", value=2.0, step=0.5) if op == OPS[2] else 1.0
            vectors = []
            for name, defaults, dot_color in (("A", (3.0, 4.0, 2.0), GREEN), ("B", (1.0, -2.0, 5.0), ORANGE)):
                st.markdown(
                    f'<div class="vec-badge"><span class="vec-dot" style="background:{dot_color};"></span>Vector {name}</div>',
                    unsafe_allow_html=True,
                )
                n = int(dim[0])
                vectors.append(np.array([
                    c.number_input(f"{name}{x}", value=d, step=0.5, key=f"{name}{x}")
                    for c, x, d in zip(st.columns(n), "xyz", defaults)
                ]))
            a, b = vectors
            sol = solve(op, a, b, k)
            items = [("A", a, GREEN), ("B", b, ORANGE)]
            if not isinstance(sol, str) and sol["vector"] is not None:
                items.append(("Result", sol["vector"], ESPRESSO))

            st.markdown("#### Coordinate Plane View")
            st.caption("Scroll to zoom in or out, drag to pan.")
            plot, png = vector_plots(items)
            st.plotly_chart(
                plot, theme=None, use_container_width=True,
                config={"scrollZoom": True, "displaylogo": False, "modeBarButtonsToAdd": ["zoomIn2d", "zoomOut2d", "resetScale2d"]},
            )
            axis_note = " &nbsp;·&nbsp; <strong>Z-axis:</strong> Vertical depth axis (3D only)." if dim == "3D" else ""
            st.markdown(
                f'<div class="graph-guide">'
                f'<strong>Graph Guide:</strong><br>'
                f'<span style="color:{GREEN}; font-weight:700;">Green (A)</span> &nbsp;|&nbsp; '
                f'<span style="color:{ORANGE}; font-weight:700;">Terracotta (B)</span> &nbsp;|&nbsp; '
                f'<span style="color:{ESPRESSO}; font-weight:700;">Espresso (Result)</span><br>'
                f'<strong>X-axis:</strong> Horizontal line &nbsp;·&nbsp; <strong>Y-axis:</strong> Vertical line{axis_note}<br>'
                f'<strong>Tip-to-tail / Shift to head of B:</strong> Placing A starting at the head of B shows the resultant diagonal.<br>'
                f'<strong>Parallelogram:</strong> A and B form two sides of a parallelogram; the diagonal represents <em>A + B</em> (in 3D, its area equals <em>|A × B|</em>).'
                f'</div>',
                unsafe_allow_html=True,
            )

        with right:
            if isinstance(sol, str):
                st.warning(sol)
            else:
                step_label("1. Formula")
                st.latex(sol["formula"])

                step_label("2. Step-by-Step Calculation")
                for tex, note in sol["steps"]:
                    st.latex(tex)
                    note_box(note)

                step_label("3. Result")
                result_box(sol["result"])

                step_label("4. Interpretation")
                st.info(sol["meaning"])

                lines = [f"Operation: {op}", f"A = {vec(a)}", f"B = {vec(b)}"]
                if op == OPS[2]:
                    lines.append(f"k = {num(k)}")
                lines += ["<b>Calculation</b>", *sol["plain"], f"<b>Result: {sol['result']}</b>",
                          f"Interpretation: {sol['meaning']}"]
                st.download_button(
                    "↓ Download PDF Report",
                    make_pdf("Vector Operation Report", lines, [png]),
                    "linalab_vector_report.pdf",
                    "application/pdf",
                )

    # PAGE 3: GEOMETRIC TRANSFORMATIONS
    elif page == PAGES[2]:
        left, right = st.columns([1.05, 1.35], gap="large")
        with left:
            st.markdown("### Transformation Controls")
            uploaded = st.file_uploader("Upload PNG / JPG (or use built-in demo)", type=["png", "jpg", "jpeg"])
            preset = st.selectbox("Transformation Type", [
                "Rotation", "Scaling", "Reflection (X-axis)", "Reflection (Y-axis)",
                "Reflection (y = x)", "Shearing", "Translation",
            ])
            M = np.eye(3)
            formula_tex = ""
            interp_text = ""
            if preset == "Rotation":
                deg = st.slider("Angle (°), counter-clockwise", -180, 180, 45)
                r = np.radians(deg)
                M[:2, :2] = [[np.cos(r), -np.sin(r)], [np.sin(r), np.cos(r)]]
                formula_tex = rf"R({deg}^\circ) = \begin{{bmatrix}} \cos {deg}^\circ & -\sin {deg}^\circ & 0 \\ \sin {deg}^\circ & \cos {deg}^\circ & 0 \\ 0 & 0 & 1 \end{{bmatrix}}"
                interp_text = f"Rotates the image {deg}° counter-clockwise around [0, 0]."
            elif preset == "Scaling":
                sx = st.slider("Scale X", 0.2, 3.0, 1.5, 0.1)
                sy = st.slider("Scale Y", 0.2, 3.0, 0.8, 0.1)
                M[0, 0], M[1, 1] = sx, sy
                formula_tex = rf"S({num(sx)}, {num(sy)}) = \begin{{bmatrix}} s_x & 0 & 0 \\ 0 & s_y & 0 \\ 0 & 0 & 1 \end{{bmatrix}}"
                interp_text = f"Scales width by {num(sx)}× and height by {num(sy)}×."
            elif preset == "Shearing":
                shx = st.slider("Shear X", -2.0, 2.0, 0.6, 0.1)
                shy = st.slider("Shear Y", -2.0, 2.0, 0.0, 0.1)
                M[0, 1], M[1, 0] = shx, shy
                formula_tex = r"Sh = \begin{bmatrix} 1 & sh_x & 0 \\ sh_y & 1 & 0 \\ 0 & 0 & 1 \end{bmatrix}"
                interp_text = "Slants the image along X and/or Y while keeping area constant."
            elif preset == "Reflection (X-axis)":
                M[1, 1] = -1
                formula_tex = r"Ref_x = \begin{bmatrix} 1 & 0 & 0 \\ 0 & -1 & 0 \\ 0 & 0 & 1 \end{bmatrix}"
                interp_text = "Mirrors the image vertically across the X-axis."
            elif preset == "Reflection (Y-axis)":
                M[0, 0] = -1
                formula_tex = r"Ref_y = \begin{bmatrix} -1 & 0 & 0 \\ 0 & 1 & 0 \\ 0 & 0 & 1 \end{bmatrix}"
                interp_text = "Mirrors the image horizontally across the Y-axis."
            elif preset == "Reflection (y = x)":
                M[:2, :2] = [[0, 1], [1, 0]]
                formula_tex = r"Ref_{y=x} = \begin{bmatrix} 0 & 1 & 0 \\ 1 & 0 & 0 \\ 0 & 0 & 1 \end{bmatrix}"
                interp_text = "Mirrors diagonally by swapping X and Y coordinates."
            else:
                tx = st.slider("Shift X (px)", -150, 150, 50, 5)
                ty = st.slider("Shift Y (px)", -150, 150, 30, 5)
                M[0, 2], M[1, 2] = tx, ty
                formula_tex = rf"Tr({tx}, {ty}) = \begin{{bmatrix}} 1 & 0 & t_x \\ 0 & 1 & t_y \\ 0 & 0 & 1 \end{{bmatrix}}"
                interp_text = f"Shifts the image by {tx} px on X and {ty} px on Y."

            step_label("1. Formula")
            st.latex(formula_tex)

            step_label("2. Matrix & Determinant")
            st.latex("T = " + bm(M))
            det = float(np.linalg.det(M[:2, :2]))
            st.latex(rf"\det(T_{{2\times2}}) = ({num(M[0,0])})({num(M[1,1])}) - ({num(M[0,1])})({num(M[1,0])}) = {num(det)}")

            step_label("3. Interpretation")
            st.info(f"{interp_text} Area scale = **{num(abs(det))}×**.")

            img = (Image.open(uploaded) if uploaded else demo_image()).convert("RGB")
            img.thumbnail((360, 360))
            w, h = img.size
            corners = np.array([[-w / 2, w / 2, w / 2, -w / 2], [h / 2, h / 2, -h / 2, -h / 2], [1, 1, 1, 1]])
            moved = M @ corners

            st.markdown("#### Coordinate Plane View")
            st.caption("Scroll to zoom in or out, drag to pan.")
            all_x = np.concatenate([corners[0], moved[0]])
            all_y = np.concatenate([corners[1], moved[1]])
            pad = max(120, max(abs(all_x).max(), abs(all_y).max()) * 1.45)

            plot = go.Figure()
            mfig, axm = plt.subplots(figsize=(6, 4.5))
            for name, pts, color, dash in [("Original", corners, GREEN, "dash"), ("Transformed", moved, ORANGE, "solid")]:
                x, y = [list(pts[j]) + [pts[j][0]] for j in (0, 1)]
                plot.add_trace(go.Scatter(x=x, y=y, name=name, fill="toself", mode="lines+markers",
                                          line=dict(color=color, width=3, dash=dash)))
                axm.plot(x, y, "--" if dash == "dash" else "-", color=color, linewidth=2, label=name)
            plot.update_xaxes(title="X (px)", range=[-pad, pad], gridcolor=GRID_COLOR,
                              zeroline=True, zerolinecolor=AXIS_COLOR, zerolinewidth=1.8, fixedrange=False)
            plot.update_yaxes(title="Y (px)", range=[-pad, pad], gridcolor=GRID_COLOR,
                              zeroline=True, zerolinecolor=AXIS_COLOR, zerolinewidth=1.8, scaleanchor="x", fixedrange=False)
            plot.update_layout(
                height=390, paper_bgcolor=BG, plot_bgcolor="#FFFFFF", font_color=ESPRESSO,
                dragmode="pan",
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
                margin=dict(l=8, r=8, t=28, b=8),
            )
            st.plotly_chart(
                plot, theme=None, use_container_width=True,
                config={"scrollZoom": True, "displaylogo": False, "modeBarButtonsToAdd": ["zoomIn2d", "zoomOut2d", "resetScale2d"]},
            )
            axm.set_aspect("equal")
            axm.grid(color=GRID_COLOR, alpha=0.6)
            axm.set_xlabel("X (px)")
            axm.set_ylabel("Y (px)")
            axm.legend()
            graph = fig_bytes(mfig)

        with right:
            singular = abs(det) < 1e-9
            out = None
            if singular:
                st.warning("det = 0: the image collapses into a line or point.")
                st.image(img, caption="Original Image")
            else:
                out = warp(img, M)
                if out is None:
                    st.warning("The transformation matrix is singular.")
                    st.image(img, caption="Original Image")
                else:
                    c1, c2 = st.columns(2)
                    c1.image(img, caption="Original Image", use_container_width=True)
                    c2.image(out, caption=f"Transformed: {preset}", use_container_width=True)

            st.markdown("#### Corner Coordinates (Origin at Centre, px)")
            corner_names = ["Top Left", "Top Right", "Bottom Right", "Bottom Left"]
            rows = [
                [n, vec(p), vec(q)]
                for n, p, q in zip(corner_names, corners[:2].T, moved[:2].T)
            ]
            st.dataframe(pd.DataFrame(rows, columns=["Corner", "Original [x, y]", "Transformed [x', y']"]), hide_index=True)

            with st.expander("Step-by-Step Corner Multiplication  [T] · [P] = [P']", expanded=True):
                for idx, cname in enumerate(corner_names):
                    x, y = corners[0, idx], corners[1, idx]
                    xp, yp = moved[0, idx], moved[1, idx]
                    st.markdown(f"**{cname}**")
                    st.latex(
                        bm(M) + rf" \begin{{bmatrix}} {num(x)} \\ {num(y)} \\ 1 \end{{bmatrix}} = "
                        rf"\begin{{bmatrix}} {num(xp)} \\ {num(yp)} \\ 1 \end{{bmatrix}}"
                    )
                    note_box(
                        f"<strong>x′</strong> = ({num(M[0,0])})({num(x)}) + ({num(M[0,1])})({num(y)}) + ({num(M[0,2])})(1) = <strong>{num(xp)}</strong>"
                        f"<br><strong>y′</strong> = ({num(M[1,0])})({num(x)}) + ({num(M[1,1])})({num(y)}) + ({num(M[1,2])})(1) = <strong>{num(yp)}</strong>"
                    )

            if out is not None:
                d1, d2 = st.columns(2)
                d1.download_button("↓ Download Image (PNG)", png_bytes(out), "linalab_transformed.png", "image/png")
                lines = [f"Transformation: {preset}", "Homogeneous Matrix T:", *[vec(row) for row in M], f"det = {num(det)}"]
                report = make_pdf(
                    "Geometric Transformation Report",
                    lines,
                    [png_bytes(img), png_bytes(out), graph],
                    [["Corner", "Original [x, y]", "Transformed [x', y']"], *rows],
                )
                d2.download_button("↓ Download PDF Report", report, "linalab_transform_report.pdf", "application/pdf")