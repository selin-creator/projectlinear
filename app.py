import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image

st.set_page_config(
    page_title="Aljabar Linear Cute Studio",
    page_icon="🎀",
    layout="wide"
)

st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(135deg, #FFF0F5 0%, #F3E8FF 50%, #E0F2FE 100%);
    }
    h1, h2, h3 {
        color: #9D4EDD !important;
        font-family: 'Comic Sans MS', 'Trebuchet MS', sans-serif;
    }
    .stButton>button {
        background-color: #FF85A1;
        color: white;
        border-radius: 20px;
        border: none;
        padding: 0.5rem 1.5rem;
        font-weight: bold;
    }
    .stButton>button:hover {
        background-color: #FF5C8A;
        color: white;
    }
    div[data-testid="stSidebar"] {
        background-color: #FFE5EC;
    }
    .cute-card {
        background-color: rgba(255, 255, 255, 0.85);
        padding: 1.2rem;
        border-radius: 18px;
        border: 2px solid #FFC2D1;
        box-shadow: 0 4px 10px rgba(255, 133, 161, 0.15);
        margin-bottom: 1rem;
    }
    </style>
""", unsafe_allow_html=True)

st.sidebar.markdown("## 🎀 Menu Utama")
st.sidebar.write("Halo! Pilih menu lucu yang mau kamu coba yaa ✨")
menu = st.sidebar.radio(
    "Pilih Fitur:",
    ["🏠 Beranda", "📐 Operasi & Visualisasi Vektor", "🖼️ Transformasi Geometris"]
)
st.sidebar.markdown("---")
st.sidebar.info("Dibuat untuk Tugas Akhir Aljabar Linear 💖")

if menu == "🏠 Beranda":
    st.title("✨ Selamat Datang di Aljabar Linear Cute Studio! 🎀")
    st.markdown("""
    <div class="cute-card">
        <h3>Hai! Yuk belajar Aljabar Linear sambil main~ 🧁</h3>
        <p>Aplikasi web interaktif ini dibuat untuk membantu memvisualisasikan konsep-konsep <b>Aljabar Linear</b> secara seru dan gampang dipahami!</p>
        <ul>
            <li><b>📐 Operasi & Visualisasi Vektor:</b> Hitung penjumlahan, pengurangan, perkalian skalar, dot product, cross product (3D!), panjang vektor, sudut, dan proyeksi vektor lengkap dengan grafiknya.</li>
            <li><b>🖼️ Transformasi Geometris:</b> Upload foto favoritmu lalu coba putar (rotasi), ubah ukuran (scaling), cerminkan (refleksi), miringkan (shearing), dan geser (translasi) sambil melihat matriks transformasinya!</li>
        </ul>
        <p>Silakan pilih menu di sebelah kiri untuk mulai yaa! 💕</p>
    </div>
    """, unsafe_allow_html=True)

elif menu == "📐 Operasi & Visualisasi Vektor":
    st.title("📐 Operasi & Visualisasi Vektor ✨")
    st.write("Masukkan angka vektornya, lalu lihat hasil hitungan & gambar panahnya!")

    col_op, col_dim = st.columns([2, 1])
    with col_op:
        operation = st.selectbox(
            "Pilih Operasi Vektor:",
            [
                "Vector Addition (Penjumlahan)",
                "Vector Subtraction (Pengurangan)",
                "Scalar Multiplication (Perkalian Skalar)",
                "Dot Product (Perkalian Titik)",
                "Cross Product (Perkalian Silang - Wajib 3D)",
                "Vector Magnitude (Panjang Vektor)",
                "Angle Between Two Vectors (Sudut Antar Vektor)",
                "Vector Projection (Proyeksi Vektor)"
            ]
        )

    if operation == "Cross Product (Perkalian Silang - Wajib 3D)":
        dim = "3D"
        with col_dim:
            st.warning("Khusus Cross Product otomatis pakai mode 3D ya! 🧊")
    else:
        with col_dim:
            dim = st.radio("Pilih Dimensi:", ["2D", "3D"], horizontal=True)

    st.markdown('<div class="cute-card">', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("🎀 Vektor A")
        ax = st.number_input("Ax", value=2.0, step=0.5)
        ay = st.number_input("Ay", value=3.0, step=0.5)
        az = st.number_input("Az", value=1.0, step=0.5) if dim == "3D" else 0.0
        vA = np.array([ax, ay, az]) if dim == "3D" else np.array([ax, ay])

    with c2:
        if operation == "Scalar Multiplication (Perkalian Skalar)":
            st.subheader("🍭 Nilai Skalar (k)")
            k = st.number_input("Masukkan skalar k", value=2.0, step=0.5)
            vB = None
        elif operation == "Vector Magnitude (Panjang Vektor)":
            st.subheader("💖 Info")
            st.write("Magnitude hanya membutuhkan 1 vektor (Vektor A).")
            vB = None
        else:
            st.subheader("💜 Vektor B")
            bx = st.number_input("Bx", value=1.0, step=0.5)
            by = st.number_input("By", value=-1.0, step=0.5)
            bz = st.number_input("Bz", value=2.0, step=0.5) if dim == "3D" else 0.0
            vB = np.array([bx, by, bz]) if dim == "3D" else np.array([bx, by])
    st.markdown('</div>', unsafe_allow_html=True)

    res_vec = None
    st.subheader("🎯 Hasil Perhitungan")

    if operation == "Vector Addition (Penjumlahan)":
        res_vec = vA + vB
        st.success(f"**A + B** = `{res_vec}`")

    elif operation == "Vector Subtraction (Pengurangan)":
        res_vec = vA - vB
        st.success(f"**A - B** = `{res_vec}`")

    elif operation == "Scalar Multiplication (Perkalian Skalar)":
        res_vec = k * vA
        st.success(f"**{k} × A** = `{res_vec}`")

    elif operation == "Dot Product (Perkalian Titik)":
        dot = np.dot(vA, vB)
        st.success(f"**A · B** = `{dot:.4f}`")

    elif operation == "Cross Product (Perkalian Silang - Wajib 3D)":
        res_vec = np.cross(vA, vB)
        st.success(f"**A × B** = `{res_vec}`")

    elif operation == "Vector Magnitude (Panjang Vektor)":
        mag = np.linalg.norm(vA)
        st.success(f"**||A||** = `{mag:.4f}`")

    elif operation == "Angle Between Two Vectors (Sudut Antar Vektor)":
        normA, normB = np.linalg.norm(vA), np.linalg.norm(vB)
        if normA == 0 or normB == 0:
            st.error("Vektor tidak boleh nol ya!")
        else:
            cos_theta = np.clip(np.dot(vA, vB) / (normA * normB), -1.0, 1.0)
            angle_rad = np.arccos(cos_theta)
            angle_deg = np.degrees(angle_rad)
            st.success(f"**Sudut (θ)** = `{angle_deg:.2f}°` ({angle_rad:.4f} radian)")

    elif operation == "Vector Projection (Proyeksi Vektor)":
        normB_sq = np.dot(vB, vB)
        if normB_sq == 0:
            st.error("Vektor B tidak boleh nol untuk proyeksi!")
        else:
            res_vec = (np.dot(vA, vB) / normB_sq) * vB
            st.success(f"**Proyeksi A pada B (proj_B A)** = `{np.round(res_vec, 4)}`")

    st.subheader("📊 Visualisasi Grafik")
    fig = plt.figure(figsize=(7, 5))
    fig.patch.set_facecolor('#FFF0F5')

    if dim == "2D":
        ax_plot = fig.add_subplot(111)
        ax_plot.set_facecolor('#FFFFFF')
        ax_plot.axhline(0, color='#FFC2D1', linewidth=1.2)
        ax_plot.axvline(0, color='#FFC2D1', linewidth=1.2)
        ax_plot.grid(True, linestyle='--', alpha=0.5, color='#E2C2FF')

        ax_plot.quiver(0, 0, vA[0], vA[1], angles='xy', scale_units='xy', scale=1, color='#FF5C8A', label='Vektor A')
        if vB is not None:
            ax_plot.quiver(0, 0, vB[0], vB[1], angles='xy', scale_units='xy', scale=1, color='#9D4EDD', label='Vektor B')
        if res_vec is not None:
            ax_plot.quiver(0, 0, res_vec[0], res_vec[1], angles='xy', scale_units='xy', scale=1, color='#00B4D8', label='Hasil')

        all_pts = [np.zeros(2), vA]
        if vB is not None:
            all_pts.append(vB)
        if res_vec is not None:
            all_pts.append(res_vec)
        arr = np.array(all_pts)
        margin = 1.5
        ax_plot.set_xlim(arr[:, 0].min() - margin, arr[:, 0].max() + margin)
        ax_plot.set_ylim(arr[:, 1].min() - margin, arr[:, 1].max() + margin)
        ax_plot.set_aspect('equal')
        ax_plot.set_xlabel("X")
        ax_plot.set_ylabel("Y")
        ax_plot.legend()

    else:
        ax_plot = fig.add_subplot(111, projection='3d')
        ax_plot.set_facecolor('#FFFFFF')
        ax_plot.quiver(0, 0, 0, vA[0], vA[1], vA[2], color='#FF5C8A', label='Vektor A', arrow_length_ratio=0.15)
        if vB is not None:
            ax_plot.quiver(0, 0, 0, vB[0], vB[1], vB[2], color='#9D4EDD', label='Vektor B', arrow_length_ratio=0.15)
        if res_vec is not None:
            ax_plot.quiver(0, 0, 0, res_vec[0], res_vec[1], res_vec[2], color='#00B4D8', label='Hasil', arrow_length_ratio=0.15)

        all_pts = [np.zeros(3), vA]
        if vB is not None:
            all_pts.append(vB)
        if res_vec is not None:
            all_pts.append(res_vec)
        arr = np.array(all_pts)
        max_lim = max(np.abs(arr).max(), 1) + 1
        ax_plot.set_xlim([-max_lim, max_lim])
        ax_plot.set_ylim([-max_lim, max_lim])
        ax_plot.set_zlim([-max_lim, max_lim])
        ax_plot.set_xlabel("X")
        ax_plot.set_ylabel("Y")
        ax_plot.set_zlabel("Z")
        ax_plot.legend()

    st.pyplot(fig)

elif menu == "🖼️ Transformasi Geometris":
    st.title("🖼️ Transformasi Geometris pada Gambar ✨")
    st.write("Upload foto kamu, pilih jenis transformasinya, dan geser parameternya!")

    uploaded_file = st.file_uploader("Upload Gambar (JPG / PNG)", type=["jpg", "jpeg", "png"])

    if uploaded_file is None:
        st.info("Belum ada gambar? Upload dulu ya di atas biar bisa diubah-ubah! 🎀")
    else:
        img = Image.open(uploaded_file).convert("RGBA")
        img.thumbnail((500, 500))
        w, h = img.size

        transform_type = st.selectbox(
            "Pilih Transformasi Geometris:",
            ["Rotation (Rotasi)", "Scaling (Skala)", "Reflection (Refleksi)", "Shearing (Miring)", "Translation (Geser)"]
        )

        M = np.eye(3)
        st.markdown('<div class="cute-card">', unsafe_allow_html=True)
        st.subheader("🎛️ Atur Parameter")

        if transform_type == "Rotation (Rotasi)":
            angle = st.slider("Sudut Rotasi (derajat)", -180, 180, 45)
            rad = np.radians(angle)
            M = np.array([
                [np.cos(rad), -np.sin(rad), 0],
                [np.sin(rad),  np.cos(rad), 0],
                [0, 0, 1]
            ])
            param_text = f"Sudut Rotasi = {angle}°"

        elif transform_type == "Scaling (Skala)":
            sx = st.slider("Skala X (Lebar)", 0.2, 2.5, 1.2, 0.1)
            sy = st.slider("Skala Y (Tinggi)", 0.2, 2.5, 0.8, 0.1)
            M = np.array([
                [sx, 0, 0],
                [0, sy, 0],
                [0, 0, 1]
            ])
            param_text = f"Skala X = {sx}, Skala Y = {sy}"

        elif transform_type == "Reflection (Refleksi)":
            axis = st.radio("Cerminkan terhadap:", ["Sumbu Y (Kiri-Kanan / Horizontal)", "Sumbu X (Atas-Bawah / Vertikal)"])
            if "Sumbu Y" in axis:
                M = np.array([
                    [-1, 0, 0],
                    [0,  1, 0],
                    [0,  0, 1]
                ])
            else:
                M = np.array([
                    [1,  0, 0],
                    [0, -1, 0],
                    [0,  0, 1]
                ])
            param_text = f"Refleksi terhadap {axis}"

        elif transform_type == "Shearing (Miring)":
            shx = st.slider("Shear X (Horizontal)", -1.0, 1.0, 0.3, 0.1)
            shy = st.slider("Shear Y (Vertical)", -1.0, 1.0, 0.0, 0.1)
            M = np.array([
                [1, shx, 0],
                [shy, 1, 0],
                [0, 0, 1]
            ])
            param_text = f"Shear X = {shx}, Shear Y = {shy}"

        elif transform_type == "Translation (Geser)":
            tx = st.slider("Geser X (Kanan/Kiri)", -150, 150, 50)
            ty = st.slider("Geser Y (Atas/Bawah)", -150, 150, 30)
            M = np.array([
                [1, 0, tx],
                [0, 1, ty],
                [0, 0, 1]
            ])
            param_text = f"Translasi X = {tx}px, Translasi Y = {ty}px"
        st.markdown('</div>', unsafe_allow_html=True)

        cx, cy = w / 2, h / 2
        T1 = np.array([[1, 0, -cx], [0, 1, -cy], [0, 0, 1]])
        T2 = np.array([[1, 0,  cx], [0, 1,  cy], [0, 0, 1]])
        M_total = T2 @ M @ T1
        M_inv = np.linalg.inv(M_total)
        coeffs = M_inv.flatten()[:6]

        transformed_img = img.transform(
            (w, h),
            Image.AFFINE,
            coeffs,
            resample=Image.BICUBIC
        )

        st.subheader("🧮 Matriks Transformasi")
        st.write(f"**Parameter:** {param_text}")
        st.write(np.round(M, 3))

        col1, col2 = st.columns(2)
        with col1:
            st.subheader("🌸 Gambar Asli")
            st.image(img, use_container_width=True)
        with col2:
            st.subheader("✨ Hasil Transformasi")
            st.image(transformed_img, use_container_width=True)