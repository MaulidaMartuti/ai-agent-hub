# 🤖 Internal AI Agent Hub (Multi-Channel AI Assistant)

Purwarupa arsitektur **Centralized Internal AI Agent** berbasis Python yang menerapkan konsep **"Satu Otak AI, Multi-Kanal"**. Proyek ini terinspirasi dari pola arsitektur asisten AI internal perusahaan modern—di mana satu *agent* pusat yang dibekali *tools* dan kontrol akses dapat diakses secara bersamaan melalui aplikasi web maupun aplikasi *chat* harian.

---

## 🏗️ Arsitektur Sistem

```text
+-------------------+       +-------------------+
|   Web App (KITA)  |       |   Telegram Bot    |
|    (Streamlit)    |       | (python-telegram) |
+---------+---------+       +---------+---------+
          |                           |
          +-------------+-------------+
                        | HTTP / REST API + Token Auth
                        v
        +-------------------------------+
        |   Central AI Agent Server     |
        |           (FastAPI)           |
        |                               |
        |  1. Auth & Role Check (RBAC)  |
        |  2. Gemini LLM + Tools        |
        |  3. Audit Log Recorder        |
        +-------------------------------+
```

---

## ✨ Fitur Utama

1. **Centralized Agent & Function Calling (Tools)**
   Menggunakan **FastAPI** dan **Google Gemini (`gemini-3.5-flash-lite`)** sebagai otak pusat. AI dibekali *custom tools* (fungsi Python) yang dipanggil secara otomatis sesuai konteks percakapan:
   - `cek_sisa_cuti`: Mengecek data sisa cuti karyawan.
   - `hitung_budget_acara`: Menghitung estimasi biaya acara beserta cadangan dana darurat 10%.
2. **Role-Based Access Control (RBAC)**
   Memisahkan hak akses antara peran **`staff`** dan **`admin`** menggunakan validasi token pada *header* HTTP.
3. **Multi-Channel Interface**
   - **Web App (`web_app.py`):** Antarmuka berbasis **Streamlit** untuk berinteraksi dengan AI, simulasi *login* peran, dan memantau *dashboard* admin.
   - **Telegram Bridge (`telegram_bridge.py`):** Kanal *chat* kedua yang meneruskan pesan dari Telegram ke server otak yang sama tanpa duplikasi logika AI.
4. **Usage & Audit Log**
   Setiap interaksi dari seluruh kanal (Web maupun Telegram) tercatat otomatis beserta waktu, identitas pengguna, dan isi percakapan—dan hanya dapat diakses oleh akun dengan peran **Admin**.

---

## 📂 Struktur Proyek

```text
ai-agent-hub/
├── brain_server.py      # Server pusat (FastAPI, Gemini, Tools, RBAC, Audit Log)
├── web_app.py           # Aplikasi web interaktif & dashboard admin (Streamlit)
├── telegram_bridge.py   # Penghubung bot Telegram ke server pusat
├── .env                 # Menyimpan API Key & Token (tidak di-upload ke GitHub)
├── .gitignore           # Daftar file yang diabaikan Git
└── README.md            # Dokumentasi proyek
```

---

## 🚀 Cara Menjalankan Proyek

### 1. Prasyarat
- Python 3.10 atau lebih baru
- API Key dari [Google AI Studio](https://aistudio.google.com/)
- Bot Token dari `@BotFather` di Telegram *(opsional, jika ingin menjalankan kanal Telegram)*

### 2. Instalasi Library
Clone repositori ini, masuk ke folder proyek, lalu pasang semua *library* yang dibutuhkan:

```bash
pip install fastapi uvicorn google-genai streamlit requests python-dotenv python-telegram-bot
```

### 3. Konfigurasi Environment Variable
Buat file `.env` di folder utama proyek dan isi dengan kredensial milikmu:

```env
GEMINI_API_KEY=masukkan_api_key_gemini_kamu
TELEGRAM_BOT_TOKEN=masukkan_token_bot_telegram_kamu
```

### 4. Menjalankan Layanan
Buka 3 terminal terpisah di dalam folder proyek:

* **Terminal 1 — Jalankan Otak AI Pusat:**
  ```bash
  uvicorn brain_server:app --reload
  ```
* **Terminal 2 — Jalankan Aplikasi Web:**
  ```bash
  streamlit run web_app.py
  ```
* **Terminal 3 — Jalankan Bridge Telegram *(opsional)*:**
  ```bash
  python telegram_bridge.py
  ```

---

## 🧪 Skenario Pengujian (Demo)

1. **Uji Pemanggilan Tools:**
   - Kirim pesan: *"Berapa sisa cuti Siti?"*
   - Kirim pesan: *"Hitung budget acara untuk 50 orang, per orang Rp75000"*
2. **Uji Hak Akses & Audit Log:**
   - Pilih akun **Staff (Siti)** di *sidebar* web, buka tab **Audit Log**, dan klik **Muat Ulang Log** $\rightarrow$ akses akan ditolak (`403 Forbidden`).
   - Ganti ke akun **Admin (Budi)**, lalu muat ulang log $\rightarrow$ seluruh riwayat percakapan dari Web App dan Telegram akan tampil dalam satu tabel.

---

## 🔮 Rencana Pengembangan Selanjutnya

- [ ] Menyimpan riwayat *Audit Log* secara permanen ke database (**SQLite / PostgreSQL**).
- [ ] Menambahkan dukungan **Model Context Protocol (MCP)** untuk integrasi *tools* eksternal yang lebih modular.
- [ ] Mengganti token statis dengan sistem autentikasi **OAuth2 / SSO**.