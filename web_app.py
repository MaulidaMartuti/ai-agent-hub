import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="Internal AI Agent Hub", page_icon="🤖", layout="wide")
st.title("🤖 Internal AI Agent Hub")
st.caption("Satu otak AI terpusat dengan Tools, Role-Based Access, dan Audit Log")

# Sidebar untuk simulasi Login (Mini-Zitadel)
with st.sidebar:
    st.header("🔐 Login Sistem")
    pilihan_akun = st.selectbox("Pilih Akun Demo:", ["Staff (Siti)", "Admin (Budi)"])
    token = "token-admin" if "Admin" in pilihan_akun else "token-staff"
    st.info(f"Masuk sebagai: **{pilihan_akun}**")
    st.markdown("**Coba tanyakan ke AI:**\n- *Berapa sisa cuti Siti?*\n- *Hitung budget acara untuk 50 orang, per orang Rp75000*")

tab_chat, tab_admin = st.tabs(["💬 Chat dengan Agent", "📊 Audit Log (Khusus Admin)"])

# --- TAB 1: CHAT ---
with tab_chat:
    if "messages" not in st.session_state:
        st.session_state.messages = []

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if prompt := st.chat_input("Tulis pesan ke AI Agent..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Agent sedang berpikir..."):
                res = requests.post(
                    f"{API_URL}/chat",
                    json={"message": prompt, "channel": "Web App"},
                    headers={"x-api-token": token},
                )
                if res.status_code == 200:
                    jawaban = res.json()["reply"]
                else:
                    jawaban = f"Error: {res.json().get('detail')}"
                st.markdown(jawaban)
                st.session_state.messages.append({"role": "assistant", "content": jawaban})

# --- TAB 2: AUDIT LOG ---
with tab_admin:
    st.subheader("Riwayat Penggunaan & Audit Log")
    if st.button("🔄 Muat Ulang Log"):
        res = requests.get(f"{API_URL}/logs", headers={"x-api-token": token})
        if res.status_code == 200:
            logs = res.json()["logs"]
            if logs:
                st.dataframe(logs, use_container_width=True)
            else:
                st.info("Belum ada riwayat percakapan.")
        else:
            st.error("🚫 Akses Ditolak! Hanya akun dengan role Admin yang dapat membuka Audit Log.")