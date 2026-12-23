import base64
from pathlib import Path
import numpy as np
import streamlit as st
from modules import vector_operations as vo, geometric_transformations as gt
from modules.vector_visualization import figure, arc

ROOT = Path(__file__).parent
TEAM = [("Damar Aji Laksono", "004202500149", "damar", "#E8DDF8"),
        ("Kelia Maura Simanjuntak", "004202500050", "kelia", "#F7DDE8"),
        ("Selin Anjelia Tambunan", "004202500077", "selin", "#DCEFE5")]
PAGES = ["Home", "Vector Operations", "Vector Visualization", "Geometric Transformations",
         "About the Project", "Our Team"]

st.set_page_config("LINALAB | Group 9", str(ROOT / "assets/logo.png"), layout="wide")
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600&family=Nunito:wght@400;700&display=swap');
.stApp{background:#fff;color:#3D2C4E}
.stApp p,.stApp li,.stApp label{font-family:Nunito,sans-serif}
h1,h2,h3{font-family:Fredoka,sans-serif!important;color:#3D2C4E!important}
[data-testid="stSidebar"]{background:#F3EEFC}
.stButton button{border-radius:999px;border:2px solid #3D2C4E;box-shadow:3px 3px 0 #3D2C4E;font-weight:700}
.stButton button:hover{transform:translate(1px,1px);box-shadow:2px 2px 0 #3D2C4E}
.hero{display:flex;flex-wrap:wrap;gap:24px;align-items:center;padding:36px;border:2px solid #3D2C4E;border-radius:28px;
background-color:#FFF7E8;background-image:linear-gradient(#E8DDF8 1px,transparent 1px),linear-gradient(90deg,#E8DDF8 1px,transparent 1px);background-size:28px 28px}
.hero>div{flex:1 1 320px}.hero h1{font-size:clamp(2.8rem,7vw,5rem);margin:0;padding:0}
.hero svg{flex:0 1 260px;max-width:100%}
.card{border-radius:24px;padding:18px;text-align:center;margin-bottom:12px;box-shadow:0 8px 22px #7b5cc426;transition:transform .2s}
.card:hover{transform:translateY(-4px)}.card img{width:100%;max-width:260px;aspect-ratio:1;border-radius:22px}
.tile{border-radius:22px 22px 6px 22px;padding:18px;min-height:170px;margin-bottom:12px}
</style>""", unsafe_allow_html=True)

def fmt(x):
    s = f"{float(x):.4f}".rstrip("0").rstrip(".")
    return "0" if s == "-0" else s

def vec(v):
    return "(" + ", ".join(map(fmt, v)) + ")"

def go_to(page):
    st.session_state.page = page

def vector_input(name, dim, default, key):
    st.markdown(f"**Vector {name}**")
    return np.array([c.number_input(f"{name} {axis}", -1e6, 1e6, float(default[i]), key=f"{key}{name}{i}{dim}")
                     for i, (c, axis) in enumerate(zip(st.columns(dim), "xyz"))])

def team():
    for col, (name, sid, file, color) in zip(st.columns(3), TEAM):
        img = base64.b64encode((ROOT / f"assets/{file}.jpg").read_bytes()).decode()
        col.markdown(f'<div class="card" style="background:{color}"><img alt="{name}" src="data:image/jpeg;base64,{img}">'
                     f'<h3>{name}</h3><p>{sid}</p></div>', unsafe_allow_html=True)

def home():
    st.markdown("""<div class="hero"><div><h1>LINALAB</h1><h3>Linear Algebra, Reimagined.</h3>
<p><b>Interactive Linear Algebra Playground</b></p>
<p>Welcome to LINALAB, an interactive learning platform designed to explore the fundamentals of Linear Algebra through mathematical calculations, vector visualization, and geometric transformations.</p>
<p><b>Group 9, Class 3<br>Industrial Engineering, President University</b></p></div>
<svg viewBox="0 0 200 200" role="img" aria-label="A square sheared into a parallelogram">
<path d="M40 160H110V90H40Z" fill="#DDEBFA" stroke="#2F74C0" stroke-width="3" stroke-dasharray="6"/>
<path d="M40 160H110L180 70H110Z" fill="#F7DDE8aa" stroke="#3D2C4E" stroke-width="3"/>
<path d="M40 160L110 70M96 75L110 70L108 85M40 160H110M100 153L110 160L100 167" fill="none" stroke="#7B5CC4" stroke-width="5"/>
<circle cx="40" cy="160" r="6" fill="#3D2C4E"/></svg></div>""", unsafe_allow_html=True)
    st.header("Explore")
    tiles = [("➕", "Vector Operations", "Eight operations with formulas, steps and graphs.", "#E8DDF8"),
             ("📈", "Vector Visualization", "Plot your own vectors in 2D or rotate them in 3D.", "#DDEBFA"),
             ("🔷", "Geometric Transformations", "Upload an image and move it with matrices.", "#DCEFE5")]
    for col, (icon, title, text, color) in zip(st.columns(3), tiles):
        col.markdown(f'<div class="tile" style="background:{color}"><h3>{icon} {title}</h3><p>{text}</p></div>', unsafe_allow_html=True)
        col.button(f"Open {title}", on_click=go_to, args=(title,), use_container_width=True)
    st.header("Why linear algebra?")
    st.write("A vector stores a quantity with direction, and a matrix describes how vectors change. "
             "Together they solve systems of equations, model resources and flows, and rotate, scale or move shapes and images.")
    st.header("Meet Group 9"); team()

def operations():
    st.title("Vector Operations")
    info = {"Addition": ("Add matching components.", r"A+B=(a_i+b_i)"),
            "Subtraction": ("Subtract matching components.", r"A-B=(a_i-b_i)"),
            "Scalar multiplication": ("A scalar stretches A; a negative one reverses it.", r"kA=(ka_i)"),
            "Dot product": ("Measures how much two vectors point the same way.", r"A\cdot B=\sum a_ib_i"),
            "Cross product": ("A 3D vector perpendicular to both A and B.", r"A\times B=(a_2b_3-a_3b_2,\ a_3b_1-a_1b_3,\ a_1b_2-a_2b_1)"),
            "Magnitude": ("The length of a vector.", r"|A|=\sqrt{\sum a_i^2}"),
            "Angle between vectors": ("Found from the dot product and both lengths.", r"\theta=\cos^{-1}\frac{A\cdot B}{|A||B|}"),
            "Projection of A onto B": ("The part of A that lies along B.", r"\mathrm{proj}_B A=\frac{A\cdot B}{B\cdot B}B")}
    op = st.selectbox("Operation", list(info))
    st.write(info[op][0]); st.latex(info[op][1])
    if op == "Cross product":
        dim = 3; st.caption("The cross product is 3D only.")
    else:
        dim = st.radio("Dimension", [2, 3], format_func=lambda d: f"{d}D", horizontal=True)
    a = vector_input("A", dim, (3, 1, 2), "op")
    one = op in ("Scalar multiplication", "Magnitude")
    b = None if one else vector_input("B", dim, (1, 4, 1), "op")
    shown = [("A", a)] + ([] if one else [("B", b)])
    guides, steps = [], []
    pairs = [] if one else list(zip(map(fmt, a), map(fmt, b)))
    try:
        if op in ("Addition", "Subtraction"):
            plus = op == "Addition"
            r = (vo.add if plus else vo.subtract)(a, b)
            sign = "+" if plus else "-"
            steps = [f"A {sign} B = (" + ", ".join(f"({x}) {sign} ({y})" for x, y in pairs) + ")"]
            shown.append((f"A {sign} B", r)); guides = [("Tip to tail", [a, r])]
            result = vec(r)
        elif op == "Scalar multiplication":
            k = st.number_input("Scalar k", -1000.0, 1000.0, 2.0)
            r = vo.scale(k, a); shown.append(("kA", r)); result = vec(r)
            steps = ["kA = (" + ", ".join(f"({fmt(k)})({fmt(x)})" for x in a) + ")",
                     f"|kA| = |k||A| = {fmt(abs(k))} × {fmt(vo.magnitude(a))} = {fmt(vo.magnitude(r))}"]
            steps.append("Direction: " + ("zero vector" if not r.any() else "same as A" if k > 0 else "opposite to A"))
        elif op == "Cross product":
            r = vo.cross(a, b); shown.append(("A × B", r)); result = vec(r)
            (a1, a2, a3), (b1, b2, b3) = [list(map(fmt, v)) for v in (a, b)]
            steps = [f"x = ({a2})({b3}) - ({a3})({b2}) = {fmt(r[0])}", f"y = ({a3})({b1}) - ({a1})({b3}) = {fmt(r[1])}",
                     f"z = ({a1})({b2}) - ({a2})({b1}) = {fmt(r[2])}"]
            if not r.any():
                st.info("A and B are parallel or zero, so the result is the zero vector.")
        elif op == "Magnitude":
            m = vo.magnitude(a); result = fmt(m)
            steps = ["|A| = √(" + " + ".join(f"({fmt(x)})²" for x in a) + f") = √{fmt(a @ a)} = {result}"]
        else:
            d = vo.dot(a, b)
            steps = ["A · B = " + " + ".join(f"({x})({y})" for x, y in pairs) + f" = {fmt(d)}"]
            if op == "Dot product":
                result = fmt(d)
                st.info("Zero: perpendicular (or a zero vector)." if np.isclose(d, 0) else
                        "Positive: the angle is below 90°." if d > 0 else "Negative: the angle is above 90°.")
            elif op == "Angle between vectors":
                t = vo.angle(a, b); result = fmt(t) + "°"
                steps += [f"|A| = {fmt(vo.magnitude(a))}, |B| = {fmt(vo.magnitude(b))}",
                          f"cos θ = {fmt(np.cos(np.radians(t)))}", f"θ = {result}"]
                guides = [("Angle θ", arc(a, b))]
            else:
                r = vo.projection(a, b); result = vec(r)
                steps += [f"B · B = {fmt(b @ b)}", f"proj = ({fmt(d)} / {fmt(b @ b)}) B = {result}"]
                shown.append(("Projection", r)); guides = [("Perpendicular drop", [a, r])]
    except ValueError as e:
        st.error(str(e))
    else:
        st.success(f"Result: {result}")
        with st.expander("Step by step", expanded=True):
            for s in steps:
                st.write(s)
    st.plotly_chart(figure(shown, dim, guides), use_container_width=True)

def visualization():
    st.title("Vector Visualization")
    dim = st.radio("Dimension", [2, 3], format_func=lambda d: f"{d}D", horizontal=True)
    n = st.slider("Number of vectors", 1, 4, 2)
    defaults = [(3, 2, 1), (-2, 3, 2), (1, -3, 3), (-3, -1, -2)]
    vectors = [(x, vector_input(x, dim, defaults[i], "vis")) for i, x in enumerate("ABCD"[:n])]
    st.plotly_chart(figure(vectors, dim), use_container_width=True)
    if dim == 3:
        st.caption("Drag to rotate, scroll to zoom.")

def reset_params():
    for k in [k for k in st.session_state if k.startswith("t_")]:
        del st.session_state[k]

def remove_image():
    st.session_state.upload_id = st.session_state.get("upload_id", 0) + 1
    reset_params()

def transformations():
    st.title("Geometric Transformations")
    file = st.file_uploader("Upload a PNG or JPEG (up to 10 MB)", ["png", "jpg", "jpeg"],
                            key=f"up{st.session_state.get('upload_id', 0)}")
    if not file:
        st.info("Upload an image to start transforming it."); return
    st.button("Remove image", on_click=remove_image)
    try:
        image = gt.load_image(file)
    except ValueError as e:
        st.error(str(e)); return
    kind = st.selectbox("Transformation", ["Rotation", "Scaling", "Reflection", "Shearing", "Translation"])
    def slide(label, lo, hi, val, key):
        return st.slider(label, lo, hi, val, key=key)
    if kind == "Rotation":
        deg = slide("Angle in degrees (counterclockwise)", -180, 180, 30, "t_deg")
        M = gt.rotation(deg); note = f"θ = {deg}°"
    elif kind == "Scaling":
        x, y = slide("Sx", .1, 3.0, 1.5, "t_sx"), slide("Sy", .1, 3.0, 1.0, "t_sy")
        M = gt.scaling(x, y); note = f"Sx = {x}, Sy = {y}"
    elif kind == "Reflection":
        axis = st.selectbox("Reflect across", list(gt.REFLECTIONS), key="t_ref")
        M = gt.REFLECTIONS[axis]; note = axis
    elif kind == "Shearing":
        x, y = slide("Shx", -2.0, 2.0, .5, "t_hx"), slide("Shy", -2.0, 2.0, 0.0, "t_hy")
        M = gt.shearing(x, y); note = f"Shx = {x}, Shy = {y}"
    else:
        x, y = slide("Tx in pixels (right is positive)", -500, 500, 100, "t_tx"), slide("Ty in pixels (up is positive)", -500, 500, 50, "t_ty")
        M = gt.translation(x, y); note = f"Tx = {x}, Ty = {y}"
    st.button("Reset transformation", on_click=reset_params)
    st.write(f"**Parameters:** {note}")
    st.latex(r"\begin{bmatrix}x'\\y'\\1\end{bmatrix}=\begin{bmatrix}" +
             r"\\".join("&".join(map(fmt, row)) for row in M) + r"\end{bmatrix}\begin{bmatrix}x\\y\\1\end{bmatrix}")
    st.caption("Origin: image centre, x to the right, y upward. The result canvas stays centred on that origin and grows to fit.")
    try:
        out = gt.apply(image, M)
    except ValueError as e:
        st.error(str(e)); return
    left, right = st.columns(2)
    left.image(image, caption=f"Original {image.width} × {image.height}", use_container_width=True)
    right.image(out, caption=f"Transformed {out.width} × {out.height}", use_container_width=True)

def about():
    st.title("LINALAB – Interactive Linear Algebra Playground")
    st.write("**Group 9, Class 3**  \n**Industrial Engineering, President University**")
    st.write("This project demonstrates the practical application of Linear Algebra through vector operations, "
             "mathematical visualization, and matrix-based geometric transformations.")
    st.header("Built with")
    st.write("Python, Streamlit, NumPy, Plotly and Pillow.")

with st.sidebar:
    st.image(str(ROOT / "assets/logo.png"), width=72)
    st.markdown("## LINALAB\nGroup 09, Class 3  \nIndustrial Engineering  \nPresident University")
    page = st.radio("Menu", PAGES, key="page")
dict(zip(PAGES, [home, operations, visualization, transformations, about,
                 lambda: (st.title("Our Team"), team())]))[page]()
st.divider()
st.caption("LINALAB – Group 9 | Class 3, Industrial Engineering, President University. Built with Python and Streamlit.")