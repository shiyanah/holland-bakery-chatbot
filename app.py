import streamlit as st
import os
import base64 # Tambahan agar bisa baca gambar lokal
from groq import Groq
from dotenv import load_dotenv
from datetime import datetime

# 1. Konfigurasi Awal
load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

st.set_page_config(page_title="Holland Assistant", page_icon="🥐", layout="centered")

# --- TAMBAHAN LOGIKA UNTUK LOGO ---
def get_base64(file_path):
    with open(file_path, "rb") as f:
        data = f.read()
    return base64.b64encode(data).decode()

# Cek apakah file logo.jpeg ada, jika tidak pakai logo internet sementara agar tidak error
try:
    if os.path.exists("logo.jpeg"):
        img_base64 = get_base64("logo.jpeg")
        img_src = f"data:image/jpeg;base64,{img_base64}"
    else:
        img_src = "https://www.hollandbakery.co.id/img/logo.png"
except Exception:
    img_src = "" 
# --------------------------------

# 2. Custom CSS untuk Tampilan Chat & Jam
st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600&display=swap');
    
    html, body, [class*="css"] {{
        font-family: 'Poppins', sans-serif;
    }}

    /* Container Pesan */
    .chat-container {{
        display: flex;
        flex-direction: column;
        gap: 15px;
        margin-bottom: 20px;
    }}

    /* Bubble Dasar */
    .message-bubble {{
        padding: 10px 15px;
        border-radius: 15px;
        max-width: 80%;
        position: relative;
        font-size: 0.95rem;
        line-height: 1.4;
        display: inline-block;
        box-shadow: 0 2px 5px rgba(0,0,0,0.05);
    }}

    /* Jam Pesan */
    .message-time {{
        font-size: 0.65rem;
        margin-top: 5px;
        display: block;
        text-align: right;
        opacity: 0.7;
    }}

    /* Gaya Pesan Assistant (Kiri - Cream) */
    .assistant-wrapper {{
        display: flex;
        justify-content: flex-start;
        margin-bottom: 10px;
    }}
    .assistant-bubble {{
        background-color: #fff8e7;
        color: #333;
        border: 1px solid #e9dfc4;
        border-bottom-left-radius: 2px;
    }}

    /* Gaya Pesan User (Kanan - Merah) */
    .user-wrapper {{
        display: flex;
        justify-content: flex-end;
        margin-bottom: 10px;
    }}
    .user-bubble {{
        background-color: #d1202f;
        color: white;
        border-bottom-right-radius: 2px;
    }}

    /* Header Kustom dengan Logo */
    .custom-header {{
        background: linear-gradient(135deg, #d1202f, #b31b27);
        color: white;
        padding: 20px;
        border-radius: 20px;
        margin-bottom: 25px;
        display: flex;
        align-items: center;
        gap: 15px;
        box-shadow: 0 4px 12px rgba(209, 32, 47, 0.3);
    }}
    
    .logo-img {{
        width: 55px;
        height: 55px;
        border-radius: 50%;
        background: white;
        padding: 5px;
        object-fit: contain;
    }}

    .status-dot {{
        width: 8px;
        height: 8px;
        background: #2ecc71;
        border-radius: 50%;
        display: inline-block;
        margin-right: 5px;
    }}

    /* Sembunyikan elemen default Streamlit */
    [data-testid="stHeader"], [data-testid="stFooter"] {{visibility: hidden;}}
    </style>
    
    <div class="custom-header">
        <img src="{img_src}" class="logo-img">
        <div>
            <h2 style="margin:0; font-size: 1.4rem; font-weight: 600;">Holland Assistant</h2>
            <div style="font-size: 0.8rem; opacity: 0.9;">
                <span class="status-dot"></span> Online | Siap membantu pesanan Anda
            </div>
        </div>
    </div>
""", unsafe_allow_html=True)

# 3. Knowledge Base (DITAMBAHKAN DATA PROMO)
bakery_context = """
Kamu adalah 'Holland Assistant', asisten virtual resmi Holland Bakery. Gunakan data ini untuk menjawab:
1. MENU TRADISIONAL & SNACK:
- Bika Ambon: Loyang (Rp 139.000), Cup (Rp 9.800), Potong (Rp 7.300).
- Lemper Ayam: Rp 9.700.
- Risoles Ayam: Rp 9.200.
- Pastel Ayam: Rp 9.700.
2. MENU ROTI & CAKE:
- American Cheese Roll (isi 3): Rp 27.700.
- Black Forest: Ukuran 15cm (Rp 185.000), Ukuran 19cm (Rp 286.000).
- Banana Cake: Rp 96.000.
- Brownies Almond: Rp 89.000.
3. METODE PEMBAYARAN:
- Tunai (Cash).
- Kartu Debit (BCA, Mandiri, BNI, BRI).
- Kartu Kredit (Visa, Mastercard).
- E-Wallet & QRIS (Gopay, OVO, ShopeePay, Dana, LinkAja).
4. DATA PROMO:
- Diskon 20% untuk seluruh varian Roti setiap hari Senin.
- Promo Buy 1 Get 1 Free untuk Banana Cake setiap tanggal 25.
- Cashback 10% menggunakan pembayaran QRIS (Gopay/OVO) dengan minimal transaksi Rp 100.000.
5. OPERASIONAL:
- Jam Buka: 07:00 - 22:00.
- Call Center: 1-500-31.

INSTRUKSI:
- JANGAN gunakan format bold (**).
- Gunakan bahasa Indonesia yang ramah.
- Sertakan jam operasional jika ditanya lokasi atau ketersediaan.
"""

# 4. Inisialisasi History dengan Jam
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant", 
            "content": "Halo! Selamat datang di Holland Bakery. Ada yang bisa saya bantu hari ini? 🥐🍰",
            "time": datetime.now().strftime("%H:%M")
        }
    ]

# 5. Fungsi untuk Render Bubble Chat
def render_message(role, content, time):
    if role == "user":
        st.markdown(f"""
            <div class="user-wrapper">
                <div class="message-bubble user-bubble">
                    {content}
                    <span class="message-time">{time}</span>
                </div>
            </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
            <div class="assistant-wrapper">
                <div class="message-bubble assistant-bubble">
                    {content}
                    <span class="message-time">{time}</span>
                </div>
            </div>
        """, unsafe_allow_html=True)

# 6. Tampilkan Riwayat Chat
for msg in st.session_state.messages:
    render_message(msg["role"], msg["content"], msg["time"])

# 7. Input Chat
if prompt := st.chat_input("Tanya harga, promo, atau metode pembayaran..."):
    current_time = datetime.now().strftime("%H:%M")
    
    # Simpan & Tampilkan Pesan User
    st.session_state.messages.append({"role": "user", "content": prompt, "time": current_time})
    render_message("user", prompt, current_time)

    # Respon Bot
    try:
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": bakery_context},
                *[{"role": m["role"], "content": m["content"]} for m in st.session_state.messages]
            ]
        )
        response_text = completion.choices[0].message.content.replace("**", "")
        bot_time = datetime.now().strftime("%H:%M")
        
        # Simpan & Tampilkan Pesan Bot
        st.session_state.messages.append({"role": "assistant", "content": response_text, "time": bot_time})
        render_message("assistant", response_text, bot_time)
        st.rerun() 
        
    except Exception as e:
        st.error(f"Gagal memuat jawaban: {e}")