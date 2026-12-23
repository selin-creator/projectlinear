import streamlit as st
from pathlib import Path
import base64
import numpy as np
import matplotlib.pyplot as plt

# ==========================================
# PAGE CONFIGURATION
# ==========================================
st.set_page_config(
    page_title="Group 9 • Linear Algebra Studio",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).parent

def find_photo(exact_names, folder_hint=""):
    """Cari foto sesuai nama file asli di LINALAB."""
    for name in exact_names:
        p = BASE_DIR / name
        if p.exists() and p.is_file():
            return p
    if folder_hint:
        sub = BASE_DIR / folder_hint
        if sub.exists() and sub.is_dir():
            for f in sub.iterdir():
                if f.is_file() and f.suffix.lower() in [".jpg", ".jpeg", ".png", ".webp"]:
                    return f
    return None

def img_to_base64_tag(path: Path, alt: str, pos: str) -> str:
    ext = path.suffix.lower().replace(".", "")
    if ext == "jpg":
        ext = "jpeg"
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode()
    return f'<img src="data:image/{ext};base64,{b64}" alt="{alt}" style="object-position: {pos};">'

# ==========================================
# WARM CREAM / EARTH-TONE THEME
# ==========================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
}

.stApp {
    background: linear-gradient(160deg, #faf7f2 0%, #f3ece2 50%, #efe6d8 100%);
    color: #2c241e;
}

[data-testid="stSidebar"] {
    background-color: #ffffff;
    border-right: 1px solid #e5dcd0;
}

[data-testid="stSidebar"] * {
    color: #3a3028 !important;
}

/* Hero Banner */
.hero-box {
    background: rgba(255, 255, 255, 0.88);
    backdrop-filter: blur(10px);
    border: 1px solid #e6ddd0;
    border-radius: 28px;
    padding: 36px 28px;
    text-align: center;
    margin-bottom: 30px;
    box-shadow: 0 10px 30px rgba(74, 58, 42, 0.06);
}

.hero-pill {
    display: inline-block;
    background: #ede4d6;
    color: #6b533e;
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    padding: 6px 16px;
    border-radius: 999px;
    margin-bottom: 14px;
}

.hero-title {
    font-size: 2.75rem;
    font-weight: 800;
    color: #2b2118;
    margin: 0 0 8px 0;
    letter-spacing: -0.03em;
}

.hero-sub {
    font-size: 1.02rem;
    color: #786656;
    max-width: 640px;
    margin: 0 auto;
    line-height: 1.55;
}

/* Team Cards */
.team-card {
    border-radius: 26px;
    padding: 20px 20px 26px 20px;
    text-align: center;
    transition: all 0.28s cubic-bezier(0.22, 1, 0.36, 1);
    box-shadow: 0 8px 24px rgba(58, 44, 32, 0.06);
    border: 1.5px solid rgba(255, 255, 255, 0.9);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    height: 100%;
    min-height: 410px;
}

.team-card:hover {
    transform: translateY(-8px);
    box-shadow: 0 18px 36px rgba(58, 44, 32, 0.12);
}

.team-card img {
    width: 100%;
    aspect-ratio: 1 / 1;
    object-fit: cover;
    border-radius: 18px;
    margin-bottom: 16px;
    display: block;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.07);
    transition: transform 0.3s ease;
}

.team-card:hover img {
    transform: scale(1.03);
}

.member-name {
    font-size: 1.12rem;
    font-weight: 700;
    color: #2b2118;
    margin: 4px 0 10px 0;
    line-height: 1.3;
    min-height: 2.6em;
    display: flex;
    align-items: center;
    justify-content: center;
}

.id-badge {
    display: inline-block;
    padding: 6px 18px;
    border-radius: 999px;
    font-size: 0.84rem;
    font-weight: 600;
    background: rgba(255, 255, 255, 0.92);
    color: #5c4938;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
}

.missing-box {
    width: 100%;
    aspect-ratio: 1 / 1;
    border-radius: 18px;
    background: rgba(255, 255, 255, 0.72);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    color: #786656;
    font-size: 0.88rem;
    margin-bottom: 16px;
    padding: 16px;
    border: 2px dashed #c9bba8;
}

/* Feature Cards */
.feature-card {
    background: rgba(255, 255, 255, 0.88);
    border: 1px solid #e6ddd0;
    border-radius: 20px;
    padding: 18px 20px;
    height: 100%;
    min-height: 118px;
    box-shadow: 0 4px 14px rgba(58, 44, 32, 0.04);
    transition: transform 0.2s ease;
    margin-bottom: 12px;
}

.feature-card:hover {
    transform: translateY(-4px);
}

.feature-title {
    font-size: 0.98rem;
    font-weight: 700;
    color: #2b2118;
    margin-bottom: 6px;
}

.feature-desc {
    font-size: 0.85rem;
    color: #786656;
    line-height: 1.45;
}

.footer-note {
    text-align: center;
    color: #8c7a69;
    font-size: 0.86rem;
    margin-top: 2.5rem;
    padding-bottom: 1rem;
}

h1, h2, h3, h4, p, label, .stMarkdown {
    color: #2b2118;
}
</style>
""", unsafe_allow_html=True)

# ==========================================
# SIDEBAR NAVIGATION
# ==========================================
st.sidebar.markdown("## ✨ Linear Algebra Studio")
st.sidebar.caption("Group 9 • Class 3 IEN")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigation",
    [
        "🏠 Home & Team Profile",
        "➕ Vector Operations",
        "🔄 Geometric Transformations",
        "🧮 Matrix & Determinant Lab",
        "📐 Linear Independence",
        "📊 Linear Equations Solver"
    ]
)

st.sidebar.markdown("---")
st.sidebar.markdown("""
<div style="background:#f6f1ea;border:1px solid #e5dcd0;border-radius:16px;padding:14px;font-size:0.84rem;line-height:1.65;">
<b>Industrial Engineering</b><br>
President University<br>
Batch 2025 • Class 3<br><br>
<b>Team Members:</b><br>
• Damar Aji Laksono<br>
• Kelia Maura Simanjuntak<br>
• Selin Anjelia Tambunan
</div>
""", unsafe_allow_html=True)

# ==========================================
# PAGE 1: HOME & TEAM PROFILE
# ==========================================
if page == "🏠 Home & Team Profile":
    st.markdown("""
    <div class="hero-box">
        <span class="hero-pill">Group 9 • Class 3 IEN • Linear Algebra</span>
        <div class="hero-title">Meet Our Team</div>
        <div class="hero-sub">
            An interactive Linear Algebra studio for exploring vectors, matrix transformations, determinants, eigenvalues, linear independence, and systems of linear equations in ℝ².
        </div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3, gap="large")

    members = [
        {
            "col": col1,
            "name": "Damar Aji Laksono",
            "id": "004202500149",
            "files": ["Damar.jpeg", "damar.jpeg", "Damar.jpg", "image.webp"],
            "folder": "IMAGE 1",
            "bg": "#e7eee8",  # Soft sage cream
            "pos": "50% 58%"
        },
        {
            "col": col2,
            "name": "Kelia Maura Simanjuntak",
            "id": "004202500050",
            "files": ["kelia.jpg", "Kelia.jpg", "kelia.jpeg", "image(1).webp"],
            "folder": "IMAGE 2",
            "bg": "#f5ebe0",  # Warm beige
            "pos": "50% 25%"
        },
        {
            "col": col3,
            "name": "Selin Anjelia Tambunan",
            "id": "004202500077",
            "files": ["selin.jpg", "Selin.jpg", "selin.jpeg", "image(2).webp"],
            "folder": "IMAGE 3",
            "bg": "#ebe3dc",  # Soft taupe
            "pos": "50% 20%"
        }
    ]

    for m in members:
        with m["col"]:
            photo_path = find_photo(m["files"], m["folder"])
            if photo_path is not None:
                img_html = img_to_base64_tag(photo_path, m["name"], m["pos"])
            else:
                img_html = (
                    f'<div class="missing-box">'
                    f'<div><b>Photo not found</b><br>{m["files"][0]}</div>'
                    f'</div>'
                )

            st.markdown(f"""
            <div class="team-card" style="background-color: {m['bg']};">
                <div>{img_html}</div>
                <div>
                    <div class="member-name">{m['name']}</div>
                    <span class="id-badge">{m['id']}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("### Explore Interactive Modules")

    r1c1, r1c2, r1c3 = st.columns(3, gap="medium")
    with r1c1:
        st.markdown('<div class="feature-card"><div class="feature-title">➕ Vector Operations</div><div class="feature-desc">Addition, subtraction, dot product, magnitude, angle, projection, and live 2D plots.</div></div>', unsafe_allow_html=True)
    with r1c2:
        st.markdown('<div class="feature-card"><div class="feature-title">🔄 Geometric Transformations</div><div class="feature-desc">Visualize scaling, shear, rotation, and reflection matrices on a unit square.</div></div>', unsafe_allow_html=True)
    with r1c3:
        st.markdown('<div class="feature-card"><div class="feature-title">🧮 Matrix & Determinant Lab</div><div class="feature-desc">Compute determinant, trace, rank, transpose, inverse, and eigenvalues.</div></div>', unsafe_allow_html=True)

    r2c1, r2c2, r2c3 = st.columns(3, gap="medium")
    with r2c1:
        st.markdown('<div class="feature-card"><div class="feature-title">📐 Linear Independence</div><div class="feature-desc">Check whether two vectors form a basis and span all of ℝ².</div></div>', unsafe_allow_html=True)
    with r2c2:
        st.markdown('<div class="feature-card"><div class="feature-title">📊 Linear Equations Solver</div><div class="feature-desc">Solve 2×2 systems (Ax = b) and visualize the intersection of two lines.</div></div>', unsafe_allow_html=True)
    with r2c3:
        st.markdown('<div class="feature-card"><div class="feature-title">✨ Clean Earth-Tone UI</div><div class="feature-desc">Designed with soft cream, beige, sage, and taupe tones for comfortable viewing.</div></div>', unsafe_allow_html=True)

    st.markdown('<div class="footer-note">Group 9 • Class 3 IEN • President University • 2026</div>', unsafe_allow_html=True)

# ==========================================
# PAGE 2: VECTOR OPERATIONS
# ==========================================
elif page == "➕ Vector Operations":
    st.title("➕ Vector Operations & Visualization")
    st.write("Input two 2D vectors to calculate addition, subtraction, dot product, magnitude, angle, projection, and visualize them.")

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Vector A")
        ax = st.number_input("Ax", value=2.0, step=0.5)
        ay = st.number_input("Ay", value=3.0, step=0.5)
    with c2:
        st.subheader("Vector B")
        bx = st.number_input("Bx", value=1.0, step=0.5)
        by = st.number_input("By", value=-2.0, step=0.5)

    vA = np.array([ax, ay])
    vB = np.array([bx, by])
    vAdd = vA + vB
    vSub = vA - vB
    dot = float(np.dot(vA, vB))
    magA = float(np.linalg.norm(vA))
    magB = float(np.linalg.norm(vB))
    angle_deg = float(np.degrees(np.arccos(np.clip(dot / (magA * magB), -1.0, 1.0)))) if (magA > 0 and magB > 0) else 0.0
    proj = (dot / (magB ** 2)) * vB if magB > 0 else np.array([0.0, 0.0])

    r1, r2, r3, r4 = st.columns(4)
    r1.metric("A + B", f"({vAdd[0]:.2f}, {vAdd[1]:.2f})")
    r2.metric("A - B", f"({vSub[0]:.2f}, {vSub[1]:.2f})")
    r3.metric("Dot Product (A · B)", f"{dot:.2f}")
    r4.metric("Angle θ", f"{angle_deg:.2f}°")

    r5, r6, r7 = st.columns(3)
    r5.metric("Magnitude ||A||", f"{magA:.3f}")
    r6.metric("Magnitude ||B||", f"{magB:.3f}")
    r7.metric("Proj of A onto B", f"({proj[0]:.2f}, {proj[1]:.2f})")

    fig, ax_plot = plt.subplots(figsize=(6.5, 6.5))
    fig.patch.set_facecolor("#faf7f2")
    ax_plot.set_facecolor("#ffffff")
    ax_plot.quiver(0, 0, vA[0], vA[1], angles="xy", scale_units="xy", scale=1, color="#5c4938", label="Vector A")
    ax_plot.quiver(0, 0, vB[0], vB[1], angles="xy", scale_units="xy", scale=1, color="#9e7b66", label="Vector B")
    ax_plot.quiver(0, 0, vAdd[0], vAdd[1], angles="xy", scale_units="xy", scale=1, color="#5f7a61", label="A + B")
    ax_plot.quiver(0, 0, vSub[0], vSub[1], angles="xy", scale_units="xy", scale=1, color="#b08968", label="A - B")

    limit = max(abs(ax), abs(ay), abs(bx), abs(by), abs(vAdd[0]), abs(vAdd[1]), abs(vSub[0]), abs(vSub[1]), 4.0) + 1.0
    ax_plot.set_xlim(-limit, limit)
    ax_plot.set_ylim(-limit, limit)
    ax_plot.axhline(0, color="#9c8f82", linewidth=0.9)
    ax_plot.axvline(0, color="#9c8f82", linewidth=0.9)
    ax_plot.grid(True, linestyle="--", alpha=0.4, color="#cbbfb2")
    ax_plot.legend(loc="upper right")
    ax_plot.set_aspect("equal")
    ax_plot.set_title("2D Vectors in ℝ²", color="#2b2118")
    st.pyplot(fig)

# ==========================================
# PAGE 3: GEOMETRIC TRANSFORMATIONS
# ==========================================
elif page == "🔄 Geometric Transformations":
    st.title("🔄 2D Geometric Transformations")
    st.write("Apply a 2×2 transformation matrix to a unit square and observe how area and orientation change.")

    preset = st.selectbox(
        "Quick Preset:",
        ["Custom", "Identity", "Scaling (2×)", "Horizontal Shear", "Rotation 90° CCW", "Reflection across X-axis"]
    )
    presets = {
        "Identity": (1.0, 0.0, 0.0, 1.0),
        "Scaling (2×)": (2.0, 0.0, 0.0, 2.0),
        "Horizontal Shear": (1.0, 0.8, 0.0, 1.0),
        "Rotation 90° CCW": (0.0, -1.0, 1.0, 0.0),
        "Reflection across X-axis": (1.0, 0.0, 0.0, -1.0),
        "Custom": (1.5, 0.5, 0.0, 1.0)
    }
    da, db, dc, dd = presets[preset]

    m1, m2 = st.columns(2)
    with m1:
        a = st.number_input("a (row 1, col 1)", value=float(da), step=0.1)
        c = st.number_input("c (row 2, col 1)", value=float(dc), step=0.1)
    with m2:
        b = st.number_input("b (row 1, col 2)", value=float(db), step=0.1)
        d = st.number_input("d (row 2, col 2)", value=float(dd), step=0.1)

    M = np.array([[a, b], [c, d]])
    det = float(np.linalg.det(M))

    col_info1, col_info2 = st.columns(2)
    col_info1.metric("Determinant det(M)", f"{det:.3f}")
    col_info2.metric("Area Scaling Factor |det(M)|", f"{abs(det):.3f}×")

    if det < 0:
        st.warning("Negative determinant: the transformation **flips orientation**.")
    elif np.isclose(det, 0):
        st.error("Zero determinant: the 2D shape is **squished into a line or point**.")
    else:
        st.success("Positive determinant: orientation is **preserved**.")

    square = np.array([[0, 1, 1, 0, 0], [0, 0, 1, 1, 0]])
    transformed = M @ square

    fig, ax_plot = plt.subplots(figsize=(6.5, 6.5))
    fig.patch.set_facecolor("#faf7f2")
    ax_plot.set_facecolor("#ffffff")
    ax_plot.plot(square[0], square[1], linestyle="--", color="#a6998c", linewidth=1.8, label="Original Unit Square")
    ax_plot.fill(square[0], square[1], color="#ebe3dc", alpha=0.5)
    ax_plot.plot(transformed[0], transformed[1], color="#5c4938", linewidth=2.4, label="Transformed Shape")
    ax_plot.fill(transformed[0], transformed[1], color="#d4c3b3", alpha=0.65)

    limit = max(float(np.max(np.abs(transformed))), 2.5) + 0.8
    ax_plot.set_xlim(-limit, limit)
    ax_plot.set_ylim(-limit, limit)
    ax_plot.axhline(0, color="#9c8f82", linewidth=0.9)
    ax_plot.axvline(0, color="#9c8f82", linewidth=0.9)
    ax_plot.grid(True, linestyle="--", alpha=0.4, color="#cbbfb2")
    ax_plot.legend(loc="upper right")
    ax_plot.set_aspect("equal")
    ax_plot.set_title("Linear Transformation on Unit Square", color="#2b2118")
    st.pyplot(fig)

# ==========================================
# PAGE 4: MATRIX & DETERMINANT LAB
# ==========================================
elif page == "🧮 Matrix & Determinant Lab":
    st.title("🧮 Matrix & Determinant Lab (2×2)")
    st.write("Analyze a 2×2 matrix: determinant, trace, rank, transpose, inverse, and eigenvalues.")

    c1, c2 = st.columns(2)
    with c1:
        a = st.number_input("a₁₁", value=2.0, step=0.5)
        c = st.number_input("a₂₁", value=1.0, step=0.5)
    with c2:
        b = st.number_input("a₁₂", value=3.0, step=0.5)
        d = st.number_input("a₂₂", value=4.0, step=0.5)

    M = np.array([[a, b], [c, d]])
    det = float(np.linalg.det(M))
    trace = float(np.trace(M))
    rank = int(np.linalg.matrix_rank(M))

    m1, m2, m3 = st.columns(3)
    m1.metric("Determinant", f"{det:.3f}")
    m2.metric("Trace (a₁₁ + a₂₂)", f"{trace:.3f}")
    m3.metric("Rank", f"{rank}")

    col_left, col_right = st.columns(2)
    with col_left:
        st.markdown("**Original Matrix (M)**")
        st.write(M)
        st.markdown("**Transpose (Mᵀ)**")
        st.write(M.T)
    with col_right:
        st.markdown("**Inverse Matrix (M⁻¹)**")
        if not np.isclose(det, 0):
            st.write(np.round(np.linalg.inv(M), 4))
        else:
            st.error("Matrix is singular (det = 0), so no inverse exists.")
        eigvals, _ = np.linalg.eig(M)
        eig_text = ", ".join([f"{v.real:.4f}" if np.isclose(v.imag, 0) else f"{v.real:.4f} + {v.imag:.4f}i" for v in eigvals])
        st.markdown("**Eigenvalues (λ)**")
        st.code(eig_text)

# ==========================================
# PAGE 5: LINEAR INDEPENDENCE
# ==========================================
elif page == "📐 Linear Independence":
    st.title("📐 Linear Independence & Span Checker")
    st.write("Check whether two vectors v₁ and v₂ in ℝ² are linearly independent and span the entire plane.")

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Vector v₁")
        x1 = st.number_input("v₁x", value=1.0, step=0.5)
        y1 = st.number_input("v₁y", value=1.0, step=0.5)
    with c2:
        st.subheader("Vector v₂")
        x2 = st.number_input("v₂x", value=1.0, step=0.5)
        y2 = st.number_input("v₂y", value=-2.0, step=0.5)

    M = np.array([[x1, x2], [y1, y2]])
    det = float(np.linalg.det(M))
    st.metric("Determinant of [v₁ | v₂]", f"{det:.3f}")

    if not np.isclose(det, 0):
        st.success("✅ **Linearly Independent!** Since det ≠ 0, v₁ and v₂ form a **basis for ℝ²** and span the entire 2D plane.")
    else:
        st.warning("⚠️ **Linearly Dependent!** Since det = 0, one vector is a scalar multiple of the other.")

    fig, ax_plot = plt.subplots(figsize=(6, 6))
    fig.patch.set_facecolor("#faf7f2")
    ax_plot.set_facecolor("#ffffff")
    ax_plot.quiver(0, 0, x1, y1, angles="xy", scale_units="xy", scale=1, color="#5c4938", label="v₁")
    ax_plot.quiver(0, 0, x2, y2, angles="xy", scale_units="xy", scale=1, color="#5f7a61", label="v₂")

    limit = max(abs(x1), abs(y1), abs(x2), abs(y2), 3.0) + 1.0
    ax_plot.set_xlim(-limit, limit)
    ax_plot.set_ylim(-limit, limit)
    ax_plot.axhline(0, color="#9c8f82", linewidth=0.9)
    ax_plot.axvline(0, color="#9c8f82", linewidth=0.9)
    ax_plot.grid(True, linestyle="--", alpha=0.4, color="#cbbfb2")
    ax_plot.legend(loc="upper right")
    ax_plot.set_aspect("equal")
    ax_plot.set_title("Vector Direction & Span Check", color="#2b2118")
    st.pyplot(fig)

# ==========================================
# PAGE 6: LINEAR EQUATIONS SOLVER
# ==========================================
elif page == "📊 Linear Equations Solver":
    st.title("📊 System of Linear Equations (2×2)")
    st.write("Solve a system of two linear equations: a₁x + b₁y = c₁ and a₂x + b₂y = c₂.")

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Equation 1: a₁x + b₁y = c₁")
        a1 = st.number_input("a₁", value=2.0, step=0.5)
        b1 = st.number_input("b₁", value=1.0, step=0.5)
        r1 = st.number_input("c₁", value=5.0, step=0.5)
    with c2:
        st.subheader("Equation 2: a₂x + b₂y = c₂")
        a2 = st.number_input("a₂", value=1.0, step=0.5)
        b2 = st.number_input("b₂", value=-1.0, step=0.5)
        r2 = st.number_input("c₂", value=1.0, step=0.5)

    A = np.array([[a1, b1], [a2, b2]])
    b_vec = np.array([r1, r2])
    det = float(np.linalg.det(A))

    if not np.isclose(det, 0):
        sol = np.linalg.solve(A, b_vec)
        st.success(f"✅ **Unique Solution Found:** x = **{sol[0]:.3f}**, y = **{sol[1]:.3f}**")
        xs = np.linspace(sol[0] - 5, sol[0] + 5, 200)
    else:
        sol = None
        st.warning("⚠️ **No Unique Solution** (lines are parallel or identical since det = 0).")
        xs = np.linspace(-6, 6, 200)

    fig, ax_plot = plt.subplots(figsize=(6.5, 5.5))
    fig.patch.set_facecolor("#faf7f2")
    ax_plot.set_facecolor("#ffffff")

    if not np.isclose(b1, 0):
        y1_line = (r1 - a1 * xs) / b1
        ax_plot.plot(xs, y1_line, color="#5c4938", linewidth=2, label=f"{a1}x + {b1}y = {r1}")
    elif not np.isclose(a1, 0):
        ax_plot.axvline(r1 / a1, color="#5c4938", linewidth=2, label=f"{a1}x = {r1}")

    if not np.isclose(b2, 0):
        y2_line = (r2 - a2 * xs) / b2
        ax_plot.plot(xs, y2_line, color="#5f7a61", linewidth=2, label=f"{a2}x + {b2}y = {r2}")
    elif not np.isclose(a2, 0):
        ax_plot.axvline(r2 / a2, color="#5f7a61", linewidth=2, label=f"{a2}x = {r2}")

    if sol is not None:
        ax_plot.scatter([sol[0]], [sol[1]], color="#b08968", s=90, zorder=5, label="Intersection")

    ax_plot.axhline(0, color="#9c8f82", linewidth=0.9)
    ax_plot.axvline(0, color="#9c8f82", linewidth=0.9)
    ax_plot.grid(True, linestyle="--", alpha=0.4, color="#cbbfb2")
    ax_plot.legend(loc="best")
    ax_plot.set_title("Graphical Solution of Linear System", color="#2b2118")
    st.pyplot(fig)