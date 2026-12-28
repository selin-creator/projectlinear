import base64
import os
import struct
import wave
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
    page_title="LINALAB Studio | Interactive Linear Algebra",
    layout="wide",
    initial_sidebar_state="expanded",
)

GREEN = "#4F6F52"
ORANGE = "#C07F4C"
ESPRESSO = "#2C1E16"
GRID_COLOR = "#D5CBC0"
AXIS_COLOR = "#6E5D4F"
BG = "#FAF6F0"

LOGO_SVG = """
<svg width="84" height="84" viewBox="0 0 80 80" fill="none" xmlns="http://www.w3.org/2000/svg">
  <rect x="4" y="4" width="72" height="72" rx="18" fill="#FAF6F0" stroke="#4F6F52" stroke-width="2.5"/>
  <path d="M22 20H15V60H22" stroke="#2C1E16" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M58 20H65V60H58" stroke="#2C1E16" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
  <line x1="25" y1="53" x2="55" y2="53" stroke="#D5CBC0" stroke-width="2" stroke-linecap="round"/>
  <line x1="27" y1="55" x2="27" y2="25" stroke="#D5CBC0" stroke-width="2" stroke-linecap="round"/>
  <line x1="27" y1="53" x2="49" y2="29" stroke="#4F6F52" stroke-width="3.5" stroke-linecap="round"/>
  <path d="M41 29H49V37" stroke="#4F6F52" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
  <line x1="27" y1="53" x2="53" y2="43" stroke="#C07F4C" stroke-width="3" stroke-linecap="round"/>
  <path d="M47 40L53 43L49 48" stroke="#C07F4C" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="27" cy="53" r="3.5" fill="#2C1E16"/>
</svg>
"""

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Lora:ital,wght@0,500;0,600;0,700;1,500&family=Poppins:wght@500;600;700&display=swap');

:root {
    --bg: #FAF6F0;
    --surface: #FFFFFF;
    --surface-alt: #F2EBE1;
    --text: #2C1E16;
    --text-muted: #5A483C;
    --border: #D8CBB8;
    --accent: #4F6F52;
    --accent-soft: #EBF0EC;
    --accent-border: #BFD0C2;
    --warn-bg: #FBF1E6;
    --warn-border: #E8C9A6;
    --orange: #C07F4C;
    --shadow-solid: #2C1E16;
    --hero-grid: rgba(79, 111, 82, 0.09);
    --spot: rgba(79, 111, 82, 0.14);
}

@media (prefers-color-scheme: dark) {
    :root {
        --bg: #1A1411;
        --surface: #251D18;
        --surface-alt: #2F251F;
        --text: #FAF6F0;
        --text-muted: #D5C8BD;
        --border: #4A3B32;
        --accent: #8AB38E;
        --accent-soft: #263327;
        --accent-border: #4E6B51;
        --warn-bg: #36271A;
        --warn-border: #7A5434;
        --orange: #E09F6B;
        --shadow-solid: #0F0B09;
        --hero-grid: rgba(138, 179, 142, 0.12);
        --spot: rgba(138, 179, 142, 0.18);
    }
}

html { scroll-behavior: smooth; }
.stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
    background-color: var(--bg) !important;
    color: var(--text) !important;
    font-family: 'Inter', sans-serif !important;
}
[data-testid="stSidebar"] {
    background-color: var(--surface-alt) !important;
    border-right: 1.5px solid var(--border) !important;
}
#MainMenu, footer { visibility: hidden; }
.block-container { max-width: 1380px; padding-top: 1.6rem; padding-bottom: 4.5rem; }

p, label, li, span, div { color: var(--text); }
p, label, li { font-family: 'Inter', sans-serif; }
h1, h2, h3, h4 {
    font-family: 'Poppins', sans-serif !important;
    color: var(--text) !important;
    letter-spacing: -0.02em;
}

[data-baseweb="input"], [data-baseweb="base-input"] {
    background-color: var(--surface) !important;
    border-color: var(--border) !important;
    border-radius: 10px !important;
    transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
}
[data-baseweb="input"]:hover, [data-baseweb="input"]:focus-within {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px var(--spot) !important;
}
[data-baseweb="input"] input, input, textarea {
    color: var(--text) !important;
    background-color: var(--surface) !important;
    font-family: 'Inter', sans-serif !important;
}
[data-baseweb="select"] > div {
    border-radius: 12px !important;
    border: 1.5px solid var(--border) !important;
    background-color: var(--surface) !important;
    color: var(--text) !important;
    transition: border-color 0.2s ease, transform 0.16s ease, box-shadow 0.2s ease !important;
}
[data-baseweb="select"] > div:hover {
    border-color: var(--accent) !important;
    box-shadow: 0 6px 16px rgba(44, 30, 22, 0.08) !important;
    transform: translateY(-1px);
}
[data-baseweb="popover"] ul {
    background-color: var(--surface) !important;
    border: 1.5px solid var(--border) !important;
    border-radius: 12px !important;
    padding: 0.35rem !important;
    box-shadow: 0 12px 30px rgba(44, 30, 22, 0.14) !important;
}
[data-baseweb="popover"] li {
    border-radius: 8px !important;
    transition: background-color 0.15s ease, transform 0.15s ease !important;
}
[data-baseweb="popover"] li:hover {
    background-color: var(--accent-soft) !important;
    transform: translateX(3px);
}
[data-testid="stFileUploader"] section {
    background-color: var(--surface) !important;
    border: 1.5px dashed var(--accent) !important;
    border-radius: 14px !important;
    transition: background-color 0.2s ease, transform 0.16s ease !important;
}
[data-testid="stFileUploader"] section:hover {
    background-color: var(--accent-soft) !important;
    transform: translateY(-2px);
}
[data-testid="stSlider"] [role="slider"] {
    background-color: var(--accent) !important;
    border-color: var(--accent) !important;
}

#linalab-sticky-header {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    z-index: 9990;
    background: var(--surface);
    border-bottom: 1.5px solid var(--border);
    padding: 0.55rem 2rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
    transform: translateY(-110%);
    opacity: 0;
    transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.25s ease;
    box-shadow: 0 8px 24px rgba(44, 30, 22, 0.08);
    backdrop-filter: blur(10px);
}
#linalab-sticky-header.show {
    transform: translateY(0);
    opacity: 1;
}
#linalab-sticky-header .sh-brand {
    font-family: 'Lora', serif;
    font-weight: 700;
    font-size: 1.08rem;
    color: var(--text);
    letter-spacing: -0.01em;
}
#linalab-sticky-header .sh-meta {
    font-family: 'Poppins', sans-serif;
    font-size: 0.76rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--accent);
}

.hero {
    background-color: var(--surface-alt);
    background-image:
        radial-gradient(circle at 12% 18%, rgba(79, 111, 82, 0.08) 0%, transparent 45%),
        radial-gradient(circle at 88% 82%, rgba(192, 127, 76, 0.08) 0%, transparent 45%),
        linear-gradient(to right, var(--hero-grid) 1px, transparent 1px),
        linear-gradient(to bottom, var(--hero-grid) 1px, transparent 1px);
    background-size: 100% 100%, 100% 100%, 26px 26px, 26px 26px;
    border: 1.5px solid var(--border);
    border-radius: 24px;
    text-align: center;
    padding: 2.1rem 2rem 1.85rem;
    margin-bottom: 1.25rem;
    box-shadow: 0 12px 32px rgba(44, 30, 22, 0.05);
}
.hero-icon-wrap {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 0.45rem;
    filter: drop-shadow(0 6px 14px rgba(79, 111, 82, 0.14));
}
.hero h1 {
    font-family: 'Lora', serif !important;
    font-size: 3.35rem !important;
    font-weight: 700 !important;
    line-height: 1.12 !important;
    letter-spacing: -0.015em !important;
    margin: 0.15rem 0 0.35rem !important;
    color: var(--text) !important;
}
.hero .eyebrow {
    font-family: 'Poppins', sans-serif;
    text-transform: uppercase;
    letter-spacing: 0.15em;
    font-size: 0.74rem;
    color: var(--accent) !important;
    font-weight: 600;
    margin: 0;
}
.hero-subtitle {
    font-family: 'Inter', sans-serif;
    font-weight: 500;
    font-size: 1.02rem;
    opacity: 0.85;
    margin: 0;
}

.kpi-strip {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 0.7rem;
    margin: 0.2rem 0 1.1rem 0;
}
.kpi-card {
    background: var(--surface);
    border: 1.5px solid var(--border);
    border-top: 3.5px solid var(--accent);
    border-radius: 12px;
    padding: 0.7rem 0.9rem;
    text-align: center;
    transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
}
.kpi-card:hover {
    transform: translateY(-3px);
    box-shadow: 0 10px 22px rgba(44, 30, 22, 0.08);
    border-color: var(--accent);
}
.kpi-card .kpi-label {
    font-family: 'Poppins', sans-serif;
    font-size: 0.72rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.07em;
    color: var(--accent);
}
.kpi-card .kpi-value {
    font-family: 'Lora', serif;
    font-size: 1.32rem;
    font-weight: 700;
    color: var(--text);
    margin-top: 0.1rem;
}

.sage-info {
    background: var(--accent-soft);
    border: 1.5px solid var(--accent-border);
    border-left: 5px solid var(--accent);
    border-radius: 12px;
    padding: 0.9rem 1.15rem;
    margin: 0.35rem 0 1rem 0;
    font-family: 'Inter', sans-serif;
    font-size: 0.94rem;
    color: var(--text);
    line-height: 1.55;
}
.sage-warn {
    background: var(--warn-bg);
    border: 1.5px solid var(--warn-border);
    border-left: 5px solid var(--orange);
    border-radius: 12px;
    padding: 0.9rem 1.15rem;
    margin: 0.35rem 0 1rem 0;
    font-family: 'Inter', sans-serif;
    font-size: 0.94rem;
    color: var(--text);
    line-height: 1.55;
}

.result {
    background: var(--surface-alt);
    border: 1.5px solid var(--border);
    border-left: 5px solid var(--accent);
    border-radius: 14px;
    padding: 0.95rem 1.25rem;
    margin: 0.45rem 0 1rem 0;
    font-family: 'Poppins', sans-serif;
    font-size: 1.12rem;
    font-weight: 600;
    color: var(--text);
}

.step-label {
    font-family: 'Poppins', sans-serif;
    font-size: 0.8rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--accent) !important;
    margin: 0.95rem 0 0.25rem 0;
}

.step-note {
    background: var(--surface);
    border-left: 3.5px solid var(--orange);
    border-top: 1px solid var(--border);
    border-right: 1px solid var(--border);
    border-bottom: 1px solid var(--border);
    border-radius: 0 10px 10px 0;
    padding: 0.58rem 0.95rem;
    margin: -0.35rem 0 0.85rem 0;
    font-size: 0.88rem;
    color: var(--text-muted);
    line-height: 1.5;
}
.step-note strong { color: var(--text); }

.vec-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    font-family: 'Poppins', sans-serif;
    font-size: 0.94rem;
    font-weight: 600;
    color: var(--text);
    margin: 0.4rem 0 0.2rem 0;
}
.vec-dot {
    width: 11px;
    height: 11px;
    border-radius: 50%;
    display: inline-block;
}

.graph-guide {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 0.85rem 1rem;
    margin-top: 0.65rem;
    font-size: 0.84rem;
    color: var(--text-muted);
    line-height: 1.6;
}
.graph-guide strong { color: var(--text); }

[data-testid="stExpander"] {
    background: var(--surface) !important;
    border: 1.5px solid var(--text) !important;
    border-radius: 14px !important;
    box-shadow: 3px 3px 0px var(--shadow-solid) !important;
    margin-bottom: 0.95rem !important;
    transition: transform 0.16s ease, box-shadow 0.16s ease, border-color 0.16s ease !important;
    overflow: hidden;
}
[data-testid="stExpander"]:hover {
    transform: translate(-2px, -2px);
    box-shadow: 5px 5px 0px var(--accent) !important;
    border-color: var(--accent) !important;
}
[data-testid="stExpander"] summary {
    font-family: 'Poppins', sans-serif !important;
    font-weight: 600 !important;
    font-size: 1.02rem !important;
    color: var(--text) !important;
    padding: 0.85rem 1.25rem !important;
}

.card {
    position: relative;
    overflow: hidden;
    background: var(--surface);
    border: 1.5px solid var(--border);
    border-radius: 22px;
    padding: 1rem 1rem 1.25rem;
    text-align: center;
    box-shadow: 0 8px 24px rgba(44, 30, 22, 0.05);
    transform-style: preserve-3d;
    will-change: transform;
    transition: transform 0.18s ease-out, border-color 0.2s ease, box-shadow 0.2s ease;
}
.card::before {
    content: "";
    position: absolute;
    inset: 0;
    background: radial-gradient(360px circle at var(--mx, 50%) var(--my, 50%), var(--spot), transparent 60%);
    opacity: 0;
    transition: opacity 0.22s ease;
    pointer-events: none;
    z-index: 2;
}
.card:hover::before { opacity: 1; }
.card:hover {
    border-color: var(--accent);
    box-shadow: 0 18px 36px rgba(44, 30, 22, 0.12);
}
.team-photo-wrap {
    width: 100%;
    aspect-ratio: 4 / 5;
    max-height: 360px;
    margin: 0 auto 1rem auto;
    border-radius: 16px;
    overflow: hidden;
    border: 2px solid var(--border);
    background: var(--surface-alt);
    position: relative;
    z-index: 1;
}
.team-photo {
    width: 100% !important;
    height: 100% !important;
    object-fit: cover !important;
    object-position: center 15% !important;
    display: block !important;
}
.team-name {
    font-family: 'Lora', serif !important;
    font-weight: 700 !important;
    font-size: 1.18rem !important;
    line-height: 1.25 !important;
    margin: 0 0 0.85rem 0 !important;
    color: var(--text) !important;
    position: relative;
    z-index: 1;
}
.team-info-list {
    background: var(--surface-alt);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 0.68rem 0.95rem;
    text-align: left;
    font-family: 'Inter', sans-serif;
    font-size: 0.86rem;
    position: relative;
    z-index: 1;
}
.team-info-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0.36rem 0;
    border-bottom: 1px dashed var(--border);
}
.team-info-row:last-child {
    border-bottom: none;
    padding-bottom: 0.1rem;
}
.team-info-row .label {
    color: var(--accent) !important;
    font-family: 'Poppins', sans-serif;
    font-size: 0.76rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}
.team-info-row .value {
    color: var(--text) !important;
    font-weight: 600;
}

.footer-bar {
    margin-top: 2.8rem;
    padding-top: 1.2rem;
    border-top: 1.5px solid var(--border);
    font-size: 0.84rem;
    color: var(--text-muted);
}

.reveal {
    opacity: 0;
    transform: translateY(18px);
    transition: opacity 0.45s cubic-bezier(0.22, 1, 0.36, 1), transform 0.45s cubic-bezier(0.22, 1, 0.36, 1);
}
.reveal.visible {
    opacity: 1;
    transform: translateY(0);
}

.stButton button {
    font-family: 'Poppins', sans-serif !important;
    border-radius: 16px !important;
    padding: 0.85rem 1.35rem !important;
    min-height: 58px !important;
    font-weight: 600 !important;
    font-size: 1rem !important;
    letter-spacing: -0.01em !important;
    will-change: transform;
    transition: transform 0.14s ease-out, background 0.16s ease, box-shadow 0.16s ease, border-color 0.16s ease !important;
}
.stButton button p {
    font-size: 1rem !important;
    font-weight: 600 !important;
    margin: 0 !important;
}
.stButton button[kind="secondary"] {
    background: var(--surface) !important;
    border: 1.5px solid var(--border) !important;
    color: var(--text) !important;
}
.stButton button[kind="secondary"] p { color: var(--text) !important; }
.stButton button[kind="secondary"]:hover {
    border-color: var(--accent) !important;
    box-shadow: 0 8px 20px rgba(44, 30, 22, 0.08) !important;
}
.stButton button[kind="primary"] {
    background: var(--text) !important;
    border: 1.5px solid var(--text) !important;
    box-shadow: 0 4px 0px var(--accent) !important;
}
.stDownloadButton button {
    font-family: 'Poppins', sans-serif !important;
    background: var(--text) !important;
    border: 1.5px solid var(--text) !important;
    border-radius: 14px !important;
    padding: 0.78rem 1.35rem !important;
    font-weight: 600 !important;
    font-size: 0.96rem !important;
    box-shadow: 3px 3px 0px var(--accent) !important;
    transition: transform 0.14s ease-out, background 0.16s ease !important;
}
.stButton button[kind="primary"] p, .stDownloadButton button p { color: var(--bg) !important; }
.stButton button[kind="primary"]:hover, .stDownloadButton button:hover {
    background: var(--accent) !important;
    border-color: var(--accent) !important;
}

@media (pointer: fine) {
    #linalab-cursor-dot, #linalab-cursor-ring {
        position: fixed;
        top: 0;
        left: 0;
        pointer-events: none;
        z-index: 99999;
        border-radius: 50%;
        transform: translate(-50%, -50%);
    }
    #linalab-cursor-dot {
        width: 7px;
        height: 7px;
        background: var(--accent);
        transition: opacity 0.15s ease;
    }
    #linalab-cursor-ring {
        width: 30px;
        height: 30px;
        border: 1.8px solid var(--accent);
        opacity: 0.65;
        transition: width 0.18s ease, height 0.18s ease, opacity 0.18s ease, background-color 0.18s ease;
    }
    #linalab-cursor-ring.hovered {
        width: 46px;
        height: 46px;
        background-color: var(--spot);
        opacity: 0.9;
    }
}

#linalab-back-top {
    position: fixed;
    right: 26px;
    bottom: 26px;
    z-index: 9995;
    width: 46px;
    height: 46px;
    border-radius: 50%;
    border: 1.5px solid var(--accent);
    background: var(--text);
    color: var(--bg);
    font-size: 18px;
    font-weight: 700;
    cursor: pointer;
    opacity: 0;
    pointer-events: none;
    transform: translateY(10px);
    transition: opacity 0.2s ease, transform 0.2s ease, background 0.16s ease;
    box-shadow: 0 10px 24px rgba(0, 0, 0, 0.18);
}
#linalab-back-top.show {
    opacity: 1;
    pointer-events: auto;
    transform: translateY(0);
}
#linalab-back-top:hover {
    background: var(--accent);
    transform: translateY(-3px);
}
</style>
""", unsafe_allow_html=True)


# helpers
@st.cache_data(show_spinner=False)
def load_photo(paths, color="#E8DCCB"):
    for path in paths:
        if os.path.exists(path):
            with open(path, "rb") as f:
                ext = "png" if path.lower().endswith("png") else "jpeg"
                return f"data:image/{ext};base64,{base64.b64encode(f.read()).decode()}"
    img = Image.new("RGB", (300, 375), color)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((30, 30, 270, 345), radius=42, outline=GREEN, width=8, fill="#FAF6F0")
    d.ellipse((95, 95, 205, 205), fill=GREEN)
    d.rounded_rectangle((65, 225, 235, 315), radius=40, fill=ORANGE)
    return f"data:image/png;base64,{base64.b64encode(to_png(img)).decode()}"


@st.cache_data(show_spinner=False)
def make_deg_wav_b64():
    sr = 44100
    dur = 0.28
    n = int(sr * dur)
    buf = BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        frames = bytearray()
        phase = 0.0
        for i in range(n):
            t = i / sr
            freq = 42.0 + (155.0 - 42.0) * np.exp(-t * 22.0)
            phase += 2.0 * np.pi * freq / sr
            env = min(1.0, t / 0.004) * np.exp(-t * 14.0)
            sample = (np.sin(phase) * 0.85 + np.sin(phase * 1.5) * 0.25) * env
            val = int(max(-1.0, min(1.0, sample)) * 32767)
            frames += struct.pack("<h", val)
        wf.writeframes(frames)
    return base64.b64encode(buf.getvalue()).decode()


def to_png(img):
    buf = BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def fig_to_png(fig):
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    return buf.getvalue()


def fmt(x):
    return f"{round(float(x), 3) + 0:g}"


def fmt_vec(v):
    return "[" + ", ".join(fmt(x) for x in v) + "]"


def to_bmatrix(M):
    M = np.asarray(M)
    if M.ndim == 1:
        M = M.reshape(-1, 1)
    rows = r" \\ ".join(" & ".join(fmt(x) for x in row) for row in M)
    return r"\begin{bmatrix}" + rows + r"\end{bmatrix}"


def show_result(text):
    st.markdown(f'<div class="result reveal">{text}</div>', unsafe_allow_html=True)


def show_step(text):
    st.markdown(f'<div class="step-label">{text}</div>', unsafe_allow_html=True)


def show_note(text):
    st.markdown(f'<div class="step-note">{text}</div>', unsafe_allow_html=True)


def show_info(text):
    st.markdown(f'<div class="sage-info reveal">{text}</div>', unsafe_allow_html=True)


def show_warn(text):
    st.markdown(f'<div class="sage-warn reveal">{text}</div>', unsafe_allow_html=True)


def build_pdf(title, lines, images, table=None):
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


# vector math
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

PRESETS = {
    "Custom Input": None,
    "Orthogonal Check (90°)": ("2D", (3.0, 4.0, 0.0), (-4.0, 3.0, 0.0)),
    "Parallel Vectors": ("2D", (2.0, 1.0, 0.0), (4.0, 2.0, 0.0)),
    "3D Force Equilibrium": ("3D", (3.0, 2.0, 4.0), (-1.0, 4.0, 2.0)),
}


def compute_vector(op, a, b, k):
    i = OPS.index(op)
    axes = "xyz"[:len(a)]
    if i in (0, 1):
        s = "+" if i == 0 else "-"
        r = a + b if i == 0 else a - b
        steps = [
            (rf"\vec A = {to_bmatrix(a)}, \quad \vec B = {to_bmatrix(b)}",
             "Write both input vectors in column matrix form."),
            (rf"\vec r = {to_bmatrix(a)} {s} {to_bmatrix(b)} = \begin{{bmatrix}} " + r" \\ ".join(f"{fmt(x)} {s} ({fmt(y)})" for x, y in zip(a, b)) + rf" \end{{bmatrix}} = {to_bmatrix(r)}",
             " · ".join(f"<strong>r<sub>{c}</sub></strong> = {fmt(x)} {s} ({fmt(y)}) = <strong>{fmt(z)}</strong>" for c, x, y, z in zip(axes, a, b, r))),
        ]
        plain = [f"r_{c} = ({fmt(x)}) {s} ({fmt(y)}) = {fmt(z)}" for c, x, y, z in zip(axes, a, b, r)]
        meaning = (
            "Total displacement obtained by moving along A, then placing B at the tip of A."
            if i == 0
            else "The vector pointing directly from the tip of B to the tip of A."
        )
        return dict(formula=rf"\vec r = \vec A {s} \vec B", steps=steps, plain=plain,
                    result=f"A {s} B = {fmt_vec(r)}", meaning=meaning, vector=r)

    if i == 2:
        r = k * a
        steps = [
            (rf"k = {fmt(k)}, \quad \vec A = {to_bmatrix(a)}",
             "Write the scalar k and vector A in column form."),
            (rf"\vec r = {fmt(k)} \cdot {to_bmatrix(a)} = \begin{{bmatrix}} " + r" \\ ".join(f"{fmt(k)} \cdot ({fmt(x)})" for x in a) + rf" \end{{bmatrix}} = {to_bmatrix(r)}",
             " · ".join(f"<strong>r<sub>{c}</sub></strong> = {fmt(k)} × ({fmt(x)}) = <strong>{fmt(z)}</strong>" for c, x, z in zip(axes, a, r))),
        ]
        plain = [f"r_{c} = ({fmt(k)}) × ({fmt(x)}) = {fmt(z)}" for c, x, z in zip(axes, a, r)]
        way = "same direction" if k > 0 else "opposite direction" if k < 0 else "zero vector"
        return dict(formula=r"\vec r = k\vec A", steps=steps, plain=plain, result=f"kA = {fmt_vec(r)}",
                    meaning=f"Length scaled by {fmt(abs(k))} with {way}.", vector=r)

    dot = float(a @ b)
    terms = " + ".join(f"({fmt(x)})({fmt(y)})" for x, y in zip(a, b))
    products = " + ".join(f"({fmt(x * y)})" for x, y in zip(a, b))
    ma, mb = float(np.linalg.norm(a)), float(np.linalg.norm(b))

    if i == 3:
        meaning = (
            "Vectors are perpendicular (orthogonal, 90°)." if np.isclose(dot, 0)
            else "Angle between A and B is acute (< 90°)." if dot > 0
            else "Angle between A and B is obtuse (> 90°)."
        )
        steps = [
            (rf"\vec A \cdot \vec B = {to_bmatrix(a)} \cdot {to_bmatrix(b)} = {terms}",
             "Step 1: Pair each matching component of A and B for multiplication."),
            (rf"\vec A \cdot \vec B = {products} = {fmt(dot)}",
             "Step 2: Multiply each pair, then add all products together to get a single scalar."),
        ]
        return dict(formula=r"\vec A \cdot \vec B = \sum A_i B_i", steps=steps,
                    plain=[f"{terms} = {products} = {fmt(dot)}"], result=f"A · B = {fmt(dot)}",
                    meaning=meaning, vector=None)

    if i == 4:
        if len(a) == 2:
            return "Switch the dimension to 3D to compute and visualize the cross product."
        r = np.cross(a, b)
        cx_t1, cx_t2 = a[1]*b[2], a[2]*b[1]
        cy_t1, cy_t2 = a[2]*b[0], a[0]*b[2]
        cz_t1, cz_t2 = a[0]*b[1], a[1]*b[0]
        plain = [
            f"r_x = ({fmt(a[1])})({fmt(b[2])}) - ({fmt(a[2])})({fmt(b[1])}) = {fmt(cx_t1)} - {fmt(cx_t2)} = {fmt(r[0])}",
            f"r_y = ({fmt(a[2])})({fmt(b[0])}) - ({fmt(a[0])})({fmt(b[2])}) = {fmt(cy_t1)} - {fmt(cy_t2)} = {fmt(r[1])}",
            f"r_z = ({fmt(a[0])})({fmt(b[1])}) - ({fmt(a[1])})({fmt(b[0])}) = {fmt(cz_t1)} - {fmt(cz_t2)} = {fmt(r[2])}",
        ]
        steps = [
            (rf"\vec A \times \vec B = \begin{{bmatrix}} ({fmt(a[1])})({fmt(b[2])}) - ({fmt(a[2])})({fmt(b[1])}) \\ ({fmt(a[2])})({fmt(b[0])}) - ({fmt(a[0])})({fmt(b[2])}) \\ ({fmt(a[0])})({fmt(b[1])}) - ({fmt(a[1])})({fmt(b[0])}) \end{{bmatrix}}",
             "Step 1: Substitute A and B components into the 3D cross-product determinant formula."),
            (rf"= \begin{{bmatrix}} {fmt(cx_t1)} - ({fmt(cx_t2)}) \\ {fmt(cy_t1)} - ({fmt(cy_t2)}) \\ {fmt(cz_t1)} - ({fmt(cz_t2)}) \end{{bmatrix}} = {to_bmatrix(r)}",
             f"Step 2: Simplify each row — <strong>r<sub>x</sub> = {fmt(r[0])}</strong> · <strong>r<sub>y</sub> = {fmt(r[1])}</strong> · <strong>r<sub>z</sub> = {fmt(r[2])}</strong>."),
        ]
        meaning = f"Perpendicular to both A and B; its length ({fmt(np.linalg.norm(r))}) equals the span area between A and B."
        return dict(
            formula=r"\vec A \times \vec B = \begin{bmatrix} A_yB_z - A_zB_y \\ A_zB_x - A_xB_z \\ A_xB_y - A_yB_x \end{bmatrix}",
            steps=steps, plain=plain, result=f"A × B = {fmt_vec(r)}", meaning=meaning, vector=r,
        )

    if i == 5:
        if ma == 0:
            return "A zero vector has magnitude 0 and no defined unit vector."
        u = a / ma
        squares = " + ".join(f"({fmt(x)})^2" for x in a)
        sq_vals = " + ".join(f"{fmt(x ** 2)}" for x in a)
        sum_sq = float(np.sum(a ** 2))
        steps = [
            (rf"\|\vec A\| = \sqrt{{{squares}}} = \sqrt{{{sq_vals}}} = \sqrt{{{fmt(sum_sq)}}} = {fmt(ma)}",
             "Step 1 (Magnitude): Square each component, sum them, then take the square root."),
            (rf"\hat u = \frac{{1}}{{{fmt(ma)}}} {to_bmatrix(a)} = \begin{{bmatrix}} " + r" \\ ".join(rf"\frac{{{fmt(x)}}}{{{fmt(ma)}}}" for x in a) + rf" \end{{bmatrix}} = {to_bmatrix(u)}",
             f"Step 2 (Unit Vector): Divide each component of A by |A| = {fmt(ma)} so the resulting vector has length 1."),
        ]
        return dict(formula=r"\|\vec A\| = \sqrt{\sum A_i^2},\quad \hat u = \frac{\vec A}{\|\vec A\|}",
                    steps=steps,
                    plain=[f"|A| = sqrt({squares}) = sqrt({fmt(sum_sq)}) = {fmt(ma)}", f"u = A / |A| = {fmt_vec(u)}"],
                    result=f"|A| = {fmt(ma)}  |  u = {fmt_vec(u)}",
                    meaning="Magnitude measures vector length; unit vector preserves direction with length 1.",
                    vector=u)

    if i == 6:
        if ma == 0 or mb == 0:
            return "The angle is undefined when either vector is the zero vector."
        cos = float(np.clip(dot / (ma * mb), -1, 1))
        deg = float(np.degrees(np.arccos(cos)))
        kind = "a right angle (90°)" if np.isclose(deg, 90) else "an acute angle (< 90°)" if deg < 90 else "an obtuse angle (> 90°)"
        steps = [
            (rf"\vec A \cdot \vec B = {terms} = {fmt(dot)}",
             "Step 1: Compute the dot product of A and B."),
            (rf"\|\vec A\| = {fmt(ma)}, \quad \|\vec B\| = {fmt(mb)}",
             "Step 2: Compute the magnitude (length) of each vector."),
            (rf"\cos\theta = \frac{{{fmt(dot)}}}{{({fmt(ma)})({fmt(mb)})}} = \frac{{{fmt(dot)}}}{{{fmt(ma * mb)}}} = {cos:.4f}",
             "Step 3: Substitute into the cosine formula and simplify."),
            (rf"\theta = \arccos({cos:.4f}) = {deg:.2f}^\circ",
             "Step 4: Apply inverse cosine (arccos) to get the angle in degrees."),
        ]
        return dict(formula=r"\cos\theta = \frac{\vec A \cdot \vec B}{\|\vec A\|\,\|\vec B\|}",
                    steps=steps,
                    plain=[f"A·B = {fmt(dot)}", f"|A| = {fmt(ma)}, |B| = {fmt(mb)}",
                           f"cos(theta) = {cos:.4f}", f"theta = {deg:.2f}°"],
                    result=f"θ = {deg:.2f}°", meaning=f"Vectors A and B form {kind}.", vector=None)

    if mb == 0:
        return "Vector B cannot be the zero vector when computing a projection."
    s = dot / mb ** 2
    r = s * b
    steps = [
        (rf"\vec A \cdot \vec B = {terms} = {fmt(dot)}",
         "Step 1: Compute the dot product A · B."),
        (rf"\|\vec B\|^2 = " + " + ".join(f"({fmt(x)})^2" for x in b) + rf" = {fmt(mb ** 2)}",
         "Step 2: Compute the squared magnitude of vector B."),
        (rf"k = \frac{{\vec A \cdot \vec B}}{{\|\vec B\|^2}} = \frac{{{fmt(dot)}}}{{{fmt(mb ** 2)}}} = {fmt(s)}",
         "Step 3: Divide A · B by |B|² to find the projection scalar k."),
        (rf"\text{{proj}}_{{\vec B}}\vec A = {fmt(s)} \cdot {to_bmatrix(b)} = {to_bmatrix(r)}",
         f"Step 4: Multiply scalar k = {fmt(s)} by vector B."),
    ]
    return dict(formula=r"\text{proj}_{\vec B}\vec A = \frac{\vec A \cdot \vec B}{\|\vec B\|^2}\vec B",
                steps=steps,
                plain=[f"A·B = {fmt(dot)}", f"|B|^2 = {fmt(mb ** 2)}", f"k = {fmt(s)}", f"projection = {fmt_vec(r)}"],
                result=f"proj_B A = {fmt_vec(r)}",
                meaning="The orthogonal shadow of vector A lying along vector B.", vector=r)


def draw_arrow_3d(fig, start, end, color, name, width=6, show_legend=True):
    start = np.asarray(start, dtype=float)
    end = np.asarray(end, dtype=float)
    diff = end - start
    length = float(np.linalg.norm(diff))
    if length < 1e-9:
        return
    fig.add_trace(go.Scatter3d(
        x=[start[0], end[0]], y=[start[1], end[1]], z=[start[2], end[2]],
        mode="lines",
        name=name,
        showlegend=show_legend,
        line=dict(color=color, width=width),
        hovertemplate=f"<b>{name}</b><br>({end[0]:.2f}, {end[1]:.2f}, {end[2]:.2f})<extra></extra>",
    ))
    unit = diff / length
    cone_size = max(0.35, length * 0.14)
    fig.add_trace(go.Cone(
        x=[end[0]], y=[end[1]], z=[end[2]],
        u=[unit[0]], v=[unit[1]], w=[unit[2]],
        sizemode="absolute",
        sizeref=cone_size,
        anchor="tip",
        showscale=False,
        colorscale=[[0, color], [1, color]],
        name=name,
        showlegend=False,
        hoverinfo="skip",
    ))


def make_vector_plots(items, op_index=None, a=None, b=None):
    is3d = len(items[0][1]) == 3
    lim = max(5, max(np.abs(v).max() for _, v, _ in items)) * 1.4
    fig = go.Figure()
    mfig = plt.figure(figsize=(7, 5.2))
    max_ = mfig.add_subplot(111, projection="3d" if is3d else None)

    if is3d:
        if op_index in (0, 4) and a is not None and b is not None:
            o = np.zeros(3)
            ab = a + b
            fig.add_trace(go.Mesh3d(
                x=[o[0], a[0], ab[0], b[0]],
                y=[o[1], a[1], ab[1], b[1]],
                z=[o[2], a[2], ab[2], b[2]],
                i=[0, 0], j=[1, 2], k=[2, 3],
                color=ORANGE,
                opacity=0.22,
                name="Span Area (A, B)",
                showlegend=True,
                hoverinfo="skip",
            ))
            fig.add_trace(go.Scatter3d(
                x=[a[0], ab[0]], y=[a[1], ab[1]], z=[a[2], ab[2]],
                mode="lines",
                name="Translate B → tip of A",
                line=dict(color=ORANGE, width=3.5, dash="dash"),
            ))
            fig.add_trace(go.Scatter3d(
                x=[b[0], ab[0]], y=[b[1], ab[1]], z=[b[2], ab[2]],
                mode="lines",
                name="Translate A → tip of B",
                line=dict(color=GREEN, width=3.5, dash="dash"),
            ))

        for name, v, color in items:
            label = f"{name} = {fmt_vec(v)}"
            draw_arrow_3d(fig, [0, 0, 0], v, color, label, width=7, show_legend=True)
            fig.add_trace(go.Scatter3d(
                x=[float(v[0])], y=[float(v[1])], z=[float(v[2])],
                mode="text",
                text=[f"{name} {fmt_vec(v)}"],
                textposition="bottom center",
                textfont=dict(color=color, size=11, family="Poppins"),
                showlegend=False,
                hoverinfo="skip",
            ))
            max_.quiver(0, 0, 0, *v, color=color, label=label)

        max_.set_zlim(-lim, lim)
        max_.set_zlabel("Z")
        axis = dict(range=[-lim, lim], gridcolor=GRID_COLOR, zerolinecolor=AXIS_COLOR, showbackground=False)
        fig.update_layout(
            scene=dict(
                xaxis=dict(title="X", **axis),
                yaxis=dict(title="Y", **axis),
                zaxis=dict(title="Z", **axis),
                aspectmode="cube",
                camera=dict(eye=dict(x=1.45, y=1.35, z=1.15)),
            )
        )
    else:
        if op_index == 0 and a is not None and b is not None:
            ab = a + b
            fig.add_trace(go.Scatter(
                x=[0, a[0], ab[0], b[0], 0],
                y=[0, a[1], ab[1], b[1], 0],
                fill="toself",
                fillcolor="rgba(192, 127, 76, 0.18)",
                line=dict(color="rgba(0,0,0,0)"),
                name="Span Area (A, B)",
                hoverinfo="skip",
            ))
            fig.add_trace(go.Scatter(
                x=[a[0], ab[0]], y=[a[1], ab[1]], mode="lines",
                name="Translate B → tip of A",
                line=dict(color=ORANGE, width=2, dash="dash"),
            ))
            fig.add_trace(go.Scatter(
                x=[b[0], ab[0]], y=[b[1], ab[1]], mode="lines",
                name="Translate A → tip of B",
                line=dict(color=GREEN, width=2, dash="dash"),
            ))

        for name, v, color in items:
            xyz = [[0, float(c)] for c in v]
            label = f"{name} = {fmt_vec(v)}"
            try:
                fig.add_trace(go.Scatter(
                    x=xyz[0], y=xyz[1], name=label,
                    mode="lines+markers+text",
                    text=["", f"{name} {fmt_vec(v)}"],
                    textposition="bottom center",
                    textfont=dict(color=color, size=12, family="Poppins"),
                    marker=dict(size=[0, 14], symbol="arrow", angleref="previous"),
                    line=dict(color=color, width=3.5),
                ))
            except ValueError:
                fig.add_trace(go.Scatter(
                    x=xyz[0], y=xyz[1], name=label,
                    mode="lines+markers+text",
                    text=["", f"{name} {fmt_vec(v)}"],
                    textposition="bottom center",
                    textfont=dict(color=color, size=12, family="Poppins"),
                    marker=dict(size=[0, 10], symbol="circle"),
                    line=dict(color=color, width=3.5),
                ))
            max_.quiver(0, 0, *v, angles="xy", scale_units="xy", scale=1, color=color, label=label)

        max_.set_aspect("equal")
        max_.grid(color=GRID_COLOR, alpha=0.6)
        fig.update_xaxes(title="X", range=[-lim, lim], gridcolor=GRID_COLOR, zeroline=True,
                         zerolinecolor=AXIS_COLOR, zerolinewidth=1.8, fixedrange=False)
        fig.update_yaxes(title="Y", range=[-lim, lim], gridcolor=GRID_COLOR, zeroline=True,
                         zerolinecolor=AXIS_COLOR, zerolinewidth=1.8, scaleanchor="x", fixedrange=False)

    max_.set_xlim(-lim, lim)
    max_.set_ylim(-lim, lim)
    max_.set_xlabel("X")
    max_.set_ylabel("Y")
    max_.legend()

    fig.update_layout(
        height=540,
        paper_bgcolor=BG,
        plot_bgcolor="#FFFFFF",
        font_color=ESPRESSO,
        dragmode="orbit" if is3d else "pan",
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.12,
            xanchor="center",
            x=0.5,
            font=dict(size=11.5, family="Inter"),
        ),
        margin=dict(l=12, r=12, t=24, b=88),
    )
    return fig, fig_to_png(mfig)


# image helpers
def get_demo_img():
    if os.path.exists("assets/demo.png"):
        return Image.open("assets/demo.png")
    img = Image.new("RGB", (360, 300), "#F2EBE1")
    d = ImageDraw.Draw(img)
    d.rectangle((90, 130, 270, 260), fill=ORANGE)
    d.polygon([(70, 130), (180, 40), (290, 130)], fill=GREEN)
    d.rectangle((160, 190, 200, 260), fill=ESPRESSO)
    d.ellipse((295, 20, 340, 65), fill="#E3A857")
    return img


def apply_transform(img, M):
    w, h = img.size
    to_screen = np.array([[1, 0, w / 2], [0, -1, h / 2], [0, 0, 1]])
    mat = to_screen @ M @ np.linalg.inv(to_screen)
    if abs(np.linalg.det(mat)) < 1e-9:
        return None
    inv = np.linalg.inv(mat)
    return img.transform((w, h), Image.AFFINE, tuple(inv[:2].ravel()),
                         resample=Image.BICUBIC, fillcolor=(250, 246, 240))


# navigation
PAGES = [
    "01. Overview & Team",
    "02. Vector Operations",
    "03. Geometric Transforms",
]
if "active_page" not in st.session_state or st.session_state.active_page not in PAGES:
    st.session_state.active_page = PAGES[0]

with st.sidebar:
    st.markdown("### LINALAB Studio")
    st.caption("Group 9 · IE Class 3 · President University")
    st.markdown("---")
    nav_pos = st.radio(
        "Navigation Position",
        ["Top Bar", "Left Sidebar"],
        index=0,
        key="nav_pos",
    )
    st.markdown("---")
    if nav_pos == "Left Sidebar":
        for p in PAGES:
            is_active = st.session_state.active_page == p
            if st.button(
                p,
                key=f"side_nav_{p}",
                use_container_width=True,
                type="primary" if is_active else "secondary",
            ):
                st.session_state.active_page = p
                st.rerun()
        st.markdown("---")
    audio_on = st.toggle("Deep Click Sound", value=True, help="Click sound effect.")

# hero
st.markdown(
    f'<div class="hero reveal visible">'
    f'<div class="hero-icon-wrap">{LOGO_SVG}</div>'
    f'<p class="eyebrow">President University · Industrial Engineering (Batch 2025) · Class 3 · Group 9</p>'
    f'<h1>LINALAB Studio</h1>'
    f'<p class="hero-subtitle">Interactive Linear Algebra</p>'
    f'</div>',
    unsafe_allow_html=True,
)

if nav_pos == "Top Bar":
    nav_cols = st.columns(3, gap="medium")
    for col, p in zip(nav_cols, PAGES):
        is_active = st.session_state.active_page == p
        with col:
            if st.button(
                p,
                key=f"top_nav_{p}",
                use_container_width=True,
                type="primary" if is_active else "secondary",
            ):
                st.session_state.active_page = p
                st.rerun()

st.markdown("<div style='height:1.4rem;'></div>", unsafe_allow_html=True)
page = st.session_state.active_page

# page 1: overview & team
if page == PAGES[0]:
    st.markdown("### Meet Group 9")
    st.write("This project was developed by the following team members:")

    team = [
        ("Selin Anjelia Tambunan", "3 · IEN", "2025", "004202500077", "Selin"),
        ("Damar Aji Laksono", "3 · IEN", "2025", "004202500149", "Damar"),
        ("Kelia Maura Simanjuntak", "3 · IEN", "2025", "004202500050", "Kelia"),
    ]
    cols = st.columns(3, gap="medium")
    for col, (name, cls, batch, sid, fname) in zip(cols, team):
        photo = load_photo([f"assets/{fname}.jpeg", f"assets/{fname.lower()}.jpg", f"{fname}.jpeg", f"{fname.lower()}.jpg"])
        with col:
            st.markdown(
                f'<div class="card reveal" style="margin-bottom:1.6rem;">'
                f'<div class="team-photo-wrap"><img class="team-photo" src="{photo}"></div>'
                f'<h4 class="team-name">{name}</h4>'
                f'<div class="team-info-list">'
                f'<div class="team-info-row"><span class="label">Class</span><span class="value">{cls}</span></div>'
                f'<div class="team-info-row"><span class="label">Batch</span><span class="value">{batch}</span></div>'
                f'<div class="team-info-row"><span class="label">SID</span><span class="value">{sid}</span></div>'
                f'</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

    st.markdown("### Project Overview")
    st.caption("Click a module card below to expand its summary or jump straight into it.")

    with st.expander("02. Vector Operations & Visualization", expanded=True):
        st.markdown("""
        Includes all **8 required vector operations** with interactive **2D and 3D plotting**:
- **Addition, Subtraction, Scalar Multiplication, and Dot Product**
- **Cross Product (3D), Vector Magnitude & Unit Vector, Angle Between Two Vectors, and Vector Projection**
- Includes **Quick Examples presets**, live **`|A|`, `|B|`, and `θ` KPI cards**, **step-by-step calculations**, and **PDF export**.
        """)
        if st.button("Open 02. Vector Operations", key="goto_vec", type="primary"):
            st.session_state.active_page = PAGES[1]
            st.rerun()

    with st.expander("03. Geometric Transformations — 3×3 Homogeneous Matrices", expanded=True):
        st.markdown("""
        Upload any **PNG or JPG image** (or use the built-in house demo image) and explore all **5 required transformations**:
- **Rotation, Scaling, Reflection (X-axis, Y-axis, y = x), Shearing, and Translation**
- Shows the **original image, interactive parameters, transformation matrix `[T]`, step-by-step multiplication `[T] · [P] = [P']`, and transformed image**
- Includes **corner coordinate table, zoomable coordinate-plane view, PNG download, and PDF report export**.
        """)
        if st.button("Open 03. Geometric Transforms", key="goto_geo", type="primary"):
            st.session_state.active_page = PAGES[2]
            st.rerun()

# page 2: vector operations
elif page == PAGES[1]:
    left, right = st.columns([1.22, 1.25], gap="large")
    with left:
        st.markdown("### Vector Input")
        preset_choice = st.selectbox("Quick Examples", list(PRESETS.keys()))
        if preset_choice != "Custom Input" and st.session_state.get("last_preset") != preset_choice:
            p_dim, p_a, p_b = PRESETS[preset_choice]
            st.session_state["vec_dim"] = p_dim
            for idx, ax in enumerate("xyz"):
                st.session_state[f"A{ax}"] = p_a[idx]
                st.session_state[f"B{ax}"] = p_b[idx]
            st.session_state["last_preset"] = preset_choice
            st.rerun()

        dim = st.radio("Dimension", ["2D", "3D"], horizontal=True, key="vec_dim")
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
                c.number_input(f"{name}{x}", value=st.session_state.get(f"{name}{x}", d), step=0.5, key=f"{name}{x}")
                for c, x, d in zip(st.columns(n), "xyz", defaults)
            ]))
        a, b = vectors
        sol = compute_vector(op, a, b, k)
        items = [("A", a, GREEN), ("B", b, ORANGE)]
        if not isinstance(sol, str) and sol["vector"] is not None:
            items.append(("Result", sol["vector"], ESPRESSO))

        st.markdown("#### Coordinate Plane View")
        st.caption("Scroll to zoom in or out, drag to rotate (3D) or pan (2D).")
        plot, png = make_vector_plots(items, op_index=OPS.index(op), a=a, b=b)
        st.plotly_chart(
            plot, theme=None, use_container_width=True,
            config={"scrollZoom": True, "displaylogo": False, "modeBarButtonsToAdd": ["zoomIn2d", "zoomOut2d", "resetScale2d"]},
        )
        axis_note = " &nbsp;·&nbsp; <strong>Z-axis:</strong> Vertical depth axis (3D only)." if dim == "3D" else ""
        st.markdown(
            f'<div class="graph-guide reveal">'
            f'<strong>Graph Guide:</strong><br>'
            f'<span style="color:{GREEN}; font-weight:700;">Green (A)</span> &nbsp;|&nbsp; '
            f'<span style="color:{ORANGE}; font-weight:700;">Terracotta (B)</span> &nbsp;|&nbsp; '
            f'<span style="color:var(--text); font-weight:700;">Espresso (Result)</span><br>'
            f'<strong>X-axis:</strong> Horizontal line &nbsp;·&nbsp; <strong>Y-axis:</strong> Vertical line{axis_note}<br>'
            f'<strong>Span Area &amp; Tip-to-tail:</strong> Displayed on Addition and Cross Product (3D). Legend is placed below the plot.'
            f'</div>',
            unsafe_allow_html=True,
        )

    with right:
        ma, mb = float(np.linalg.norm(a)), float(np.linalg.norm(b))
        angle_str = f"{np.degrees(np.arccos(float(np.clip(float(a @ b) / (ma * mb), -1, 1)))):.1f}°" if ma > 0 and mb > 0 else "—"
        st.markdown(
            f'<div class="kpi-strip reveal">'
            f'<div class="kpi-card"><div class="kpi-label">|A| Length</div><div class="kpi-value">{fmt(ma)}</div></div>'
            f'<div class="kpi-card"><div class="kpi-label">|B| Length</div><div class="kpi-value">{fmt(mb)}</div></div>'
            f'<div class="kpi-card"><div class="kpi-label">Angle θ</div><div class="kpi-value">{angle_str}</div></div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        if isinstance(sol, str):
            show_warn(sol)
        else:
            show_step("1. Formula")
            st.latex(sol["formula"])

            show_step("2. Step-by-Step Calculation")
            for tex, note in sol["steps"]:
                st.latex(tex)
                show_note(note)

            show_step("3. Result")
            show_result(sol["result"])

            show_step("4. Interpretation")
            show_info(sol["meaning"])

            lines = [f"Operation: {op}", f"A = {fmt_vec(a)}", f"B = {fmt_vec(b)}"]
            if op == OPS[2]:
                lines.append(f"k = {fmt(k)}")
            lines += ["<b>Calculation</b>", *sol["plain"], f"<b>Result: {sol['result']}</b>",
                      f"Interpretation: {sol['meaning']}"]
            st.download_button(
                "↓ Download PDF Report",
                build_pdf("Vector Operation Report", lines, [png]),
                "linalab_vector_report.pdf",
                "application/pdf",
            )

# page 3: geometric transforms
elif page == PAGES[2]:
    left, right = st.columns([1.15, 1.3], gap="large")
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
            formula_tex = rf"S({fmt(sx)}, {fmt(sy)}) = \begin{{bmatrix}} s_x & 0 & 0 \\ 0 & s_y & 0 \\ 0 & 0 & 1 \end{{bmatrix}}"
            interp_text = f"Scales width by {fmt(sx)}× and height by {fmt(sy)}×."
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

        show_step("1. Formula")
        st.latex(formula_tex)

        show_step("2. Matrix & Determinant")
        st.latex("T = " + to_bmatrix(M))
        det = float(np.linalg.det(M[:2, :2]))
        st.latex(rf"\det(T_{{2\times2}}) = ({fmt(M[0,0])})({fmt(M[1,1])}) - ({fmt(M[0,1])})({fmt(M[1,0])}) = {fmt(det)}")

        show_step("3. Interpretation")
        show_info(f"{interp_text} Area scale = <strong>{fmt(abs(det))}×</strong>.")

        img = (Image.open(uploaded) if uploaded else get_demo_img()).convert("RGB")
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
        mfig, axm = plt.subplots(figsize=(7, 5.2))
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
            height=500, paper_bgcolor=BG, plot_bgcolor="#FFFFFF", font_color=ESPRESSO,
            dragmode="pan",
            legend=dict(orientation="h", yanchor="top", y=-0.12, xanchor="center", x=0.5),
            margin=dict(l=12, r=12, t=24, b=80),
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
        graph = fig_to_png(mfig)

    with right:
        singular = abs(det) < 1e-9
        out = None
        if singular:
            show_warn("det = 0: the image collapses into a line or point.")
            st.image(img, caption="Original Image")
        else:
            out = apply_transform(img, M)
            if out is None:
                show_warn("The transformation matrix is singular.")
                st.image(img, caption="Original Image")
            else:
                c1, c2 = st.columns(2)
                c1.image(img, caption="Original Image", use_container_width=True)
                c2.image(out, caption=f"Transformed: {preset}", use_container_width=True)

        st.markdown("#### Corner Coordinates (Origin at Centre, px)")
        corner_names = ["Top Left", "Top Right", "Bottom Right", "Bottom Left"]
        rows = [
            [n, fmt_vec(p), fmt_vec(q)]
            for n, p, q in zip(corner_names, corners[:2].T, moved[:2].T)
        ]
        st.dataframe(pd.DataFrame(rows, columns=["Corner", "Original [x, y]", "Transformed [x', y']"]), hide_index=True)

        with st.expander("Step-by-Step Corner Multiplication  [T] · [P] = [P']", expanded=False):
            for idx, cname in enumerate(corner_names):
                x, y = corners[0, idx], corners[1, idx]
                xp, yp = moved[0, idx], moved[1, idx]
                st.markdown(f"**{cname}**")
                st.latex(
                    to_bmatrix(M) + rf" \begin{{bmatrix}} {fmt(x)} \\ {fmt(y)} \\ 1 \end{{bmatrix}} = "
                    rf"\begin{{bmatrix}} {fmt(xp)} \\ {fmt(yp)} \\ 1 \end{{bmatrix}}"
                )
                show_note(
                    f"<strong>x′</strong> = ({fmt(M[0,0])})({fmt(x)}) + ({fmt(M[0,1])})({fmt(y)}) + ({fmt(M[0,2])})(1) = <strong>{fmt(xp)}</strong>"
                    f"<br><strong>y′</strong> = ({fmt(M[1,0])})({fmt(x)}) + ({fmt(M[1,1])})({fmt(y)}) + ({fmt(M[1,2])})(1) = <strong>{fmt(yp)}</strong>"
                )

        if out is not None:
            d1, d2 = st.columns(2)
            d1.download_button("↓ Download Image (PNG)", to_png(out), "linalab_transformed.png", "image/png")
            lines = [f"Transformation: {preset}", "Homogeneous Matrix T:", *[fmt_vec(row) for row in M], f"det = {fmt(det)}"]
            report = build_pdf(
                "Geometric Transformation Report",
                lines,
                [to_png(img), to_png(out), graph],
                [["Corner", "Original [x, y]", "Transformed [x', y']"], *rows],
            )
            d2.download_button("↓ Download PDF Report", report, "linalab_transform_report.pdf", "application/pdf")

# footer
st.markdown('<div class="footer-bar"></div>', unsafe_allow_html=True)
st.caption("LINALAB Studio · Group 9 · Industrial Engineering Class 3 · President University")

deg_wav_b64 = make_deg_wav_b64()

components.html(f"""
<script>
(function() {{
  const win = window.parent;
  const doc = win.document;
  win.__linalabAudioOn = {str(audio_on).lower()};
  const ACTIVE_PAGE = {repr(page)};
  const DEG_B64 = "{deg_wav_b64}";

  function ensureCtx() {{
    const AC = win.AudioContext || win.webkitAudioContext;
    if (!AC) return null;
    if (!win.__linalabCtx) {{
      win.__linalabCtx = new AC();
    }}
    if (win.__linalabCtx.state === 'suspended') {{
      win.__linalabCtx.resume().catch(() => {{}});
    }}
    return win.__linalabCtx;
  }}

  function decodeWav(ctx) {{
    if (win.__linalabBuf || win.__linalabDecoding) return;
    win.__linalabDecoding = true;
    const bin = win.atob(DEG_B64);
    const bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    ctx.decodeAudioData(bytes.buffer, (buf) => {{
      win.__linalabBuf = buf;
    }}, () => {{
      win.__linalabDecoding = false;
    }});
  }}

  function playClick() {{
    if (!win.__linalabAudioOn) return;
    const ctx = ensureCtx();
    if (!ctx) return;
    if (!win.__linalabBuf) {{
      decodeWav(ctx);
      try {{
        const now = ctx.currentTime;
        const osc = ctx.createOscillator();
        const g = ctx.createGain();
        osc.type = 'sine';
        osc.frequency.setValueAtTime(160, now);
        osc.frequency.exponentialRampToValueAtTime(45, now + 0.14);
        g.gain.setValueAtTime(0.001, now);
        g.gain.linearRampToValueAtTime(0.85, now + 0.005);
        g.gain.exponentialRampToValueAtTime(0.001, now + 0.22);
        osc.connect(g);
        g.connect(ctx.destination);
        osc.start(now);
        osc.stop(now + 0.23);
      }} catch (e) {{}}
      return;
    }}
    try {{
      const src = ctx.createBufferSource();
      src.buffer = win.__linalabBuf;
      const g = ctx.createGain();
      g.gain.value = 1.0;
      src.connect(g);
      g.connect(ctx.destination);
      src.start(0);
    }} catch (e) {{}}
  }}

  if (!win.__linalabSoundBound) {{
    win.__linalabSoundBound = true;
    const trigger = (e) => {{
      const t = e.target;
      if (!t || !t.closest) return;
      const hit = t.closest(
        'button, summary, details, input, select, label, a, ' +
        '[role="button"], [role="radio"], [role="option"], [role="listbox"], [role="combobox"], ' +
        '[data-testid="stExpander"], [data-testid="stRadio"], [data-testid="stSelectbox"], ' +
        '[data-baseweb="select"], [data-baseweb="radio"], [data-baseweb="popover"], li'
      );
      if (hit) playClick();
    }};
    doc.addEventListener('pointerdown', trigger, true);
    doc.addEventListener('click', trigger, true);
    doc.addEventListener('keydown', (e) => {{
      if (e.key === 'Enter' || e.key === ' ') playClick();
    }}, true);
  }}

  let sticky = doc.getElementById('linalab-sticky-header');
  if (!sticky) {{
    sticky = doc.createElement('div');
    sticky.id = 'linalab-sticky-header';
    sticky.innerHTML = '<span class="sh-brand">LINALAB Studio</span><span class="sh-meta" id="sh-page-meta"></span>';
    doc.body.appendChild(sticky);
  }}
  const shMeta = doc.getElementById('sh-page-meta');
  if (shMeta) shMeta.textContent = ACTIVE_PAGE;

  let btt = doc.getElementById('linalab-back-top');
  if (!btt) {{
    btt = doc.createElement('button');
    btt.id = 'linalab-back-top';
    btt.innerHTML = '&#8593;';
    btt.title = 'Back to Top';
    btt.addEventListener('click', () => {{
      playClick();
      const scroller = doc.querySelector('[data-testid="stAppViewContainer"]') || win;
      if (scroller.scrollTo) scroller.scrollTo({{ top: 0, behavior: 'smooth' }});
      win.scrollTo({{ top: 0, behavior: 'smooth' }});
    }});
    doc.body.appendChild(btt);
  }}

  function onScroll() {{
    const scroller = doc.querySelector('[data-testid="stAppViewContainer"]');
    const y = Math.max(win.scrollY || 0, scroller ? scroller.scrollTop : 0);
    if (y > 220) {{
      sticky.classList.add('show');
      btt.classList.add('show');
    }} else {{
      sticky.classList.remove('show');
      btt.classList.remove('show');
    }}
  }}
  const appView = doc.querySelector('[data-testid="stAppViewContainer"]');
  if (appView && !appView.__linalabScrollBound) {{
    appView.__linalabScrollBound = true;
    appView.addEventListener('scroll', onScroll, {{ passive: true }});
  }}
  if (!win.__linalabScrollBound) {{
    win.__linalabScrollBound = true;
    win.addEventListener('scroll', onScroll, {{ passive: true }});
  }}
  onScroll();

  if (win.matchMedia('(pointer: fine)').matches) {{
    let dot = doc.getElementById('linalab-cursor-dot');
    let ring = doc.getElementById('linalab-cursor-ring');
    if (!dot) {{
      dot = doc.createElement('div');
      dot.id = 'linalab-cursor-dot';
      doc.body.appendChild(dot);
    }}
    if (!ring) {{
      ring = doc.createElement('div');
      ring.id = 'linalab-cursor-ring';
      doc.body.appendChild(ring);
    }}
    if (!win.__linalabCursorBound) {{
      win.__linalabCursorBound = true;
      let rx = 0, ry = 0, tx = 0, ty = 0;
      doc.addEventListener('mousemove', (e) => {{
        tx = e.clientX;
        ty = e.clientY;
        dot.style.left = tx + 'px';
        dot.style.top = ty + 'px';
        const isHover = !!e.target.closest('button, a, summary, .card, [data-baseweb="select"], .kpi-card');
        ring.classList.toggle('hovered', isHover);
      }}, {{ passive: true }});
      (function animateRing() {{
        rx += (tx - rx) * 0.18;
        ry += (ty - ry) * 0.18;
        ring.style.left = rx + 'px';
        ring.style.top = ry + 'px';
        win.requestAnimationFrame(animateRing);
      }})();
    }}
  }}

  const reveals = doc.querySelectorAll('.reveal');
  if ('IntersectionObserver' in win) {{
    const io = new IntersectionObserver((entries) => {{
      entries.forEach((entry) => {{
        if (entry.isIntersecting) {{
          entry.target.classList.add('visible');
          io.unobserve(entry.target);
        }}
      }});
    }}, {{ threshold: 0.08 }});
    reveals.forEach((el) => io.observe(el));
  }} else {{
    reveals.forEach((el) => el.classList.add('visible'));
  }}

  doc.querySelectorAll('.card').forEach((card) => {{
    if (card.__linalabTiltBound) return;
    card.__linalabTiltBound = true;
    card.addEventListener('mousemove', (e) => {{
      const r = card.getBoundingClientRect();
      const x = e.clientX - r.left;
      const y = e.clientY - r.top;
      card.style.setProperty('--mx', x + 'px');
      card.style.setProperty('--my', y + 'px');
      const rx = ((y / r.height) - 0.5) * -7;
      const ry = ((x / r.width) - 0.5) * 7;
      card.style.transform = `perspective(700px) rotateX(${{rx}}deg) rotateY(${{ry}}deg) translateY(-4px)`;
    }});
    card.addEventListener('mouseleave', () => {{
      card.style.transform = '';
    }});
  }});

  doc.querySelectorAll('.stButton button, .stDownloadButton button').forEach((btn) => {{
    if (btn.__linalabMagBound) return;
    btn.__linalabMagBound = true;
    btn.addEventListener('mousemove', (e) => {{
      const r = btn.getBoundingClientRect();
      const dx = (e.clientX - (r.left + r.width / 2)) * 0.14;
      const dy = (e.clientY - (r.top + r.height / 2)) * 0.18;
      btn.style.transform = `translate(${{dx}}px, ${{dy}}px)`;
    }});
    btn.addEventListener('mouseleave', () => {{
      btn.style.transform = '';
    }});
  }});
}})();
</script>
""", height=0, width=0)