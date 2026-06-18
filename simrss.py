import streamlit as st
import pandas as pd
from datetime import datetime, date, timedelta
import random
import time
import json
import os

from streamlit_autorefresh import st_autorefresh

# ── PAGE CONFIG ──────────────────────────────────────────────────────────
st.set_page_config(
    page_title="SIMRS — RS Nusantara Medika",
    page_icon="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'><rect width='32' height='32' rx='8' fill='%230d9488'/><text y='22' x='6' font-size='18' fill='white'>+</text></svg>",
    layout="wide",
    initial_sidebar_state="expanded",
)
 
# ── HOSPITAL INFO ────────────────────────────────────────────────────────
RS_NAME       = "RS Nusantara Medika"
RS_TAGLINE    = "Melayani dengan Hati, Menyehatkan Negeri"
RS_ALAMAT     = "Jl. Kesehatan No. 17, Depok, Jawa Barat 16412"
RS_TELEPON    = "(0274) 512-8800"
RS_EMAIL      = "info@rsnusantaramedika.co.id"
RS_WEBSITE    = "www.rsnusantaramedika.co.id"
RS_AKREDITASI = "Paripurna — Komisi Akreditasi Rumah Sakit (KARS)"
RS_YOUTUBE    = "https://youtu.be/JmtX9BkJPTo?si=C20o2NXSguyMRDnr"
RS_FOUNDED    = "2003"
RS_BEDS       = "320 Tempat Tidur"
RS_TYPE       = "Rumah Sakit Umum Swasta Type B"
 
# ── DEMO ACCOUNTS ────────────────────────────────────────────────────────
USERS = {
    "admin@rsnm.id":    {"password": "admin123",   "nama": "Administrator",    "role": "Admin"},
    "reni@rsnm.id":     {"password": "reni2025",   "nama": "Reni Kusuma",      "role": "Customer Care"},
    "doni@rsnm.id":     {"password": "doni2025",   "nama": "Doni Prasetyo",    "role": "Customer Care"},
    "dr.hani@rsnm.id":  {"password": "dokter123",  "nama": "dr. Hani Kusuma",  "role": "Dokter"},
}
 
# ── SESSION STATE INIT ───────────────────────────────────────────────────
if "logged_in"        not in st.session_state: st.session_state.logged_in       = False
if "user_email"       not in st.session_state: st.session_state.user_email      = ""
if "user_nama"        not in st.session_state: st.session_state.user_nama       = ""
if "user_role"        not in st.session_state: st.session_state.user_role       = ""
if "auth_tab"         not in st.session_state: st.session_state.auth_tab        = "login"
if "selected_poli"    not in st.session_state: st.session_state.selected_poli   = None
if "reg_success"      not in st.session_state: st.session_state.reg_success     = None
if "last_tick"        not in st.session_state: st.session_state.last_tick       = time.time()
if "tick_count"       not in st.session_state: st.session_state.tick_count      = 0
 
if "poli_counters"    not in st.session_state:
    st.session_state.poli_counters = {
        "Poli Umum":      {"cs": 31, "dr": 24, "menunggu": 7},
        "Poli Gigi":      {"cs": 44, "dr": 38, "menunggu": 6},
        "Poli Anak":      {"cs": 19, "dr": 15, "menunggu": 4},
        "Poli Kandungan": {"cs": 11, "dr":  9, "menunggu": 2},
        "Poli Jiwa":      {"cs": 28, "dr": 25, "menunggu": 3},
        "Poli Bedah":     {"cs":  7, "dr":  5, "menunggu": 2},
        "Poli Mata":      {"cs": 22, "dr": 18, "menunggu": 4},
        "Poli THT":       {"cs": 16, "dr": 12, "menunggu": 4},
    }
 
if "total_pasien"     not in st.session_state: st.session_state.total_pasien    = 248
if "prev_total"       not in st.session_state: st.session_state.prev_total      = 248
if "daftar_hari_ini"  not in st.session_state:
    st.session_state.daftar_hari_ini = [
        {"no_antrian": "A-001", "nama": "D*** H***", "nik": "34**0001", "poli": "Poli Umum",      "jaminan": "BPJS",   "waktu": "07:32", "status": "Selesai"},
        {"no_antrian": "B-001", "nama": "E*** P***", "nik": "34**0002", "poli": "Poli Gigi",      "jaminan": "Umum",   "waktu": "07:45", "status": "Selesai"},
        {"no_antrian": "A-028", "nama": "F*** A***", "nik": "34**0003", "poli": "Poli Umum",      "jaminan": "BPJS",   "waktu": "08:01", "status": "Dalam Antrian"},
        {"no_antrian": "E-010", "nama": "G*** P***", "nik": "34**0004", "poli": "Poli Jiwa",      "jaminan": "Umum",   "waktu": "08:15", "status": "Dalam Antrian"},
        {"no_antrian": "D-009", "nama": "H*** L***", "nik": "34**0005", "poli": "Poli Kandungan", "jaminan": "BPJS",   "waktu": "08:22", "status": "Dalam Antrian"},
        {"no_antrian": "C-015", "nama": "I*** P***", "nik": "34**0006", "poli": "Poli Anak",      "jaminan": "BPJS",   "waktu": "08:40", "status": "Dalam Antrian"},
        {"no_antrian": "G-007", "nama": "J*** S***", "nik": "34**0007", "poli": "Poli Mata",      "jaminan": "Swasta", "waktu": "09:05", "status": "Dalam Antrian"},
    ]
 
# ── STATIC POLI META ─────────────────────────────────────────────────────
POLI_META = {
    "Poli Umum":      {"inisial":"PU","dokter":"dr. Hani Kusuma, Sp.PD","jam":"07:30 — 14:00","lokasi":"Gedung A, Lt.1, Ruang 104","cs_total":50,"dr_total":50,"estimasi":18,"status":"normal"},
    "Poli Gigi":      {"inisial":"PG","dokter":"drg. Siti Mardiana","jam":"08:00 — 13:00","lokasi":"Gedung A, Lt.1, Ruang 108","cs_total":50,"dr_total":50,"estimasi":55,"status":"padat"},
    "Poli Anak":      {"inisial":"PA","dokter":"dr. Rina Kartika, Sp.A","jam":"07:30 — 13:30","lokasi":"Gedung B, Lt.1, Ruang 201","cs_total":40,"dr_total":40,"estimasi":24,"status":"normal"},
    "Poli Kandungan": {"inisial":"KD","dokter":"dr. Dewi Andriani, Sp.OG","jam":"08:00 — 14:00","lokasi":"Gedung B, Lt.2, Ruang 215","cs_total":30,"dr_total":30,"estimasi":12,"status":"normal"},
    "Poli Jiwa":      {"inisial":"PJ","dokter":"dr. Arman Nugroho, Sp.KJ","jam":"08:00 — 12:00","lokasi":"Gedung C, Lt.1, Ruang 302","cs_total":30,"dr_total":30,"estimasi":40,"status":"penuh"},
    "Poli Bedah":     {"inisial":"BD","dokter":"dr. Budi Santoso, Sp.B","jam":"07:30 — 12:00","lokasi":"Gedung C, Lt.2, Ruang 316","cs_total":25,"dr_total":25,"estimasi":8,"status":"normal"},
    "Poli Mata":      {"inisial":"MT","dokter":"dr. Laila Putri, Sp.M","jam":"08:00 — 13:00","lokasi":"Gedung A, Lt.2, Ruang 210","cs_total":35,"dr_total":35,"estimasi":30,"status":"normal"},
    "Poli THT":       {"inisial":"TH","dokter":"dr. Hendra Wijaya, Sp.THT","jam":"08:00 — 14:00","lokasi":"Gedung A, Lt.2, Ruang 214","cs_total":30,"dr_total":30,"estimasi":20,"status":"normal"},
}
STATUS_META = {"normal":("Normal","pill-normal"),"padat":("Padat","pill-padat"),"penuh":("Penuh","pill-penuh")}
PREFIX_MAP  = {"Poli Umum":"A","Poli Gigi":"B","Poli Anak":"C","Poli Kandungan":"D","Poli Jiwa":"E","Poli Bedah":"F","Poli Mata":"G","Poli THT":"H"}
DUMMY_NAMES_CS = ["S*** D***","T*** M***","I*** P***","F*** A***","E*** P***","G*** P***","H*** L***"]
DUMMY_NAMES_DR = ["B*** S***","A*** W***","C*** M***","H*** K***","J*** P***","L*** R***"]
 
# ── LIVE UPDATE TICK (every ~60s) ────────────────────────────────────────
def do_live_tick():
    now = time.time()
    if now - st.session_state.last_tick >= 60:
        st.session_state.last_tick  = now
        st.session_state.tick_count += 1
        st.session_state.prev_total  = st.session_state.total_pasien
        new_pasien = random.randint(1, 4)
        st.session_state.total_pasien += new_pasien
        for poli in st.session_state.poli_counters:
            c = st.session_state.poli_counters[poli]
            meta = POLI_META[poli]
            if c["cs"] < meta["cs_total"] and random.random() > 0.35:
                c["cs"] += random.randint(0, 2)
                c["cs"]  = min(c["cs"], meta["cs_total"])
            if c["dr"] < c["cs"] and random.random() > 0.45:
                c["dr"] += random.randint(0, 1)
                c["menunggu"] = max(
                    0,
                    c["cs"] - c["dr"]
                )
 
def mask_name(name: str) -> str:
    parts = name.strip().split()
    masked = []
    for p in parts:
        if len(p) <= 1: masked.append(p)
        else: masked.append(p[0] + "*" * (len(p)-1))
    return " ".join(masked)
 
# ── BERITA KESEHATAN ─────────────────────────────────────────────────────
BERITA = [
    {"judul":"Kemenkes Luncurkan Program Skrining Kanker Gratis untuk 1 Juta Warga","sumber":"Kemenkes RI","tanggal":"29 Mei 2026","url":"https://www.kemkes.go.id","tag":"Kebijakan"},
    {"judul":"Waspada Lonjakan DBD di Musim Hujan: Ini Langkah Pencegahannya","sumber":"IDAI","tanggal":"27 Mei 2026","url":"https://www.idai.or.id","tag":"Penyakit"},
    {"judul":"Transformasi Digital RS Indonesia: SIMRS Nasional Ditarget 2026","sumber":"Kemenkes RI","tanggal":"25 Mei 2026","url":"https://www.kemkes.go.id","tag":"Digital"},
    {"judul":"Pentingnya Kesehatan Mental Pasca Pandemi bagi Remaja Indonesia","sumber":"WHO Indonesia","tanggal":"23 Mei 2026","url":"https://www.who.int/indonesia","tag":"Mental"},
    {"judul":"Indonesia Capai Target Eliminasi TBC 2026: Capaian dan Tantangan","sumber":"PDPI","tanggal":"20 Mei 2026","url":"https://www.klikpdpi.com","tag":"Penyakit"},
    {"judul":"Vaksinasi HPV Nasional Diperluas ke Seluruh Provinsi","sumber":"Kemenkes RI","tanggal":"18 Mei 2026","url":"https://www.kemkes.go.id","tag":"Vaksinasi"},
]
 
# ── GLOBAL CSS ───────────────────────────────────────────────────────────
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@300;400;500;600;700;800&family=Nunito+Sans:ital,wght@0,300;0,400;0,500;0,600;0,700;1,400&family=JetBrains+Mono:wght@400;500;600&display=swap');
 
html, body, [class*="css"] { font-family: 'Nunito Sans', sans-serif; }
 
/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #061a2e 0%, #0a2e28 55%, #061a2e 100%);
    border-right: 1px solid rgba(16,185,129,0.2);
}
section[data-testid="stSidebar"] > div { padding-top: 0; }
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span { color: #94a3b8 !important; font-family:'Nunito Sans',sans-serif !important; }
section[data-testid="stSidebar"] .stRadio > label { display: none; }
section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] { gap: 3px !important; display: flex; flex-direction: column; }
section[data-testid="stSidebar"] .stRadio label {
    background: transparent !important; border-radius: 10px !important;
    padding: 11px 16px !important; font-size: 15px !important; font-weight: 600 !important;
    color: #94a3b8 !important; transition: all 0.15s !important; border: 1px solid transparent !important;
}
section[data-testid="stSidebar"] .stRadio label:hover {
    background: rgba(16,185,129,0.12) !important; color: #6ee7b7 !important;
    border-color: rgba(16,185,129,0.25) !important;
}
section[data-testid="stSidebar"] .stRadio label[data-baseweb] {
    background: rgba(16,185,129,0.18) !important; color: #6ee7b7 !important;
    border-color: rgba(16,185,129,0.35) !important;
}
 
/* ── Main ── */
.main .block-container { padding-top: 1.5rem; padding-bottom: 3rem; max-width: 1440px; background: #eef7f5; }
.main { background: #eef7f5; }
#MainMenu, footer, header { visibility: hidden; }
div[data-testid="stDecoration"] { display: none; }
 
/* ── Metrics ── */
div[data-testid="metric-container"] {
    background: white; border: 1px solid #d1fae5;
    border-radius: 16px; padding: 20px 22px;
    box-shadow: 0 3px 14px rgba(16,185,129,0.08);
}
div[data-testid="metric-container"] label {
    font-family: 'Sora',sans-serif !important; font-size: 12px !important;
    font-weight: 700 !important; text-transform: uppercase; letter-spacing: 0.08em; color: #64748b !important;
}
div[data-testid="metric-container"] [data-testid="stMetricValue"] {
    font-family: 'Sora',sans-serif !important; font-size: 32px !important; font-weight: 800 !important;
    background: linear-gradient(135deg,#059669,#0891b2);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;
}
div[data-testid="metric-container"] [data-testid="stMetricDelta"] { font-size: 13px !important; font-family:'Nunito Sans',sans-serif !important; }
 
/* ── Buttons ── */
div.stButton > button {
    background: linear-gradient(135deg,#059669 0%,#0891b2 100%);
    color: white; border: none; border-radius: 12px;
    font-family: 'Sora',sans-serif; font-weight: 700; font-size: 15px;
    padding: 12px 24px; letter-spacing: 0.02em; transition: all 0.2s;
    box-shadow: 0 3px 12px rgba(16,185,129,0.35);
}
div.stButton > button:hover { transform: translateY(-2px); box-shadow: 0 8px 24px rgba(16,185,129,0.45); filter: brightness(1.07); }
div.stButton > button:active { transform: translateY(0); }
div.stButton > button[kind="secondary"] {
    background: white; color: #059669; border: 1.5px solid #6ee7b7; box-shadow: none;
}
div.stButton > button[kind="secondary"]:hover { background: #f0fdfa; border-color: #059669; box-shadow: 0 3px 10px rgba(16,185,129,0.15); }
 
/* ── Inputs ── */
div[data-testid="stTextInput"] input,
div[data-testid="stTextArea"] textarea,
div[data-testid="stDateInput"] input {
    border-radius: 12px !important; border: 1.5px solid #e2e8f0 !important;
    font-family: 'Nunito Sans',sans-serif !important; font-size: 15px !important;
    color: #0a2540 !important; background: white !important; padding: 11px 15px !important;
}
div[data-testid="stTextInput"] input:focus, div[data-testid="stTextArea"] textarea:focus {
    border-color: #059669 !important; box-shadow: 0 0 0 3px rgba(16,185,129,0.14) !important;
}
div[data-baseweb="select"] > div { border-radius: 12px !important; border: 1.5px solid #e2e8f0 !important; font-family:'Nunito Sans',sans-serif !important; font-size: 15px !important; }
label[data-testid="stWidgetLabel"] p { font-family:'Nunito Sans',sans-serif !important; font-size: 14px !important; font-weight: 700 !important; color: #374151 !important; }
 
/* ── Tabs ── */
div[data-testid="stTabs"] button {
    font-family: 'Sora',sans-serif !important; font-size: 14px !important;
    font-weight: 700 !important; color: #64748b !important;
    border-bottom: 2px solid transparent !important; padding: 10px 22px !important;
}
div[data-testid="stTabs"] button[aria-selected="true"] { color: #059669 !important; border-bottom: 2px solid #059669 !important; background: transparent !important; }
div[data-testid="stTabs"] button:hover { color: #059669 !important; background: rgba(16,185,129,0.06) !important; }
 
/* ── Component classes ── */
.pg-header {
    background: linear-gradient(130deg, #062030 0%, #0a3528 45%, #083648 100%);
    border-radius: 20px; padding: 30px 36px; margin-bottom: 28px;
    display: flex; align-items: center; gap: 20px; position: relative; overflow: hidden;
}
.pg-header::before { content:''; position:absolute; top:-50px; right:-40px; width:200px; height:200px; background:radial-gradient(circle,rgba(16,185,129,0.2) 0%,transparent 70%); border-radius:50%; }
.pg-header::after  { content:''; position:absolute; bottom:-40px; left:35%; width:160px; height:160px; background:radial-gradient(circle,rgba(8,145,178,0.15) 0%,transparent 70%); border-radius:50%; }
.pg-header-badge { width:56px; height:56px; background:rgba(16,185,129,0.22); border:1.5px solid rgba(110,231,183,0.35); border-radius:16px; display:flex; align-items:center; justify-content:center; font-family:'Sora',sans-serif; font-size:15px; font-weight:800; color:#6ee7b7; flex-shrink:0; position:relative; z-index:1; }
.pg-header-text { position:relative; z-index:1; }
.pg-header-title { font-family:'Sora',sans-serif; font-size:24px; font-weight:800; color:white; margin-bottom:5px; letter-spacing:-0.02em; }
.pg-header-sub   { font-size:14px; color:rgba(148,210,200,0.75); font-weight:500; }
 
.card { background:white; border:1px solid #d1fae5; border-radius:16px; padding:22px 26px; box-shadow:0 2px 12px rgba(16,185,129,0.06); margin-bottom:16px; }
.card-title { font-family:'Sora',sans-serif; font-size:16px; font-weight:700; color:#0a2540; margin-bottom:3px; letter-spacing:-0.01em; }
.card-sub   { font-size:13px; color:#64748b; margin-bottom:18px; }
.section-label { font-family:'Sora',sans-serif; font-size:11px; font-weight:800; text-transform:uppercase; letter-spacing:0.1em; color:#94a3b8; margin-bottom:14px; padding-bottom:8px; border-bottom:1.5px solid #f0fdfa; }
 
.pill-normal  { background:#d1fae5; color:#065f46; }
.pill-padat   { background:#fef3c7; color:#92400e; }
.pill-penuh   { background:#fee2e2; color:#991b1b; }
.pill-selesai { background:#d1fae5; color:#065f46; }
.pill-antrian { background:#dbeafe; color:#1e40af; }
 
.bq-box { border-radius:16px; padding:26px 22px; text-align:center; }
.bq-cs  { background:linear-gradient(135deg,#ecfdf5,#d1fae5); border:1.5px solid #6ee7b7; }
.bq-dr  { background:linear-gradient(135deg,#ecfeff,#cffafe); border:1.5px solid #67e8f9; }
.bq-label { font-family:'Sora',sans-serif; font-size:11px; font-weight:800; text-transform:uppercase; letter-spacing:0.1em; margin-bottom:10px; }
.bq-cs .bq-label { color:#047857; } .bq-dr .bq-label { color:#0e7490; }
.bq-num { font-family:'Sora',sans-serif; font-size:62px; font-weight:800; line-height:1; letter-spacing:-0.04em; }
.bq-cs .bq-num { color:#059669; } .bq-dr .bq-num { color:#0891b2; }
.bq-cap { font-size:12px; font-weight:600; margin-top:6px; }
.bq-cs .bq-cap { color:#34d399; } .bq-dr .bq-cap { color:#22d3ee; }
.bq-bar-track { height:6px; border-radius:99px; margin-top:14px; overflow:hidden; }
.bq-cs .bq-bar-track { background:#a7f3d0; } .bq-dr .bq-bar-track { background:#a5f3fc; }
.bq-bar-fill { height:6px; border-radius:99px; }
.bq-cs .bq-bar-fill { background:linear-gradient(90deg,#059669,#10b981); }
.bq-dr .bq-bar-fill { background:linear-gradient(90deg,#0891b2,#06b6d4); }
 
.info-row { display:flex; justify-content:space-between; align-items:center; padding:10px 0; border-bottom:1px solid #f8fafc; font-size:14px; }
.info-label { color:#64748b; font-weight:500; }
.info-val   { font-weight:700; color:#0a2540; font-family:'Sora',sans-serif; font-size:14px; }
 
.queue-item { display:flex; align-items:center; gap:12px; padding:11px 16px; border-radius:12px; margin-bottom:7px; font-size:14px; background:white; border:1.5px solid #e0f2f1; }
.queue-item.next-cs { background:linear-gradient(135deg,#f0fdfa,#ecfeff); border-color:#059669; }
.queue-item.next-dr { background:linear-gradient(135deg,#ecfeff,#f0f9ff); border-color:#0891b2; }
.queue-num  { font-family:'JetBrains Mono',monospace; font-size:14px; font-weight:600; width:62px; flex-shrink:0; }
.cs-num { color:#059669; } .dr-num { color:#0891b2; }
.queue-name { flex:1; color:#1e293b; font-weight:600; }
.queue-time { color:#94a3b8; font-size:12px; font-family:'JetBrains Mono',monospace; flex-shrink:0; }
.next-badge { font-size:10px; font-weight:800; letter-spacing:0.06em; padding:3px 9px; border-radius:99px; flex-shrink:0; }
.next-badge-cs { background:#d1fae5; color:#047857; }
.next-badge-dr { background:#cffafe; color:#0e7490; }
 
.act-row   { display:flex; gap:12px; padding:10px 0; border-bottom:1px solid #f8fafc; align-items:flex-start; }
.act-time  { font-family:'JetBrains Mono',monospace; font-size:12px; color:#94a3b8; flex-shrink:0; padding-top:1px; width:42px; }
.act-dot   { width:9px; height:9px; border-radius:50%; flex-shrink:0; margin-top:5px; }
.act-text  { font-size:14px; color:#374151; font-weight:600; flex:1; }
.act-meta  { font-size:12px; color:#94a3b8; margin-top:2px; }
 
.stat-bar-row   { display:flex; align-items:center; gap:12px; margin-bottom:12px; }
.stat-bar-label { font-size:13px; color:#64748b; width:110px; flex-shrink:0; font-weight:600; }
.stat-bar-track { flex:1; background:#e0f2f1; border-radius:99px; height:8px; }
.stat-bar-fill  { height:8px; border-radius:99px; }
.stat-bar-pct   { font-family:'JetBrains Mono',monospace; font-size:13px; font-weight:700; color:#0a2540; width:38px; text-align:right; }
 
.form-section-title { font-family:'Sora',sans-serif; font-size:12px; font-weight:800; text-transform:uppercase; letter-spacing:0.09em; color:#94a3b8; margin:22px 0 14px; padding-bottom:9px; border-bottom:1.5px solid #e0f2f1; }
 
.reg-info-panel { background:linear-gradient(155deg,#f0fdfa 0%,#ecfeff 100%); border:1.5px solid #99f6e4; border-radius:18px; padding:24px; }
.reg-info-title { font-family:'Sora',sans-serif; font-size:20px; font-weight:800; color:#0a2540; margin-bottom:3px; }
.reg-info-doc   { font-size:14px; color:#059669; font-weight:700; margin-bottom:18px; }
 
.success-wrap { background:linear-gradient(135deg,#f0fdfa 0%,#ecfeff 100%); border:2px solid #6ee7b7; border-radius:24px; padding:48px 36px; text-align:center; }
.success-title { font-family:'Sora',sans-serif; font-size:22px; font-weight:800; color:#065f46; margin-bottom:6px; }
.success-sub   { font-size:15px; color:#059669; margin-bottom:32px; }
.success-num-box { display:inline-block; background:linear-gradient(135deg,#059669,#0891b2); border-radius:20px; padding:24px 56px; margin-bottom:18px; }
.success-num   { font-family:'Sora',sans-serif; font-size:68px; font-weight:800; color:white; line-height:1; letter-spacing:-0.04em; }
.success-num-label { font-size:12px; font-weight:800; letter-spacing:0.12em; text-transform:uppercase; color:rgba(255,255,255,0.65); margin-top:5px; }
.success-est   { font-size:15px; color:#0d9488; font-weight:700; margin-top:14px; }
 
.pasien-table-header { display:grid; grid-template-columns:90px 1fr 150px 90px 75px 115px; gap:8px; padding:10px 18px; background:linear-gradient(135deg,#f0fdfa,#ecfeff); border-radius:12px; font-family:'Sora',sans-serif; font-size:11px; font-weight:800; color:#059669; text-transform:uppercase; letter-spacing:0.07em; margin-bottom:7px; }
.pasien-table-row    { display:grid; grid-template-columns:90px 1fr 150px 90px 75px 115px; gap:8px; align-items:center; padding:12px 18px; background:white; border:1.5px solid #e0f2f1; border-radius:12px; margin-bottom:7px; font-size:14px; transition:box-shadow 0.15s; }
.pasien-table-row:hover { box-shadow:0 4px 16px rgba(16,185,129,0.12); }
.row-antrian { font-family:'JetBrains Mono',monospace; font-size:14px; font-weight:700; color:#059669; }
.row-nama    { font-weight:700; color:#0a2540; }
.row-nik     { font-size:12px; color:#94a3b8; margin-top:2px; font-family:'JetBrains Mono',monospace; }
.avatar-circle { width:34px; height:34px; border-radius:50%; background:linear-gradient(135deg,#d1fae5,#cffafe); display:inline-flex; align-items:center; justify-content:center; font-family:'Sora',sans-serif; font-size:12px; font-weight:800; color:#047857; flex-shrink:0; vertical-align:middle; margin-right:10px; }
 
/* ── Login page ── */
.login-outer { min-height: 100vh; display: flex; align-items: center; justify-content: center; background: linear-gradient(135deg, #061a2e 0%, #0a3528 50%, #083648 100%); }
.login-card  { background: white; border-radius: 24px; padding: 48px 44px; width: 100%; max-width: 440px; box-shadow: 0 32px 80px rgba(0,0,0,0.35); }
.login-logo  { display: flex; align-items: center; gap: 14px; margin-bottom: 32px; }
.login-logo-badge { width: 52px; height: 52px; background: linear-gradient(135deg,#059669,#0891b2); border-radius: 15px; display: flex; align-items: center; justify-content: center; font-family:'Sora',sans-serif; font-size: 22px; font-weight: 800; color: white; flex-shrink: 0; }
.login-rs-name  { font-family:'Sora',sans-serif; font-size: 18px; font-weight: 800; color: #0a2540; line-height: 1.2; }
.login-rs-label { font-size: 12px; color: #64748b; font-weight: 500; }
.login-title { font-family:'Sora',sans-serif; font-size: 26px; font-weight: 800; color: #0a2540; margin-bottom: 6px; letter-spacing: -0.02em; }
.login-sub   { font-size: 14px; color: #64748b; margin-bottom: 28px; }
.login-divider { height:1px; background:linear-gradient(90deg,transparent,#e2e8f0,transparent); margin: 24px 0; }
.demo-chip { display: inline-flex; align-items: center; gap: 6px; background: #f0fdfa; border: 1.5px solid #a7f3d0; border-radius: 8px; padding: 6px 12px; font-size: 12px; font-weight: 700; color: #059669; margin: 3px; cursor: default; }
 
/* ── Profile RS ── */
.rs-hero { background: linear-gradient(130deg, #062030 0%, #0a3528 45%, #083648 100%); border-radius: 20px; padding: 40px 44px; color: white; margin-bottom: 24px; position: relative; overflow: hidden; }
.rs-hero::before { content:''; position:absolute; top:-60px; right:-60px; width:220px; height:220px; background:radial-gradient(circle,rgba(16,185,129,0.2) 0%,transparent 70%); border-radius:50%; }
.rs-hero::after  { content:''; position:absolute; bottom:-50px; left:40%; width:180px; height:180px; background:radial-gradient(circle,rgba(8,145,178,0.15) 0%,transparent 70%); border-radius:50%; }
.rs-hero-title   { font-family:'Sora',sans-serif; font-size: 32px; font-weight: 800; letter-spacing:-0.02em; margin-bottom:6px; position:relative; z-index:1; }
.rs-hero-tagline { font-size: 16px; color: rgba(148,210,200,0.8); font-style: italic; position:relative; z-index:1; margin-bottom:20px; }
.rs-stat-pill    { display: inline-flex; align-items:center; gap: 8px; background: rgba(255,255,255,0.1); border: 1px solid rgba(255,255,255,0.2); border-radius: 99px; padding: 6px 16px; font-size: 13px; font-weight: 600; color: white; margin-right:8px; margin-top:4px; }
 
.berita-card { background: white; border: 1.5px solid #d1fae5; border-radius: 14px; padding: 18px 20px; margin-bottom: 10px; transition: all 0.15s; cursor: pointer; }
.berita-card:hover { box-shadow: 0 6px 20px rgba(16,185,129,0.12); transform: translateY(-2px); border-color:#059669; }
.berita-tag    { display:inline-block; font-size:11px; font-weight:800; text-transform:uppercase; letter-spacing:0.07em; padding:3px 10px; border-radius:99px; background:#d1fae5; color:#065f46; margin-bottom:8px; }
.berita-judul  { font-family:'Sora',sans-serif; font-size:15px; font-weight:700; color:#0a2540; margin-bottom:6px; line-height:1.4; }
.berita-meta   { font-size:12px; color:#94a3b8; font-weight:500; }
 
.yt-embed-wrap { border-radius: 16px; overflow: hidden; border: 2px solid #6ee7b7; box-shadow: 0 8px 32px rgba(16,185,129,0.15); }
 
.live-badge { display:inline-flex; align-items:center; gap:6px; background:#fee2e2; border:1.5px solid #fca5a5; border-radius:99px; padding:4px 12px; font-size:12px; font-weight:800; color:#dc2626; letter-spacing:0.04em; }
.live-dot { width:8px; height:8px; border-radius:50%; background:#dc2626; animation: pulse-red 1.2s ease-in-out infinite; }
@keyframes pulse-red { 0%,100%{opacity:1;transform:scale(1)} 50%{opacity:0.5;transform:scale(0.8)} }
 
.empty-state { background:white; border:2px dashed #b2dfdb; border-radius:20px; padding:68px 32px; text-align:center; }
.empty-icon  { font-family:'Sora',sans-serif; font-size:42px; font-weight:800; color:#99f6e4; margin-bottom:14px; }
.empty-text  { font-family:'Sora',sans-serif; font-size:16px; font-weight:700; color:#374151; margin-bottom:6px; }
.empty-sub   { font-size:14px; color:#94a3b8; }
 
/* ── Login full-page override ── */
.login-page-bg { position:fixed; inset:0; background:linear-gradient(135deg,#062030 0%,#0a3528 50%,#083648 100%); z-index:0; }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)
 
# ════════════════════════════════════════════════════════════════
# LOGIN / SIGNUP PAGE
# ════════════════════════════════════════════════════════════════
def show_auth_page():
    # hide sidebar on login
    st.markdown("""
    <style>
    section[data-testid="stSidebar"] { display: none !important; }
    .main .block-container { max-width: 520px !important; margin: 0 auto !important; padding-top: 3rem !important; }
    .main { background: linear-gradient(135deg, #062030 0%, #0a3528 50%, #083648 100%) !important; min-height: 100vh; }
    </style>
    """, unsafe_allow_html=True)
 
    # Logo + card top
    st.markdown(f"""
    <div style="text-align:center; margin-bottom: 24px;">
        <div style="display:inline-flex;align-items:center;gap:14px;margin-bottom:8px">
            <div style="width:56px;height:56px;background:linear-gradient(135deg,#059669,#0891b2);border-radius:16px;display:flex;align-items:center;justify-content:center;font-family:'Sora',sans-serif;font-size:24px;font-weight:800;color:white">+</div>
            <div style="text-align:left">
                <div style="font-family:'Sora',sans-serif;font-size:22px;font-weight:800;color:white;line-height:1.1">{RS_NAME}</div>
                <div style="font-size:13px;color:rgba(148,210,200,0.7);font-style:italic">{RS_TAGLINE}</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
 
    # White card
    with st.container():
        st.markdown('<div style="background:white;border-radius:24px;padding:36px 40px;box-shadow:0 32px 80px rgba(0,0,0,0.4);">', unsafe_allow_html=True)
 
        # Tab switch
        col_l, col_r = st.columns(2)
        with col_l:
            if st.button("Masuk", use_container_width=True,
                         type="primary" if st.session_state.auth_tab == "login" else "secondary"):
                st.session_state.auth_tab = "login"; st.rerun()
        with col_r:
            if st.button("Daftar Akun", use_container_width=True,
                         type="primary" if st.session_state.auth_tab == "signup" else "secondary"):
                st.session_state.auth_tab = "signup"; st.rerun()
 
        st.markdown("<div style='height:22px'></div>", unsafe_allow_html=True)
 
        # ── LOGIN ──
        if st.session_state.auth_tab == "login":
            st.markdown('<div style="font-family:\'Sora\',sans-serif;font-size:22px;font-weight:800;color:#0a2540;margin-bottom:4px">Selamat Datang</div>', unsafe_allow_html=True)
            st.markdown('<div style="font-size:14px;color:#64748b;margin-bottom:24px">Masuk ke SIMRS Customer Care</div>', unsafe_allow_html=True)
 
            email    = st.text_input("Email", placeholder="nama@rsnm.id", key="li_email")
            password = st.text_input("Password", type="password", placeholder="Password Anda", key="li_pass")
            st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)
 
            if st.button("Masuk ke Sistem", use_container_width=True):
                email = email.strip().lower()

                if email in USERS and USERS[email]["password"] == password:
                    st.session_state.logged_in  = True
                    st.session_state.user_email = email
                    st.session_state.user_nama  = USERS[email]["nama"]
                    st.session_state.user_role  = USERS[email]["role"]
                    st.rerun()
                else:
                    st.error("Email atau password salah. Coba lagi.")
 
            st.markdown("""
            <div style="height:1px;background:linear-gradient(90deg,transparent,#e2e8f0,transparent);margin:22px 0"></div>
            <div style="font-size:13px;font-weight:700;color:#64748b;margin-bottom:10px">Akun demo tersedia:</div>
            """, unsafe_allow_html=True)
            for email_d, info in USERS.items():
                st.markdown(f'<span class="demo-chip">{info["role"]} &mdash; {email_d}</span>', unsafe_allow_html=True)
            st.markdown(f'<div style="font-size:12px;color:#94a3b8;margin-top:8px">Password demo: <code style="background:#f0fdfa;color:#059669;padding:2px 6px;border-radius:4px">admin123</code> / <code style="background:#f0fdfa;color:#059669;padding:2px 6px;border-radius:4px">reni2025</code> dll.</div>', unsafe_allow_html=True)
 
        # ── SIGN UP ──
        else:
            st.markdown('<div style="font-family:\'Sora\',sans-serif;font-size:22px;font-weight:800;color:#0a2540;margin-bottom:4px">Buat Akun Baru</div>', unsafe_allow_html=True)
            st.markdown('<div style="font-size:14px;color:#64748b;margin-bottom:24px">Pendaftaran akun staf baru</div>', unsafe_allow_html=True)
 
            su_nama  = st.text_input("Nama Lengkap", placeholder="Nama sesuai identitas", key="su_nama")
            su_email = st.text_input("Email Institusi", placeholder="nama@rsnm.id", key="su_email")
            su_role  = st.selectbox("Role / Jabatan", ["Pilih...", "Customer Care", "Admin", "Dokter", "Perawat"], key="su_role")
            su_pass  = st.text_input("Password", type="password", placeholder="Minimal 8 karakter", key="su_pass")
            su_pass2 = st.text_input("Konfirmasi Password", type="password", placeholder="Ulangi password", key="su_pass2")
            st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)
 
            if st.button("Daftarkan Akun", use_container_width=True):
                su_email = su_email.strip().lower()
                errors = []
                if not su_nama.strip():                 errors.append("Nama wajib diisi.")
                if "@" not in su_email:                 errors.append("Format email tidak valid.")
                if su_email in USERS:                   errors.append("Email sudah terdaftar.")
                if su_role == "Pilih...":               errors.append("Role wajib dipilih.")
                if len(su_pass) < 8:                    errors.append("Password minimal 8 karakter.")
                if su_pass != su_pass2:                 errors.append("Konfirmasi password tidak cocok.")
                if errors:
                    for e in errors: st.error(e)
                else:
                    USERS[su_email] = {"password": su_pass, "nama": su_nama.strip(), "role": su_role}
                    USER_FILE = "users.json"
                    if os.path.exists(USER_FILE):
                        try:
                            with open(USER_FILE, "r") as f:
                                USERS.update(json.load(f))
                        except:
                            pass
                    with open(USER_FILE, "w") as f:
                        json.dump(USERS, f, indent=4)
                    st.success(f"Akun untuk {su_nama} berhasil dibuat. Silakan masuk.")
                    st.session_state.auth_tab = "login"
                    st.rerun()
 
        st.markdown("</div>", unsafe_allow_html=True)
 
# ════════════════════════════════════════════════════════════════
# CHECK LOGIN
# ════════════════════════════════════════════════════════════════
if not st.session_state.logged_in:
    show_auth_page()
    st.stop()
 
# ── LIVE TICK ────────────────────────────────────────────────────
do_live_tick()
 
# ════════════════════════════════════════════════════════════════
# SIDEBAR (authenticated)
# ════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown(f"""
    <div style="padding:28px 20px 18px;">
        <div style="display:flex;align-items:center;gap:12px;margin-bottom:26px">
            <div style="width:44px;height:44px;background:linear-gradient(135deg,#059669,#0891b2);border-radius:13px;display:flex;align-items:center;justify-content:center;font-family:'Sora',sans-serif;font-size:20px;font-weight:800;color:white;flex-shrink:0">+</div>
            <div>
                <div style="font-family:'Sora',sans-serif;font-size:14px;font-weight:800;color:white;line-height:1.2">{RS_NAME}</div>
                <div style="font-size:11px;color:rgba(148,210,200,0.65);font-weight:500">SIMRS Customer Care</div>
            </div>
        </div>
        <div style=" height:2px; background:linear-gradient( 90deg, #10b981, #6ee7b7, transparent ); margin-bottom:20px; box-shadow:0 0 10px rgba(16,185,129,0.7); "></div>
        <div style="font-family:'Sora',sans-serif;font-size:10px;font-weight:800;letter-spacing:0.12em;color:rgba(148,210,200,0.45);text-transform:uppercase;margin-bottom:10px;padding-left:4px">Menu Utama</div>
    </div>
    """, unsafe_allow_html=True)
 
    page = st.radio("nav", ["Dashboard", "Antrian Poli", "Daftar Pasien", "Live Chat", "Tiket Pengaduan", "Survei Kepuasan", "Laporan Analitik", "Profil Rumah Sakit"], label_visibility="collapsed")

    now_str   = datetime.now().strftime("%H:%M")
    today_str = date.today().strftime("%d %b %Y")
    role_color = {"Admin":"#f59e0b","Customer Care":"#6ee7b7","Dokter":"#67e8f9","Perawat":"#c4b5fd"}.get(st.session_state.user_role,"#6ee7b7")
 
    st.markdown(f"""
    <div style="padding:16px 20px 16px;">
        <div style=" height:2px; background:linear-gradient( 90deg, #10b981, #6ee7b7, transparent ); margin-bottom:20px; box-shadow:0 0 10px rgba(16,185,129,0.7); "></div>
        <div style="font-family:'JetBrains Mono',monospace;font-size:24px;font-weight:600;color:white;letter-spacing:-0.02em">{now_str}</div>
        <div style="font-size:12px;color:rgba(148,210,200,0.55);margin-bottom:16px">{today_str}</div>
        <div style="background:rgba(16,185,129,0.13);border:1px solid rgba(16,185,129,0.28);border-radius:12px;padding:14px">
            <div style="font-size:11px;color:rgba(148,210,200,0.55);font-weight:700;text-transform:uppercase;letter-spacing:0.05em;margin-bottom:5px">Pengguna Aktif</div>
            <div style="font-family:'Sora',sans-serif;font-size:15px;font-weight:700;color:white">{st.session_state.user_nama}</div>
            <div style="font-size:12px;margin-top:3px">
                <span style="background:rgba(255,255,255,0.1);color:{role_color};border-radius:99px;padding:2px 10px;font-size:11px;font-weight:700">{st.session_state.user_role}</span>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
 
    if st.button("Keluar", use_container_width=True, type="secondary"):
        for k in ["logged_in","user_email","user_nama","user_role"]:
            st.session_state[k] = "" if k != "logged_in" else False
        st.rerun()
 
# ── Poli data (merged static + live counters) ─────────────────────
def get_poli_data():
    result = {}
    for poli, meta in POLI_META.items():
        c = st.session_state.poli_counters[poli]
        result[poli] = {**meta, "cs_sekarang": c["cs"], "dr_sekarang": c["dr"], "menunggu": c["menunggu"]}
    return result
 
POLI_DATA = get_poli_data()
 
# ════════════════════════════════════════════════════════════════
# PAGE: DASHBOARD
# ════════════════════════════════════════════════════════════════
if page == "Dashboard":
    do_live_tick()
 
    st.markdown("""
    <div class="pg-header">
        <div class="pg-header-badge">DB</div>
        <div class="pg-header-text">
            <div class="pg-header-title">Dashboard Customer Care</div>
            <div class="pg-header-sub">Ringkasan performa layanan pasien hari ini secara real-time</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
 
    # Live badge + auto-refresh
    delta_pasien = st.session_state.total_pasien - st.session_state.prev_total
    col_live, _ = st.columns([1, 3])
    with col_live:
        st.markdown(f"""
        <div style="display:flex;align-items:center;gap:10px;margin-bottom:18px">
            <span class="live-badge"><span class="live-dot"></span>LIVE</span>
            <span style="font-size:13px;color:#64748b;font-weight:600">Update otomatis setiap 60 detik</span>
        </div>
        """, unsafe_allow_html=True)
 
    # Metrics
    c1, c2, c3, c4 = st.columns(4)
    with c1: st.metric("Pasien Terdaftar", str(st.session_state.total_pasien), f"+{delta_pasien} menit ini")
    with c2: st.metric("Antrian Aktif", str(sum(d["menunggu"] for d in POLI_DATA.values())), "Semua poli")
    with c3: st.metric("Tiket Pengaduan", "7", "2 belum direspons")
    with c4: st.metric("Rating Kepuasan", "4.6 / 5.0", "+0.2 bulan ini")
 
    st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)
    col_main, col_side = st.columns([1.65, 1])
 
    with col_main:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="card-title">Status Antrean Semua Poli</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-sub">Antrian CS dan Dokter diperbarui secara live</div>', unsafe_allow_html=True)
        cols = st.columns(2)
        for i, (poli, data) in enumerate(POLI_DATA.items()):
            with cols[i % 2]:
                sl, sc = STATUS_META[data["status"]]
                pct_cs = int(data["cs_sekarang"] / data["cs_total"] * 100)
                pct_dr = int(data["dr_sekarang"] / data["dr_total"] * 100)
                st.markdown(f"""
                <div style="background:white;border:1.5px solid #d1fae5;border-radius:15px;padding:18px 20px;margin-bottom:14px">
                    <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:14px">
                        <div style="display:flex;align-items:center;gap:10px">
                            <div style="width:38px;height:38px;border-radius:10px;background:linear-gradient(135deg,#d1fae5,#cffafe);display:flex;align-items:center;justify-content:center;font-family:'Sora',sans-serif;font-size:12px;font-weight:800;color:#047857">{data['inisial']}</div>
                            <span style="font-family:'Sora',sans-serif;font-size:15px;font-weight:800;color:#0a2540">{poli}</span>
                        </div>
                        <span class="pill-{data['status']}" style="font-size:11px;font-weight:800;padding:3px 10px;border-radius:99px">{sl}</span>
                    </div>
                    <div style="display:grid;grid-template-columns:1fr 1fr;gap:9px;margin-bottom:11px">
                        <div style="background:#f0fdfa;border:1.5px solid #a7f3d0;border-radius:11px;padding:11px;text-align:center">
                            <div style="font-size:10px;font-weight:800;color:#047857;letter-spacing:0.07em;text-transform:uppercase;margin-bottom:4px">CS</div>
                            <div style="font-family:'Sora',sans-serif;font-size:28px;font-weight:800;color:#059669;line-height:1">{data['cs_sekarang']}</div>
                            <div style="font-size:10px;color:#6ee7b7;margin-top:2px">dari {data['cs_total']}</div>
                        </div>
                        <div style="background:#ecfeff;border:1.5px solid #a5f3fc;border-radius:11px;padding:11px;text-align:center">
                            <div style="font-size:10px;font-weight:800;color:#0e7490;letter-spacing:0.07em;text-transform:uppercase;margin-bottom:4px">Dokter</div>
                            <div style="font-family:'Sora',sans-serif;font-size:28px;font-weight:800;color:#0891b2;line-height:1">{data['dr_sekarang']}</div>
                            <div style="font-size:10px;color:#67e8f9;margin-top:2px">dari {data['dr_total']}</div>
                        </div>
                    </div>
                    <div style="display:flex;justify-content:space-between;font-size:13px;color:#64748b">
                        <span>Estimasi: <b style="color:#0a2540;font-family:'JetBrains Mono',monospace">{data['estimasi']} mnt</b></span>
                        <span>Menunggu: <b style="color:#059669;font-family:'JetBrains Mono',monospace">{data['menunggu']}</b></span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
        st.markdown(
        """
        <div class="card">
        <div class="card-title">
        Tren Antrean Hari Ini
        </div>
        <div class="card-sub">
        Monitoring jumlah antrean seluruh poli
        </div>
        """,
        unsafe_allow_html=True
    )

        chart_data = pd.DataFrame({
        "Jam": [
            "07:00",
            "08:00",
            "09:00",
            "10:00",
            "11:00",
            "12:00"
        ],
        "Jumlah": [
            15,
            42,
            55,
            38,
            29,
            17
        ]
    })

        st.line_chart(
            chart_data.set_index("Jam")
    )

        st.markdown("</div>", unsafe_allow_html=True)
 
    with col_side:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="card-title">Distribusi Kepuasan</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-sub">183 survei bulan ini</div>', unsafe_allow_html=True)
        for label, pct, color in [("Sangat Puas",72,"#059669"),("Puas",18,"#0d9488"),("Netral",6,"#94a3b8"),("Tidak Puas",4,"#ef4444")]:
            st.markdown(f"""<div class="stat-bar-row"><div class="stat-bar-label">{label}</div><div class="stat-bar-track"><div class="stat-bar-fill" style="width:{pct}%;background:{color}"></div></div><div class="stat-bar-pct">{pct}%</div></div>""", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
 
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="card-title">Aktivitas Terkini</div>', unsafe_allow_html=True)
        activities = [
            ("10:42","#059669","Tiket #TK-091 diselesaikan","Poli Umum — Reni"),
            ("10:38","#0891b2","Sesi live chat berakhir","Durasi 8 menit"),
            ("10:15","#ef4444","Pengaduan baru masuk","Poli Gigi — Prioritas Tinggi"),
            ("09:58","#f59e0b","Survei 5 bintang masuk","Poli Anak"),
            ("09:44","#0d9488","14 pasien baru terdaftar","Semua poli"),
            ("09:30","#059669","Tiket #TK-089 selesai","Poli Bedah"),
        ]
        for act in activities:
            st.markdown(f"""<div class="act-row"><div class="act-time">{act[0]}</div><div class="act-dot" style="background:{act[1]}"></div><div><div class="act-text">{act[2]}</div><div class="act-meta">{act[3]}</div></div></div>""", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
 
# ════════════════════════════════════════════════════════════════
# PAGE: ANTRIAN POLI
# ════════════════════════════════════════════════════════════════
elif page == "Antrian Poli":
    st.markdown("""
    <div class="pg-header">
        <div class="pg-header-badge">AQ</div>
        <div class="pg-header-text">
            <div class="pg-header-title">Monitor Antrian per Poli</div>
            <div class="pg-header-sub">Pilih poli untuk melihat antrian CS dan Dokter secara terpisah dan live</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
 
    col_list, col_detail = st.columns([1, 1.55])
 
    with col_list:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-label">Daftar Poli Aktif</div>', unsafe_allow_html=True)
        for poli, data in POLI_DATA.items():
            sl, sc = STATUS_META[data["status"]]
            is_active = (st.session_state.selected_poli == poli)
            ec = "#ef4444" if data["status"]=="penuh" else "#f59e0b" if data["status"]=="padat" else "#059669"
            ca, cb = st.columns([4, 1])
            with ca:
                if st.button(poli, key=f"poli_{poli}", use_container_width=True, type="primary" if is_active else "secondary"):
                    st.session_state.selected_poli = poli; st.rerun()
            with cb:
                st.markdown(f'<div style="padding:9px 0;font-family:\'JetBrains Mono\',monospace;font-size:13px;font-weight:700;color:{ec};text-align:right">{data["estimasi"]}m</div>', unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
 
    with col_detail:
        if not st.session_state.selected_poli:
            st.markdown("""<div class="empty-state"><div class="empty-icon">&#9675;</div><div class="empty-text">Pilih poli di sebelah kiri</div><div class="empty-sub">Klik salah satu poli untuk melihat<br>detail antrian CS dan Dokter</div></div>""", unsafe_allow_html=True)
        else:
            poli = st.session_state.selected_poli
            data = POLI_DATA[poli]
            sl, sc = STATUS_META[data["status"]]
            pct_cs = int(data["cs_sekarang"] / data["cs_total"] * 100)
            pct_dr = int(data["dr_sekarang"] / data["dr_total"] * 100)
            gap    = data["cs_sekarang"] - data["dr_sekarang"]
 
            st.markdown(f"""
            <div style="background:linear-gradient(130deg,#062030 0%,#0a3528 50%,#083648 100%);border-radius:18px 18px 0 0;padding:22px 26px;color:white">
                <div style="display:flex;align-items:center;justify-content:space-between">
                    <div>
                        <div style="display:flex;align-items:center;gap:10px;margin-bottom:4px">
                            <div style="width:40px;height:40px;background:rgba(16,185,129,0.22);border:1.5px solid rgba(110,231,183,0.3);border-radius:11px;display:flex;align-items:center;justify-content:center;font-family:'Sora',sans-serif;font-size:13px;font-weight:800;color:#6ee7b7">{data['inisial']}</div>
                            <div style="font-family:'Sora',sans-serif;font-size:22px;font-weight:800;color:white">{poli}</div>
                        </div>
                        <div style="font-size:14px;color:rgba(148,210,200,0.8);font-weight:600">{data['dokter']}</div>
                    </div>
                    <span class="pill-{data['status']}" style="font-size:12px;font-weight:800;padding:4px 14px;border-radius:99px">{sl}</span>
                </div>
            </div>
            <div style="background:white;border:1.5px solid #d1fae5;border-top:none;border-radius:0 0 18px 18px;padding:18px 26px;margin-bottom:16px">
                <div class="info-row"><span class="info-label">Jam Layanan</span><span class="info-val">{data['jam']}</span></div>
                <div class="info-row"><span class="info-label">Lokasi</span><span class="info-val" style="font-size:13px">{data['lokasi']}</span></div>
                <div class="info-row" style="border:none"><span class="info-label">Estimasi Tunggu</span><span class="info-val" style="color:#d97706">{data['estimasi']} menit</span></div>
            </div>
            """, unsafe_allow_html=True)
 
            c_cs, c_dr = st.columns(2)
            with c_cs:
                st.markdown(f"""
                <div class="bq-box bq-cs">
                    <div class="bq-label">Antrian CS</div>
                    <div class="bq-num">{data['cs_sekarang']}</div>
                    <div class="bq-cap">dari {data['cs_total']} kuota &nbsp;&middot;&nbsp; {pct_cs}%</div>
                    <div class="bq-bar-track"><div class="bq-bar-fill" style="width:{pct_cs}%"></div></div>
                    <div style="font-size:13px;color:#047857;font-weight:700;margin-top:14px">Menunggu CS: {data['menunggu']} orang</div>
                </div>
                """, unsafe_allow_html=True)
            with c_dr:
                st.markdown(f"""
                <div class="bq-box bq-dr">
                    <div class="bq-label">Antrian Dokter</div>
                    <div class="bq-num">{data['dr_sekarang']}</div>
                    <div class="bq-cap">dari {data['dr_total']} kuota &nbsp;&middot;&nbsp; {pct_dr}%</div>
                    <div class="bq-bar-track"><div class="bq-bar-fill" style="width:{pct_dr}%"></div></div>
                    <div style="font-size:13px;color:#0e7490;font-weight:700;margin-top:14px">Selisih CS&rarr;Dokter: {gap} orang</div>
                </div>
                """, unsafe_allow_html=True)
 
            st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
            tab_cs, tab_dr = st.tabs(["Menunggu CS", "Menunggu Dokter"])
 
            with tab_cs:
                st.markdown('<div style="font-size:13px;color:#64748b;margin-bottom:12px;font-weight:600">Pasien menunggu dipanggil petugas CS</div>', unsafe_allow_html=True)
                for j in range(min(data["menunggu"], len(DUMMY_NAMES_CS))):
                    num  = f"A-{(data['cs_sekarang']+j+1):03d}"
                    t    = (datetime.now()-timedelta(minutes=random.randint(2,25))).strftime("%H:%M")
                    cls  = "queue-item next-cs" if j==0 else "queue-item"
                    badge= '<span class="next-badge next-badge-cs">BERIKUTNYA</span>' if j==0 else ""
                    st.markdown(f'<div class="{cls}"><div class="queue-num cs-num">{num}</div><div class="queue-name">{DUMMY_NAMES_CS[j]}</div><div class="queue-time">{t}</div>{badge}</div>', unsafe_allow_html=True)
 
            with tab_dr:
                st.markdown('<div style="font-size:13px;color:#64748b;margin-bottom:12px;font-weight:600">Pasien selesai CS, menunggu masuk ruang dokter</div>', unsafe_allow_html=True)
                if gap <= 0:
                    st.markdown('<div style="background:#f0fdfa;border:1.5px solid #6ee7b7;border-radius:12px;padding:20px;text-align:center;font-size:14px;color:#047857;font-weight:700">Tidak ada antrean. Semua pasien CS telah masuk ke dokter.</div>', unsafe_allow_html=True)
                else:
                    for j in range(min(gap, len(DUMMY_NAMES_DR))):
                        num  = f"A-{(data['dr_sekarang']+j+1):03d}"
                        t    = (datetime.now()-timedelta(minutes=random.randint(5,40))).strftime("%H:%M")
                        cls  = "queue-item next-dr" if j==0 else "queue-item"
                        badge= '<span class="next-badge next-badge-dr">BERIKUTNYA</span>' if j==0 else ""
                        st.markdown(f'<div class="{cls}"><div class="queue-num dr-num">{num}</div><div class="queue-name">{DUMMY_NAMES_DR[j]}</div><div class="queue-time">{t}</div>{badge}</div>', unsafe_allow_html=True)
 
# ════════════════════════════════════════════════════════════════
# PAGE: DAFTAR PASIEN
# ════════════════════════════════════════════════════════════════
elif page == "Daftar Pasien":
    st.markdown("""
    <div class="pg-header">
        <div class="pg-header-badge">REG</div>
        <div class="pg-header-text">
            <div class="pg-header-title">Pendaftaran Pasien</div>
            <div class="pg-header-sub">Daftarkan pasien baru dan pantau kunjungan hari ini</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
 
    tab_form, tab_list = st.tabs(["Daftar Pasien Baru", "Daftar Pasien Hari Ini"])
 
    with tab_form:
        if st.session_state.reg_success:
            reg = st.session_state.reg_success
            est = POLI_META.get(reg["poli"],{}).get("estimasi", 15)
            st.markdown(f"""
            <div class="success-wrap">
                <div class="success-title">Pendaftaran Berhasil</div>
                <div class="success-sub">{reg['nama_masked']} telah terdaftar di {reg['poli']}</div>
                <div><div class="success-num-box"><div class="success-num">{reg['no_antrian']}</div><div class="success-num-label">Nomor Antrian</div></div></div>
                <div class="success-est">Estimasi dipanggil CS: sekitar {est} menit</div>
            </div>
            """, unsafe_allow_html=True)
            st.markdown("<div style='height:22px'></div>", unsafe_allow_html=True)
            if st.button("Daftarkan Pasien Lain"):
                st.session_state.reg_success = None; st.rerun()
        else:
            col_f, col_inf = st.columns([1.35, 1])
            with col_f:
                st.markdown('<div class="card">', unsafe_allow_html=True)
                st.markdown('<div class="form-section-title">Data Identitas Pasien</div>', unsafe_allow_html=True)
                r1a, r1b = st.columns(2)
                with r1a: nama     = st.text_input("Nama Lengkap", placeholder="Nama sesuai KTP")
                with r1b: nik      = st.text_input("Nomor NIK", placeholder="16 digit")
                r2a, r2b = st.columns(2)
                with r2a: tgl_lhr  = st.date_input("Tanggal Lahir", value=date(1990,1,1))
                with r2b: jk       = st.selectbox("Jenis Kelamin", ["Pilih...","Laki-laki","Perempuan"])
                no_hp = st.text_input("Nomor HP / WhatsApp", placeholder="08xx-xxxx-xxxx")
                st.markdown('<div class="form-section-title">Data Kunjungan</div>', unsafe_allow_html=True)
                r3a, r3b = st.columns(2)
                with r3a: poli_sel = st.selectbox("Pilih Poli", ["Pilih poli..."]+list(POLI_META.keys()))
                with r3b: jaminan  = st.selectbox("Jenis Jaminan", ["Pilih...","BPJS Kesehatan","Asuransi Swasta","Umum / Mandiri"])
                if jaminan == "BPJS Kesehatan":
                    st.text_input("Nomor Kartu BPJS", placeholder="13 digit")
                keluhan = st.text_area("Keluhan Utama", placeholder="Keluhan atau alasan kunjungan...", height=88)
                st.markdown("</div>", unsafe_allow_html=True)
                st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
 
                if st.button("Daftarkan Sekarang", use_container_width=True):
                    errors=[]
                    if not nama.strip():            errors.append("Nama lengkap wajib diisi.")
                    if not nik.isdigit():           errors.append("NIK hanya boleh berisi angka.")
                    elif len(nik) != 16:            errors.append("NIK harus tepat 16 digit.")
                    if jk == "Pilih.":              errors.append("Jenis kelamin wajib dipilih.")
                    if not no_hp.strip():           errors.append("Nomor HP wajib diisi.")
                    elif not no_hp.replace("-", "").isdigit():  errors.append("Nomor HP hanya boleh berisi angka.")
                    elif len(no_hp.replace("-", "")) < 10:      errors.append("Nomor HP tidak valid.")
                    if poli_sel == "Pilih poli.":   errors.append("Poli wajib dipilih.")
                    if jaminan == "Pilih.":         errors.append("Jenis jaminan wajib dipilih.")
                    if not keluhan.strip():         errors.append("Keluhan wajib diisi.")
                    if errors:
                        for e in errors: st.error(e)
                    else:
                        prefix   = PREFIX_MAP.get(poli_sel,"Z")
                        existing_numbers = []
                        
                        for p in st.session_state.daftar_hari_ini:
                            if p["poli"] == poli_sel:
                                try:
                                    nomor = int(p["no_antrian"].split("-")[1])
                                    existing_numbers.append(nomor)
                                except:
                                    pass

                        next_number = max(existing_numbers, default=0) + 1
                        
                        no_ant = f"{prefix}-{next_number:03d}"
                        nama_masked = mask_name(nama.strip())
                        entry = {
                            "no_antrian": no_ant, "nama": nama_masked,
                            "nik": nik[:4]+"****"+nik[-4:] if len(nik)>=8 else nik,
                            "poli": poli_sel,
                            "jaminan": jaminan.replace(" Kesehatan","").replace(" Swasta","").replace(" / Mandiri",""),
                            "waktu": datetime.now().strftime("%H:%M"), "status":"Dalam Antrian",
                        }
                        st.session_state.daftar_hari_ini.append(entry)
                        st.session_state.total_pasien += 1
                        st.session_state.reg_success = {"nama_masked": nama_masked, "poli": poli_sel, "no_antrian": no_ant}
                        st.rerun()
 
            with col_inf:
                if poli_sel != "Pilih poli...":
                    d   = POLI_META[poli_sel]
                    cd  = POLI_DATA[poli_sel]
                    sl, sc = STATUS_META[d["status"]]
                    wc  = "#fee2e2" if d["status"]=="penuh" else "#fef3c7" if d["status"]=="padat" else "#d1fae5"
                    wt  = "#991b1b" if d["status"]=="penuh" else "#92400e" if d["status"]=="padat" else "#065f46"
                    wm  = ("Poli ini sudah penuh. Pertimbangkan kunjungan di waktu lain." if d["status"]=="penuh"
                           else "Antrean padat. Estimasi tunggu lebih lama dari biasanya." if d["status"]=="padat"
                           else "Antrean lancar. Pasien dapat segera didaftarkan.")
                    st.markdown(f"""
                    <div class="reg-info-panel">
                        <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:14px">
                            <div>
                                <div class="reg-info-title">{poli_sel}</div>
                                <div class="reg-info-doc">{d['dokter']}</div>
                            </div>
                            <span class="pill-{d['status']}" style="font-size:12px;font-weight:800;padding:4px 12px;border-radius:99px">{sl}</span>
                        </div>
                        <div class="info-row"><span class="info-label">Jam Layanan</span><span class="info-val">{d['jam']}</span></div>
                        <div class="info-row"><span class="info-label">Lokasi</span><span class="info-val" style="font-size:13px">{d['lokasi']}</span></div>
                        <div style="height:12px"></div>
                        <div style="display:grid;grid-template-columns:1fr 1fr;gap:9px;margin-bottom:14px">
                            <div style="background:white;border:1.5px solid #a7f3d0;border-radius:12px;padding:13px;text-align:center">
                                <div style="font-size:10px;font-weight:800;color:#047857;letter-spacing:0.07em;text-transform:uppercase;margin-bottom:4px">Antrian CS</div>
                                <div style="font-family:'Sora',sans-serif;font-size:30px;font-weight:800;color:#059669;line-height:1">{cd['cs_sekarang']}</div>
                                <div style="font-size:11px;color:#6ee7b7">dari {d['cs_total']}</div>
                            </div>
                            <div style="background:white;border:1.5px solid #a5f3fc;border-radius:12px;padding:13px;text-align:center">
                                <div style="font-size:10px;font-weight:800;color:#0e7490;letter-spacing:0.07em;text-transform:uppercase;margin-bottom:4px">Antrian Dokter</div>
                                <div style="font-family:'Sora',sans-serif;font-size:30px;font-weight:800;color:#0891b2;line-height:1">{cd['dr_sekarang']}</div>
                                <div style="font-size:11px;color:#67e8f9">dari {d['dr_total']}</div>
                            </div>
                        </div>
                        <div style="background:white;border-radius:12px;padding:12px;text-align:center;margin-bottom:12px">
                            <div style="font-size:12px;color:#64748b;font-weight:600">Estimasi Waktu Tunggu</div>
                            <div style="font-family:'Sora',sans-serif;font-size:26px;font-weight:800;color:#d97706">{d['estimasi']} menit</div>
                        </div>
                        <div style="background:{wc};border-radius:12px;padding:12px 15px;font-size:13px;font-weight:700;color:{wt}">{wm}</div>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown('<div class="empty-state" style="padding:44px 20px"><div class="empty-text">Pilih poli terlebih dahulu</div><div class="empty-sub">Info antrean akan tampil di sini</div></div>', unsafe_allow_html=True)
 
    with tab_list:
        total_p = len(st.session_state.daftar_hari_ini)
        st.markdown(f'<div style="font-family:\'Sora\',sans-serif;font-size:17px;font-weight:800;color:#0a2540;margin-bottom:4px">{total_p} Pasien Terdaftar Hari Ini</div><div style="font-size:13px;color:#64748b;margin-bottom:18px">{date.today().strftime("%d %B %Y")}</div>', unsafe_allow_html=True)
        cf1, cf2, cf3 = st.columns([2,2,2])
        with cf1: fpoli   = st.selectbox("Filter Poli",   ["Semua Poli"]+list(POLI_META.keys()), key="fp")
        with cf2: fstatus = st.selectbox("Filter Status", ["Semua Status","Dalam Antrian","Selesai"], key="fs")
        with cf3: fsearch = st.text_input("Cari Nomor Antrian", placeholder="Ketik no. antrian...", key="fn")
 
        ds = st.session_state.daftar_hari_ini
        if fpoli   != "Semua Poli":    ds = [p for p in ds if p["poli"]   == fpoli]
        if fstatus != "Semua Status":  ds = [p for p in ds if p["status"] == fstatus]
        if fsearch:                    ds = [p for p in ds if fsearch.lower() in p["no_antrian"].lower()]
 
        st.markdown(f'<div style="font-size:13px;color:#64748b;margin:8px 0 14px;font-weight:600">Menampilkan {len(ds)} dari {total_p} pasien</div>', unsafe_allow_html=True)
        if not ds:
            st.markdown('<div class="empty-state"><div class="empty-text">Tidak ada data yang sesuai filter.</div></div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="pasien-table-header"><div>No. Antrian</div><div>Pasien</div><div>Poli</div><div>Jaminan</div><div>Waktu</div><div>Status</div></div>', unsafe_allow_html=True)
            for p in reversed(ds):
                initials = p["nama"][0] if p["nama"] else "?"
                sp_cls   = "pill-selesai" if p["status"]=="Selesai" else "pill-antrian"
                st.markdown(f"""
                <div class="pasien-table-row">
                    <div class="row-antrian">{p['no_antrian']}</div>
                    <div>
                        <span class="avatar-circle">{initials}</span>
                        <span class="row-nama">{p['nama']}</span>
                        <div class="row-nik" style="margin-left:44px">{p['nik']}</div>
                    </div>
                    <div style="font-size:13px;color:#374151">{p['poli']}</div>
                    <div style="font-size:13px;color:#64748b">{p['jaminan']}</div>
                    <div style="font-family:'JetBrains Mono',monospace;font-size:13px;color:#64748b">{p['waktu']}</div>
                    <div><span class="{sp_cls}" style="font-size:12px;font-weight:800;padding:3px 11px;border-radius:99px">{p['status']}</span></div>
                </div>
                """, unsafe_allow_html=True)
 
        st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
        if st.button("Export ke CSV"):
            df = pd.DataFrame(st.session_state.daftar_hari_ini)
            st.download_button("Download CSV", df.to_csv(index=False).encode("utf-8"), f"pasien_{date.today().strftime('%Y%m%d')}.csv","text/csv")

# ════════════════════════════════════════════════════════════════
# PAGE: LIVE CHAT
# ════════════════════════════════════════════════════════════════

elif page == "Live Chat":

    st.markdown("""
    <div class="pg-header">
        <div class="pg-header-badge">LC</div>
        <div class="pg-header-text">
            <div class="pg-header-title">
                Live Chat Customer Care
            </div>
            <div class="pg-header-sub">
                Layanan pasien secara real-time
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True)

    st.chat_message("assistant").write(
        "Halo, ada yang bisa kami bantu?"
    )

    pesan = st.chat_input(
        "Ketik pesan pasien..."
    )

    if pesan:
        st.chat_message("user").write(pesan)

        st.chat_message("assistant").write(
            "Pesan diterima Customer Care."
        )

# ════════════════════════════════════════════════════════════════
# PAGE: tiket pengaduan
# ════════════════════════════════════════════════════════════════
elif page == "Tiket Pengaduan":

    st.markdown("""
    <div class="pg-header">
        <div class="pg-header-badge">TK</div>
        <div class="pg-header-text">
            <div class="pg-header-title">
                Tiket Pengaduan
            </div>
            <div class="pg-header-sub">
                Monitoring keluhan pasien
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True)

    df = pd.DataFrame([
        [
            "TK-001",
            "Poli Gigi",
            "Tinggi",
            "Belum Ditangani"
        ],
        [
            "TK-002",
            "Poli Umum",
            "Sedang",
            "Proses"
        ],
        [
            "TK-003",
            "Farmasi",
            "Rendah",
            "Selesai"
        ]
    ],
    columns=[
        "ID",
        "Unit",
        "Prioritas",
        "Status"
    ])

    st.dataframe(
        df,
        use_container_width=True
    )

# ════════════════════════════════════════════════════════════════
# PAGE: Survei Kepuasan
# ════════════════════════════════════════════════════════════════
elif page == "Survei Kepuasan":

    st.markdown("""
    <div class="pg-header">
        <div class="pg-header-badge">SV</div>
        <div class="pg-header-text">
            <div class="pg-header-title">
                Survei Kepuasan
            </div>
            <div class="pg-header-sub">
                Hasil evaluasi pasien
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True)

    st.metric(
        "NPS Score",
        "78"
    )

    st.metric(
        "Rating Rata-rata",
        "4.6 / 5"
    )

    st.progress(0.72)

    st.write(
        "72% pasien merasa sangat puas."
    )

# ════════════════════════════════════════════════════════════════
# PAGE: LAPORAN ANALITIK
# ════════════════════════════════════════════════════════════════
elif page == "Laporan Analitik":
        # Header Halaman
        st.markdown("""
        <div class="pg-header">
            <div class="pg-header-badge">LA</div>
            <div class="pg-header-text">
                <div class="pg-header-title">Laporan Analitik & Kinerja</div>
                <div class="pg-header-sub">Tinjauan statistik kunjungan pasien dan performa poliklinik rumah sakit</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # ── 1. KARTU METRIK UTAMA (KPI) ──
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric(label="Total Kunjungan (Bulan Ini)", value="4,281", delta="12% dari bulan lalu")
        with col2:
            # delta_color="inverse" agar tanda minus (turun) berwarna hijau (waktu tunggu turun = bagus)
            st.metric(label="Rata-rata Waktu Tunggu", value="18 Menit", delta="-2 Menit", delta_color="inverse")
        with col3:
            st.metric(label="Tingkat Kepuasan", value="94.5%", delta="1.2%")
        with col4:
            st.metric(label="Rasio Penyelesaian", value="98%", delta="0.5%")
            
        st.markdown("<br>", unsafe_allow_html=True)

        # ── 2. GRAFIK KINERJA ──
        col_chart1, col_chart2 = st.columns([2, 1])
        
        with col_chart1:
            st.markdown('<div class="card"><div class="card-title">Tren Kunjungan Harian (Minggu Ini)</div><div class="card-sub">Perbandingan volume pasien di 3 Poli Utama</div>', unsafe_allow_html=True)
            
            # Membuat dummy data tren harian menggunakan Pandas DataFrame
            chart_data = pd.DataFrame({
                "Poli Umum": [120, 130, 115, 140, 150, 90, 80],
                "Poli Gigi": [80, 85, 90, 75, 88, 50, 40],
                "Poli Anak": [60, 65, 70, 85, 90, 45, 30]
            }, index=["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"])
            
            # Render Line Chart
            st.line_chart(chart_data, use_container_width=True, height=250)
            st.markdown('</div>', unsafe_allow_html=True)

        with col_chart2:
            st.markdown('<div class="card"><div class="card-title">Demografi Jaminan</div><div class="card-sub">Proporsi jenis pembayaran pasien</div>', unsafe_allow_html=True)
            
            # Membuat dummy data proporsi
            demo_data = pd.DataFrame({
                "Jumlah": [65, 20, 15]
            }, index=["BPJS", "Umum", "Asuransi Swasta"])
            
            # Render Bar Chart
            st.bar_chart(demo_data, use_container_width=True, height=250)
            st.markdown('</div>', unsafe_allow_html=True)

        # ── 3. TABEL RINCIAN POLIKLINIK ──
        st.markdown('<div class="card"><div class="card-title">Rincian Kinerja Poliklinik Hari Ini</div><div class="card-sub">Data real-time rata-rata pelayanan per poli</div>', unsafe_allow_html=True)
        
        # Ambil data nama poli dan estiamsi dari POLI_META bawaan sebelumnya
        poli_names = list(POLI_META.keys())
        kinerja_data = pd.DataFrame({
            "Nama Poliklinik": poli_names,
            "Total Pasien": [random.randint(20, 70) for _ in poli_names],
            "Rata-rata Waktu Pelayanan": [f"{POLI_META[p]['estimasi']} Menit" for p in poli_names],
            "Status Kepadatan": [POLI_META[p]['status'].upper() for p in poli_names],
            "Dokter Jaga": [POLI_META[p]['dokter'] for p in poli_names]
        })
        
        # Tampilkan DataFrame dengan fitur bawaan Streamlit
        st.dataframe(kinerja_data, use_container_width=True, hide_index=True)
        st.markdown('</div>', unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════
# PAGE: PROFIL RUMAH SAKIT
# ════════════════════════════════════════════════════════════════
elif page == "Profil Rumah Sakit":
    st.markdown(f"""
    <div class="rs-hero">
        <div style="position:relative;z-index:1">
            <div style="display:flex;align-items:center;gap:16px;margin-bottom:16px">
                <div style="width:64px;height:64px;background:linear-gradient(135deg,#059669,#0891b2);border-radius:18px;display:flex;align-items:center;justify-content:center;font-family:'Sora',sans-serif;font-size:28px;font-weight:800;color:white;flex-shrink:0">+</div>
                <div>
                    <div class="rs-hero-title">{RS_NAME}</div>
                    <div class="rs-hero-tagline">{RS_TAGLINE}</div>
                </div>
            </div>
            <div>
                <span class="rs-stat-pill">Berdiri {RS_FOUNDED}</span>
                <span class="rs-stat-pill">{RS_BEDS}</span>
                <span class="rs-stat-pill">{RS_TYPE}</span>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
 
    col_info, col_yt = st.columns([1, 1.1])
 
    with col_info:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="card-title">Informasi Rumah Sakit</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-sub">Data dan kontak resmi</div>', unsafe_allow_html=True)
        rows = [
            ("Nama Resmi",    RS_NAME),
            ("Tipe",          RS_TYPE),
            ("Akreditasi",    RS_AKREDITASI),
            ("Alamat",        RS_ALAMAT),
            ("Telepon",       RS_TELEPON),
            ("Email",         RS_EMAIL),
            ("Website",       RS_WEBSITE),
            ("Kapasitas",     RS_BEDS),
            ("Berdiri",       RS_FOUNDED),
        ]
        for label, val in rows:
            st.markdown(f'<div class="info-row"><span class="info-label">{label}</span><span class="info-val" style="font-size:13px;text-align:right;max-width:60%">{val}</span></div>', unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
 
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="card-title">Layanan Unggulan</div>', unsafe_allow_html=True)
        layanan = ["IGD 24 Jam","Laboratorium Terpadu","Radiologi & CT-Scan","Hemodialisis","Kamar Operasi","ICU & NICU","Poliklinik Spesialis (18 Poli)","Rawat Inap VIP & Reguler"]
        for l in layanan:
            st.markdown(f'<div style="display:flex;align-items:center;gap:10px;padding:8px 0;border-bottom:1px solid #f0fdfa;font-size:14px;color:#374151;font-weight:600"><div style="width:8px;height:8px;border-radius:50%;background:linear-gradient(135deg,#059669,#0891b2);flex-shrink:0"></div>{l}</div>', unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
 
    with col_yt:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="card-title">Video Profil Rumah Sakit</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-sub">Kenali kami lebih dekat</div>', unsafe_allow_html=True)
        st.markdown(f"""
        <div class="yt-embed-wrap">
            <iframe width="100%" height="280"
                src="https://www.youtube.com/embed/JmtX9BkJPTo"
                title="Profil {RS_NAME}"
                frameborder="0"
                allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
                allowfullscreen>
            </iframe>
        </div>
        <div style="margin-top:10px;text-align:center">
            <a href="{RS_YOUTUBE}" target="_blank" style="font-size:13px;color:#059669;font-weight:700;text-decoration:none">Tonton di YouTube &rarr;</a>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
 
        # Berita kesehatan
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="card-title">Berita Kesehatan Indonesia</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-sub">Info terkini seputar kesehatan nasional</div>', unsafe_allow_html=True)
        for b in BERITA:
            st.markdown(f"""
            <a href="{b['url']}" target="_blank" style="text-decoration:none">
                <div class="berita-card">
                    <div class="berita-tag">{b['tag']}</div>
                    <div class="berita-judul">{b['judul']}</div>
                    <div class="berita-meta">{b['sumber']} &nbsp;&middot;&nbsp; {b['tanggal']}</div>
                </div>
            </a>
            """, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
 