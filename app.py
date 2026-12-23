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
    page_title="LINALAB | Linear Algebra Studio",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="collapsed",
)

BROWN, TAN, DARK, BG = "#8C5A3C", "#C88D60", "#2C1E16", "#FAF6F0"

# ---------------------------------------------------------------- STYLE
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Syne:wght@600;700&display=swap');

html { scroll-behavior: smooth; }
.stApp, [data-testid="stHeader"] {
    background: #FAF6F0;
    color: #2C1E16;
    font-family: 'DM Sans', sans-serif;
}
#MainMenu, footer, header { visibility: hidden; }
.block-container { max-width: 1280px; padding-top: 1.5rem; padding-bottom: 4rem; }
p, label, li { color: #2C1E16; }
h1, h2, h3, h4 { font-family: 'Syne', sans-serif !important; color: #2C1E16 !important; letter-spacing: -0.02em; }

/* Hero & Result Box */
.hero, .result { background: #F2EBE1; border: 1px solid #E0D5C1; border-radius: 22px; }
.hero { text-align: center; padding: 2.1rem 2rem; margin-bottom: 1.5rem; }
.hero img { width: 74px; height: 74px; object-fit: contain; border-radius: 16px; margin-bottom: .5rem; }
.hero h1 {
    font-size: 2.65rem !important;
    font-weight: 700 !important;
    line-height: 1.1 !important;
    margin: 0.25rem 0 0.4rem !important;
    letter-spacing: -0.025em !important;
}
.hero .eyebrow { text-transform: uppercase; letter-spacing: 0.14em; font-size: 0.78rem; color: #8C5A3C; font-weight: 600; margin: 0; }
.result { border-left: 5px solid #8C5A3C; padding: 1rem 1.3rem; margin-bottom: 1rem; font-size: 1.15rem; font-weight: 600; }

/* Clickable Overview Boxes (Clean Bold) */
[data-testid="stExpander"] {
    background: #FFFFFF !important;
    border: 1.5px solid #2C1E16 !important;
    border-radius: 16px !important;
    box-shadow: 3px 3px 0px #2C1E16 !important;
    margin-bottom: 0.9rem !important;
    transition: transform 0.15s ease, box-shadow 0.15s ease, border-color 0.15s ease !important;
    overflow: hidden;
}
[data-testid="stExpander"]:hover {
    transform: translate(-2px, -2px);
    box-shadow: 5px 5px 0px #8C5A3C !important;
    border-color: #8C5A3C !important;
}
[data-testid="stExpander"] summary {
    font-family: 'Syne', sans-serif !important;
    font-weight: 600 !important;
    font-size: 1.02rem !important;
    color: #2C1E16 !important;
    padding: 0.85rem 1.2rem !important;
}

/* Spotlight + Tilt Card */
.card {
    position: relative;
    overflow: hidden;
    background: #FFFFFF;
    border: 1.5px solid #E0D5C1;
    border-radius: 22px;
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
    background: radial-gradient(260px circle at var(--mx, 50%) var(--my, 50%), rgba(140, 90, 60, 0.14), transparent 65%);
    opacity: 0;
    transition: opacity 0.25s ease;
    pointer-events: none;
}
.card:hover::before { opacity: 1; }
.card:hover { border-color: #8C5A3C; box-shadow: 0 18px 40px rgba(44, 30, 22, 0.08); }
.team-name {
    font-family: 'Syne', sans-serif !important;
    font-weight: 600 !important;
    font-size: 1.15rem !important;
    line-height: 1.25 !important;
    margin: 0.1rem 0 0.7rem !important;
    color: #2C1E16 !important;
}
.team-meta {
    background: #FAF6F0;
    border: 1px solid #E8DCCB;
    border-radius: 14px;
    padding: 0.65rem 0.85rem;
    text-align: left;
    font-size: 0.86rem;
    line-height: 1.55;
}
.team-meta div { display: flex; justify-content: space-between; gap: 0.5rem; }
.team-meta span { color: #8C5A3C; font-weight: 600; }
.team-meta strong { color: #2C1E16; font-weight: 600; }

/* Scroll reveal */
.reveal { opacity: 0; transform: translateY(18px); transition: opacity 0.55s ease, transform 0.55s ease; }
.reveal.visible { opacity: 1; transform: translateY(0); }

/* Buttons (Nav + Magnetic Action Buttons) */
.stButton button, .stDownloadButton button {
    border-radius: 14px !important;
    padding: 0.62rem 1.15rem !important;
    font-weight: 600 !important;
    transition: transform 0.15s ease-out, background 0.2s ease, box-shadow 0.2s ease !important;
}
.stButton button[kind="secondary"] {
    background: #FFFFFF !important;
    border: 1.5px solid #E0D5C1 !important;
    color: #2C1E16 !important;
}
.stButton button[kind="secondary"] p { color: #2C1E16 !important; }
.stButton button[kind="secondary"]:hover {
    border-color: #8C5A3C !important;
    transform: translateX(3px);
}
.stButton button[kind="primary"], .stDownloadButton button {
    background: #2C1E16 !important;
    border: 1.5px solid #2C1E16 !important;
    box-shadow: 3px 3px 0px #8C5A3C !important;
}
.stButton button[kind="primary"] p, .stDownloadButton button p { color: #FAF6F0 !important; }
.stButton button[kind="primary"]:hover, .stDownloadButton button:hover {
    background: #8C5A3C !important;
    border-color: #8C5A3C !important;
}

/* Dropdown */
div[data-baseweb="select"] > div {
    border-radius: 14px !important;
    border-color: #E0D5C1 !important;
    background: #FFFFFF !important;
}
div[data-baseweb="select"] > div:hover { border-color: #8C5A3C !important; }

/* Custom Cursor & Back to Top */
#linalab-cursor-dot, #linalab-cursor-ring {
    position: fixed; top: 0; left: 0; pointer-events: none; z-index: 99999;
    transform: translate(-50%, -50%); border-radius: 50%;
}
#linalab-cursor-dot { width: 8px; height: 8px; background: #2C1E16; }
#linalab-cursor-ring {
    width: 34px; height: 34px; border: 1.5px solid rgba(140, 90, 60, 0.65);
    transition: width 0.2s ease, height 0.2s ease, border-color 0.2s ease;
}
#linalab-back-top {
    position: fixed; right: 24px; bottom: 24px; z-index: 9999;
    width: 46px; height: 46px; border-radius: 50%;
    border: 1px solid #E0D5C1; background: #2C1E16; color: #FAF6F0;
    font-size: 18px; cursor: pointer; opacity: 0; pointer-events: none;
    transition: opacity 0.25s ease, transform 0.2s ease, background 0.2s ease;
    box-shadow: 0 10px 25px rgba(44, 30, 22, 0.2);
}
#linalab-back-top.show { opacity: 1; pointer-events: auto; }
#linalab-back-top:hover { background: #8C5A3C; transform: translateY(-3px); }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------- INTERACTIVE FX + SOFT WHOOSH / POP / DUG SOUNDS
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

  // Soft warm "DUG" thump
  function playDug() {
    try {
      const ctx = getCtx();
      const now = ctx.currentTime;
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(145, now);
      osc.frequency.exponentialRampToValueAtTime(48, now + 0.11);
      gain.gain.setValueAtTime(0.32, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.13);
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start(now);
      osc.stop(now + 0.14);
    } catch (e) {}
  }

  // Gentle "POP" sound (for expanders, dropdowns, inputs)
  function playPop() {
    try {
      const ctx = getCtx();
      const now = ctx.currentTime;
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(360, now);
      osc.frequency.exponentialRampToValueAtTime(190, now + 0.07);
      gain.gain.setValueAtTime(0.24, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.08);
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start(now);
      osc.stop(now + 0.09);
    } catch (e) {}
  }

  // Very soft, airy "WHOOSH" (for navigation / page switching)
  function playWhoosh() {
    try {
      const ctx = getCtx();
      const now = ctx.currentTime;
      const dur = 0.24;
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
      gain.gain.linearRampToValueAtTime(0.12, now + 0.09);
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

  // Custom cursor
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

  // Back to top button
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

  // Spotlight + Tilt Cards, Magnetic Buttons, Scroll Reveal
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
    d.ellipse((45, 45, 255, 255), fill=BROWN)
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
    return "(" + ", ".join(num(x) for x in v) + ")"


def bm(M):
    M = np.asarray(M)
    if M.ndim == 1:
        M = M.reshape(-1, 1)
    rows = r" \\ ".join(" & ".join(num(x) for x in row) for row in M)
    return r"\begin{bmatrix}" + rows + r"\end{bmatrix}"


def result_box(text):
    st.markdown(f'<div class="result">{text}</div>', unsafe_allow_html=True)


def make_pdf(title, lines, images, table=None):
    buf, css = BytesIO(), getSampleStyleSheet()
    story = [
        Paragraph(title, css["Title"]),
        Paragraph("LINALAB - Group 9, Industrial Engineering Class 3, President University", css["Normal"]),
        Spacer(1, 14),
    ]
    for line in lines:
        story += [Paragraph(line, css["BodyText"]), Spacer(1, 4)]
    if table:
        story += [
            Spacer(1, 8),
            Table(table, style=[("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#8C735E"))]),
        ]
    for data in images:
        w, h = Image.open(BytesIO(data)).size
        scale = min(420 / w, 300 / h)
        story += [Spacer(1, 12), PdfImage(BytesIO(data), width=w * scale, height=h * scale)]
    SimpleDocTemplate(buf, pagesize=A4).build(story)
    return buf.getvalue()


# ---------------------------------------------------------------- VECTOR LOGIC
OPS = [
    "Addition (A + B)",
    "Subtraction (A - B)",
    "Scalar Multiplication (k · A)",
    "Dot Product (A · B)",
    "Cross Product (A × B), 3D only",
    "Magnitude & Unit Vector",
    "Angle Between Vectors",
    "Vector Projection (proj_B A)",
]


def solve(op, a, b, k):
    i = OPS.index(op)
    axes = "xyz"[:len(a)]
    if i in (0, 1):
        s = "+" if i == 0 else "-"
        r = a + b if i == 0 else a - b
        steps = [rf"r_{c} = ({num(x)}) {s} ({num(y)}) = {num(z)}" for c, x, y, z in zip(axes, a, b, r)]
        plain = [f"r_{c} = ({num(x)}) {s} ({num(y)}) = {num(z)}" for c, x, y, z in zip(axes, a, b, r)]
        meaning = (
            "A + B is the total displacement: move along A, then along B."
            if i == 0
            else "A - B is the vector that points from the tip of B to the tip of A."
        )
        return dict(formula=rf"\vec r = \vec A {s} \vec B", steps=steps, plain=plain,
                    result=f"A {s} B = {vec(r)}", meaning=meaning, vector=r)
    if i == 2:
        r = k * a
        plain = [f"r_{c} = ({num(k)}) × ({num(x)}) = {num(z)}" for c, x, z in zip(axes, a, r)]
        steps = [rf"r_{c} = ({num(k)})({num(x)}) = {num(z)}" for c, x, z in zip(axes, a, r)]
        way = "the same direction" if k > 0 else "the opposite direction" if k < 0 else "no direction (zero vector)"
        return dict(formula=r"\vec r = k\vec A", steps=steps, plain=plain, result=f"kA = {vec(r)}",
                    meaning=f"The length is multiplied by {num(abs(k))} and the result has {way}.", vector=r)
    dot = float(a @ b)
    terms = " + ".join(f"({num(x)})({num(y)})" for x, y in zip(a, b))
    ma, mb = float(np.linalg.norm(a)), float(np.linalg.norm(b))
    if i == 3:
        meaning = (
            "The vectors are perpendicular (orthogonal)." if np.isclose(dot, 0)
            else "The angle between the vectors is acute." if dot > 0
            else "The angle between the vectors is obtuse or opposite."
        )
        return dict(formula=r"\vec A\cdot\vec B=\sum A_iB_i", steps=[f"{terms} = {num(dot)}"],
                    plain=[f"{terms} = {num(dot)}"], result=f"A · B = {num(dot)}",
                    meaning=meaning, vector=None)
    if i == 4:
        if len(a) == 2:
            return "Switch the dimension to 3D to compute the cross product."
        r = np.cross(a, b)
        plain = [
            f"r_{c} = ({num(a[p])})({num(b[q])}) - ({num(a[q])})({num(b[p])}) = {num(z)}"
            for c, p, q, z in zip("xyz", (1, 2, 0), (2, 0, 1), r)
        ]
        meaning = (
            f"The result is perpendicular to A and B. Its length {num(np.linalg.norm(r))} "
            "equals the area of the parallelogram formed by A and B."
        )
        return dict(formula=r"\vec A\times\vec B=(A_yB_z-A_zB_y,\;A_zB_x-A_xB_z,\;A_xB_y-A_yB_x)",
                    steps=plain, plain=plain, result=f"A × B = {vec(r)}", meaning=meaning, vector=r)
    if i == 5:
        if ma == 0:
            return "A zero vector has no unit vector."
        u = a / ma
        squares = " + ".join(f"({num(x)})^2" for x in a)
        return dict(formula=r"\|\vec A\|=\sqrt{\sum A_i^2},\quad \hat u=\frac{\vec A}{\|\vec A\|}",
                    steps=[rf"\|\vec A\|=\sqrt{{{squares}}}={num(ma)}", rf"\hat u={bm(u)}"],
                    plain=[f"|A| = sqrt({squares}) = {num(ma)}", f"u = A / |A| = {vec(u)}"],
                    result=f"|A| = {num(ma)} and u = {vec(u)}",
                    meaning="The magnitude is the length of A. The unit vector keeps its direction with length 1.",
                    vector=u)
    if i == 6:
        if ma == 0 or mb == 0:
            return "The angle is undefined for a zero vector."
        cos = float(np.clip(dot / (ma * mb), -1, 1))
        deg = float(np.degrees(np.arccos(cos)))
        kind = "a right angle" if np.isclose(deg, 90) else "an acute angle" if deg < 90 else "an obtuse or straight angle"
        return dict(formula=r"\cos\theta=\frac{\vec A\cdot\vec B}{\|\vec A\|\,\|\vec B\|}",
                    steps=[rf"\cos\theta=\frac{{{num(dot)}}}{{({num(ma)})({num(mb)})}}={cos:.4f}",
                           rf"\theta=\arccos({cos:.4f})={deg:.2f}^\circ"],
                    plain=[f"cos(theta) = {num(dot)} / ({num(ma)} × {num(mb)}) = {cos:.4f}",
                           f"theta = arccos({cos:.4f}) = {deg:.2f}°"],
                    result=f"theta = {deg:.2f}°", meaning=f"A and B form {kind}.", vector=None)
    if mb == 0:
        return "B cannot be a zero vector for projection."
    s = dot / mb ** 2
    r = s * b
    return dict(formula=r"\text{proj}_{\vec B}\vec A=\frac{\vec A\cdot\vec B}{\|\vec B\|^2}\vec B",
                steps=[rf"\frac{{{num(dot)}}}{{{num(mb ** 2)}}}={num(s)}", rf"{num(s)}\,{bm(b)}={bm(r)}"],
                plain=[f"scale = {num(dot)} / {num(mb ** 2)} = {num(s)}", f"projection = {num(s)} × {vec(b)} = {vec(r)}"],
                result=f"proj_B A = {vec(r)}",
                meaning="This is the part of A that lies along the line of B (the shadow of A on B).", vector=r)


def vector_plots(items):
    is3d = len(items[0][1]) == 3
    lim = max(3, max(np.abs(v).max() for _, v, _ in items)) * 1.25
    fig = go.Figure()
    mfig = plt.figure(figsize=(6, 4.5))
    max_ = mfig.add_subplot(111, projection="3d" if is3d else None)
    for name, v, color in items:
        xyz = [[0, float(c)] for c in v]
        label = f"{name} {vec(v)}"
        common = dict(name=label, mode="lines+markers+text", text=["", vec(v)],
                      textposition="top center", line=dict(color=color, width=6 if is3d else 3))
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
        axis = dict(range=[-lim, lim])
        fig.update_layout(scene=dict(xaxis=dict(title="X", **axis), yaxis=dict(title="Y", **axis),
                                     zaxis=dict(title="Z", **axis), aspectmode="cube"))
    else:
        max_.set_aspect("equal")
        max_.grid(alpha=.4)
        fig.update_xaxes(title="X", range=[-lim, lim], zeroline=True, zerolinecolor="#8C735E")
        fig.update_yaxes(title="Y", range=[-lim, lim], zeroline=True, zerolinecolor="#8C735E", scaleanchor="x")
    max_.legend()
    fig.update_layout(height=500, paper_bgcolor=BG, plot_bgcolor=BG, font_color=DARK,
                      legend=dict(orientation="h"), margin=dict(l=0, r=0, t=20, b=0))
    return fig, fig_bytes(mfig)


# ---------------------------------------------------------------- IMAGE LOGIC
def demo_image():
    if os.path.exists("assets/demo.png"):
        return Image.open("assets/demo.png")
    img = Image.new("RGB", (360, 300), "#F2EBE1")
    d = ImageDraw.Draw(img)
    d.rectangle((90, 130, 270, 260), fill=TAN)
    d.polygon([(70, 130), (180, 40), (290, 130)], fill=BROWN)
    d.rectangle((160, 190, 200, 260), fill=DARK)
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


# ---------------------------------------------------------------- PERMANENT LEFT NAVIGATION
logo = data_uri(["assets/logo.png", "logo.png"])
PAGES = [
    "◈ Overview & Team",
    "↗ Vector Calculator",
    "◩ Matrix & Image",
    "λ Determinant & Eigen",
]
if "active_page" not in st.session_state:
    st.session_state.active_page = PAGES[0]

nav_col, main_col = st.columns([1, 3.6], gap="large")

with nav_col:
    st.markdown(
        f'<div style="background:#F2EBE1; border:1.5px solid #2C1E16; border-radius:20px; '
        f'padding:1.2rem 1rem; text-align:center; margin-bottom:1rem; box-shadow:3px 3px 0px #2C1E16;">'
        f'<img src="{logo}" style="width:60px; height:60px; border-radius:14px; margin-bottom:0.4rem;">'
        f'<h3 style="margin:0; font-weight:700;">LINALAB</h3>'
        f'<p style="font-size:0.78rem; opacity:0.85; margin:0.2rem 0 0; font-weight:500;">Group 9 · IE Class 3</p>'
        f'</div>',
        unsafe_allow_html=True,
    )
    for p in PAGES:
        is_active = st.session_state.active_page == p
        label = f"●  {p}" if is_active else p
        if st.button(
            label,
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
        f'<div class="hero reveal visible"><img src="{logo}"><p class="eyebrow">Industrial Engineering · Class 3 · Group 9</p>'
        '<h1>LINALAB Studio</h1><p style="font-weight:500; opacity:0.85;">Interactive Linear Algebra Playground</p></div>',
        unsafe_allow_html=True,
    )

    # PAGE 1: OVERVIEW & TEAM (Selin kiri, Damar tengah, Kelia kanan)
    if page == PAGES[0]:
        st.markdown("### Meet Group 9")
        st.write("President University · Industrial Engineering (Batch 2025)")

        team = [
            ("Selin Anjelia Tambunan", "Class 3 · IE", "Group 9", "004202500077", "Selin"),
            ("Damar Aji Laksono", "Class 3 · IE", "Group 9", "004202500149", "Damar"),
            ("Kelia Maura Simanjuntak", "Class 3 · IE", "Group 9", "004202500050", "Kelia"),
        ]
        cols = st.columns(3, gap="medium")
        for col, (name, cls, grp, sid, f) in zip(cols, team):
            photo = data_uri([f"assets/{f}.jpeg", f"assets/{f.lower()}.jpg", f"{f}.jpeg", f"{f.lower()}.jpg"])
            with col:
                st.markdown(
                    f'<div class="card" style="margin-bottom:1.8rem;">'
                    f'<img src="{photo}" style="width:150px; height:150px; object-fit:cover; border-radius:20px; margin-bottom:0.9rem;">'
                    f'<h4 class="team-name">{name}</h4>'
                    f'<div class="team-meta">'
                    f'<div><span>Class</span><strong>{cls}</strong></div>'
                    f'<div><span>Group</span><strong>{grp}</strong></div>'
                    f'<div><span>SID</span><strong>{sid}</strong></div>'
                    f'</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

        st.markdown("### ◈ Project Overview")
        st.caption("Click any box below to expand what LINALAB can do.")

        with st.expander("↗ Vector Calculator — 2D & 3D Operations", expanded=True):
            st.markdown("""
            **8 Complete Operations:** Addition, Subtraction, Scalar Multiplication, Dot Product, Cross Product (3D), Magnitude & Unit Vector, Angle Between Vectors, and Vector Projection.
            - Shows **formula, step-by-step LaTeX calculation, and plain-English interpretation**.
            - Interactive **Plotly 2D/3D graph** with coordinates & legend.
            - One-click **PDF report export**.
            """)

        with st.expander("◩ Matrix & Image Transform — 3×3 Homogeneous"):
            st.markdown("""
            **Visual Geometric Playground:** Upload any PNG/JPG or use the built-in house demo image.
            - Includes **Rotation, Scaling, Shear, Reflection (X, Y, y=x), Translation, and Custom 3×3 Matrix**.
            - Preserves aspect ratio (`thumbnail`), warns on **singular matrices (`det = 0`)**.
            - Displays **corner coordinate table**, coordinate-plane plot, PNG download & **PDF report**.
            """)

        with st.expander("λ Determinant, Inverse & Eigen Suite"):
            st.markdown("""
            **Extra LINALAB Exclusive Module** for **2×2 and 3×3** matrices:
            - **Determinant** with step-by-step / Sarrus breakdown.
            - **Trace, Rank, Transpose, and Inverse** (with singular-matrix protection).
            - Real & complex **Eigenvalues ($\\lambda$) and Eigenvectors ($v$)**.
            """)

    # PAGE 2: VECTOR CALCULATOR
    elif page == PAGES[1]:
        left, right = st.columns([1, 1.4], gap="large")
        with left:
            st.markdown("### Vector input")
            dim = st.radio("Dimension", ["2D", "3D"], horizontal=True)
            op = st.selectbox("Operation", OPS)
            k = st.number_input("Scalar (k)", value=2.0, step=0.5) if op == OPS[2] else 1.0
            vectors = []
            for name, defaults in (("A", (3.0, 4.0, 2.0)), ("B", (1.0, -2.0, 5.0))):
                st.markdown(f"**Vector {name}**")
                n = int(dim[0])
                vectors.append(np.array([
                    c.number_input(f"{name}{x}", value=d, step=0.5, key=f"{name}{x}")
                    for c, x, d in zip(st.columns(n), "xyz", defaults)
                ]))
        a, b = vectors
        with right:
            sol = solve(op, a, b, k)
            items = [("A", a, BROWN), ("B", b, TAN)]
            if isinstance(sol, str):
                st.warning(sol)
            else:
                result_box(sol["result"])
                st.markdown("**Formula**")
                st.latex(sol["formula"])
                st.markdown("**Step-by-step calculation**")
                for step in sol["steps"]:
                    st.latex(step)
                st.info(f"**Interpretation:** {sol['meaning']}")
                if sol["vector"] is not None:
                    items.append(("Result", sol["vector"], DARK))
            plot, png = vector_plots(items)
            st.plotly_chart(plot, theme=None)
            if not isinstance(sol, str):
                lines = [f"Operation: {op}", f"A = {vec(a)}", f"B = {vec(b)}"]
                if op == OPS[2]:
                    lines.append(f"k = {num(k)}")
                lines += ["<b>Calculation</b>", *sol["plain"], f"<b>Result: {sol['result']}</b>",
                          f"Interpretation: {sol['meaning']}"]
                st.download_button(
                    "↓ Download PDF report",
                    make_pdf("Vector Operation Report", lines, [png]),
                    "linalab_vector.pdf",
                    "application/pdf",
                )

    # PAGE 3: MATRIX & IMAGE TRANSFORM
    elif page == PAGES[2]:
        left, right = st.columns([1, 1.4], gap="large")
        with left:
            st.markdown("### Transformation")
            uploaded = st.file_uploader("Upload PNG / JPG (or use the built-in demo image)", type=["png", "jpg", "jpeg"])
            preset = st.selectbox("Type", [
                "Rotation", "Scaling", "Shear",
                "Reflection (X-axis)", "Reflection (Y-axis)", "Reflection (y = x)",
                "Translation", "Custom 3×3 matrix",
            ])
            M = np.eye(3)
            if preset == "Rotation":
                r = np.radians(st.slider("Angle (°), counter-clockwise", -180, 180, 45))
                M[:2, :2] = [[np.cos(r), -np.sin(r)], [np.sin(r), np.cos(r)]]
            elif preset == "Scaling":
                M[0, 0] = st.slider("Scale X", 0.2, 3.0, 1.5, 0.1)
                M[1, 1] = st.slider("Scale Y", 0.2, 3.0, 0.8, 0.1)
            elif preset == "Shear":
                M[0, 1] = st.slider("Shear X", -2.0, 2.0, 0.6, 0.1)
                M[1, 0] = st.slider("Shear Y", -2.0, 2.0, 0.0, 0.1)
            elif preset == "Reflection (X-axis)":
                M[1, 1] = -1
            elif preset == "Reflection (Y-axis)":
                M[0, 0] = -1
            elif preset == "Reflection (y = x)":
                M[:2, :2] = [[0, 1], [1, 0]]
            elif preset == "Translation":
                M[0, 2] = st.slider("Shift X (px)", -150, 150, 50, 5)
                M[1, 2] = st.slider("Shift Y (px)", -150, 150, 30, 5)
            else:
                cols = st.columns(3)
                for row, col, label, default in [
                    (0, 0, "a11", 1.0), (0, 1, "a12", 0.3), (0, 2, "tx", 0.0),
                    (1, 0, "a21", 0.0), (1, 1, "a22", 1.0), (1, 2, "ty", 0.0),
                ]:
                    M[row, col] = cols[col].number_input(label, value=default, step=5.0 if col == 2 else 0.2, key=f"t_{label}")
            st.latex("T = " + bm(M))
            det = float(np.linalg.det(M[:2, :2]))
            st.info(f"Area scale factor |det| = {num(abs(det))}" + (" (orientation is flipped)" if det < 0 else ""))

        with right:
            img = (Image.open(uploaded) if uploaded else demo_image()).convert("RGB")
            img.thumbnail((360, 360))
            w, h = img.size
            corners = np.array([[-w / 2, w / 2, w / 2, -w / 2], [h / 2, h / 2, -h / 2, -h / 2], [1, 1, 1, 1]])
            moved = M @ corners
            singular = abs(det) < 1e-9
            out = None
            if singular:
                st.warning("det = 0: the image collapses into a line or point, so no output image is drawn.")
                st.image(img, caption="Original")
            else:
                out = warp(img, M)
                if out is None:
                    st.warning("Transformation matrix is singular.")
                    st.image(img, caption="Original")
                else:
                    c1, c2 = st.columns(2)
                    c1.image(img, caption="Original", use_container_width=True)
                    c2.image(out, caption=f"Transformed: {preset}", use_container_width=True)
                    st.caption("Parts that move outside the original frame are cropped.")

            st.markdown("#### Corner coordinates (origin at image centre, px)")
            rows = [
                [n, vec(p), vec(q)]
                for n, p, q in zip(["Top left", "Top right", "Bottom right", "Bottom left"], corners[:2].T, moved[:2].T)
            ]
            st.dataframe(pd.DataFrame(rows, columns=["Corner", "Original", "Transformed"]), hide_index=True)

            plot = go.Figure()
            mfig, axm = plt.subplots(figsize=(6, 4.5))
            for name, pts, color, dash in [("Original", corners, TAN, "dash"), ("Transformed", moved, BROWN, "solid")]:
                x, y = [list(pts[j]) + [pts[j][0]] for j in (0, 1)]
                plot.add_trace(go.Scatter(x=x, y=y, name=name, fill="toself", mode="lines+markers",
                                          line=dict(color=color, dash=dash)))
                axm.plot(x, y, "--" if dash == "dash" else "-", color=color, label=name)
            plot.update_xaxes(title="X", zeroline=True, zerolinecolor="#8C735E")
            plot.update_yaxes(title="Y", zeroline=True, zerolinecolor="#8C735E", scaleanchor="x")
            plot.update_layout(height=420, paper_bgcolor=BG, plot_bgcolor=BG, font_color=DARK)
            st.plotly_chart(plot, theme=None)
            axm.set_aspect("equal")
            axm.grid(alpha=.4)
            axm.set_xlabel("X")
            axm.set_ylabel("Y")
            axm.legend()
            graph = fig_bytes(mfig)

            if out is not None:
                d1, d2 = st.columns(2)
                d1.download_button("↓ Download image (PNG)", png_bytes(out), "linalab_transformed.png", "image/png")
                lines = [f"Transformation: {preset}", "Homogeneous matrix T:", *[vec(row) for row in M], f"det = {num(det)}"]
                report = make_pdf(
                    "Image Transformation Report",
                    lines,
                    [png_bytes(img), png_bytes(out), graph],
                    [["Corner", "Original", "Transformed"], *rows],
                )
                d2.download_button("↓ Download PDF report", report, "linalab_transform.pdf", "application/pdf")

    # PAGE 4: DETERMINANT, INVERSE & EIGEN
    elif page == PAGES[3]:
        left, right = st.columns([1, 1.35], gap="large")
        with left:
            st.markdown("### Matrix input")
            n = int(st.radio("Size", ["2×2", "3×3"], horizontal=True)[0])
            defaults = [[4, 1], [2, 3]] if n == 2 else [[2, 1, 0], [1, 3, 1], [0, 1, 2]]
            A = np.zeros((n, n))
            for i in range(n):
                for j, col in enumerate(st.columns(n)):
                    A[i, j] = col.number_input(f"a{i+1}{j+1}", value=float(defaults[i][j]), step=1.0, key=f"m{n}_{i}{j}")
            st.latex("A = " + bm(A))
        with right:
            det = float(np.linalg.det(A))
            rank = int(np.linalg.matrix_rank(A))
            result_box(f"det(A) = {num(det)} | trace = {num(np.trace(A))} | rank = {rank}")
            with st.expander("Determinant steps", expanded=True):
                if n == 2:
                    st.latex(rf"\det A=({num(A[0,0])})({num(A[1,1])})-({num(A[0,1])})({num(A[1,0])})={num(det)}")
                else:
                    pos = sum(A[0, j] * A[1, (j + 1) % 3] * A[2, (j + 2) % 3] for j in range(3))
                    neg = sum(A[0, j] * A[1, (j - 1) % 3] * A[2, (j - 2) % 3] for j in range(3))
                    st.latex(rf"\det A=\text{{(Sarrus)}}=({num(pos)})-({num(neg)})={num(det)}")
            with st.expander("Transpose and inverse", expanded=True):
                st.latex("A^T = " + bm(A.T))
                if rank == n and abs(det) > 1e-9:
                    st.latex("A^{-1} = " + bm(np.linalg.inv(A)))
                else:
                    st.warning("The matrix is singular (or nearly singular), so it has no inverse.")
            with st.expander("Eigenvalues and eigenvectors", expanded=True):
                def fmt(z):
                    return num(z.real) if abs(z.imag) < 1e-9 else f"{z.real:.3f}{z.imag:+.3f}i"
                values, vectors_ = np.linalg.eig(A)
                for i, value in enumerate(values):
                    st.markdown(f"**λ{i+1}** = `{fmt(value)}`, **v{i+1}** = `[{', '.join(fmt(x) for x in vectors_[:, i])}]`")