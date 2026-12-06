import os
from datetime import datetime
from dotenv import load_dotenv
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel
from google import genai
from google.genai import types

load_dotenv()

app = FastAPI(title="Central AI Agent Hub")
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# --- 1. SISTEM KEAMANAN SEDERHANA (Mini-Zitadel) ---
# Membedakan hak akses antara Admin dan Staff
USERS_DB = {
    "token-admin": {"nama": "Budi (Admin)", "role": "admin"},
    "token-staff": {"nama": "Siti (Staff)", "role": "staff"},
}

# Penyimpanan sementara untuk Audit Log (riwayat pemakaian)
AUDIT_LOGS = []

# --- 2. TOOLS UNTUK AI AGENT (Mini-MCP Tools) ---
def cek_sisa_cuti(nama_karyawan: str) -> str:
    """Mengecek sisa jatah cuti tahunan karyawan berdasarkan nama."""
    data_cuti = {"budi": 10, "siti": 6, "andi": 12}
    sisa = data_cuti.get(nama_karyawan.lower())
    if sisa is not None:
        return f"Sisa cuti {nama_karyawan.title()} saat ini adalah {sisa} hari."
    return f"Data karyawan bernama {nama_karyawan} tidak ditemukan."

def hitung_budget_acara(jumlah_peserta: int, biaya_per_orang: int) -> str:
    """Menghitung total estimasi anggaran acara beserta dana darurat 10%."""
    subtotal = jumlah_peserta * biaya_per_orang
    total = int(subtotal * 1.10)
    return f"Subtotal: Rp{subtotal:,}. Dengan cadangan 10%, total estimasi: Rp{total:,}."

# Format data yang diterima server
class ChatRequest(BaseModel):
    message: str
    channel: str  # contoh: "Web App" atau "Telegram"

# --- 3. ENDPOINT UTAMA (Jalur Komunikasi Terpusat) ---
@app.post("/chat")
def chat_with_agent(req: ChatRequest, x_api_token: str = Header(default=None)):
    # Cek apakah pengguna punya token yang sah
    user = USERS_DB.get(x_api_token)
    if not user:
        raise HTTPException(status_code=401, detail="Token tidak valid! Akses ditolak.")

    # Panggil otak AI Gemini yang dibekali 2 tools di atas
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=req.message,
        config=types.GenerateContentConfig(
            system_instruction=(
                "Kamu adalah asisten AI internal perusahaan yang ramah, ringkas, dan berbahasa Indonesia. "
                "Gunakan tools yang tersedia jika pengguna menanyakan sisa cuti atau perhitungan budget acara."
            ),
            tools=[cek_sisa_cuti, hitung_budget_acara],
        ),
    )

    balasan = response.text or "Maaf, saya belum bisa memproses permintaan tersebut."

    # Catat ke Audit Log
    AUDIT_LOGS.append({
        "waktu": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "pengguna": user["nama"],
        "role": user["role"],
        "kanal": req.channel,
        "pertanyaan": req.message,
        "jawaban": balasan,
    })

    return {"reply": balasan, "user": user["nama"], "role": user["role"]}

# --- 4. ENDPOINT AUDIT LOG (Khusus Admin) ---
@app.get("/logs")
def get_audit_logs(x_api_token: str = Header(default=None)):
    user = USERS_DB.get(x_api_token)
    if not user or user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Hanya Admin yang boleh melihat Audit Log.")
    return {"logs": AUDIT_LOGS}