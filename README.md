# EAICS — Enterprise Agentic AI Customer Service Platform

![Status](https://img.shields.io/badge/Status-Capstone%20Final%20(18%2F18%20Units)-10b981?style=flat-square)
![Backend](https://img.shields.io/badge/Backend-FastAPI%20%2B%20LangGraph-009688?style=flat-square)
![LLM](https://img.shields.io/badge/AI%20Model-Gemini%203.5%20Flash%20Lite-4285F4?style=flat-square)
![Frontend](https://img.shields.io/badge/Frontend-React%2018%20%2B%20Vite%205-61DAFB?style=flat-square&logoColor=black)
![Database](https://img.shields.io/badge/Database-PostgreSQL%2016%20%2B%20Neon-336791?style=flat-square)
![Deploy](https://img.shields.io/badge/Cloud-Vercel%20(sin1)%2024%2F7-000000?style=flat-square)

**EAICS (*Enterprise Agentic AI Customer Service*)** adalah platform layanan pelanggan dan penyelesaian pengaduan (*complaint-resolution*) berbasis **Agentic AI** untuk skenario perbankan digital sintetis **Nusantara Prima Bank (NPB / NEXORA)**. Proyek ini dikembangkan penuh oleh **Kelompok A (`enagent-1`)** untuk program **Capstone UKDW × PT Viktori Aksara Teknologi Indonesia (V-TEKI)** mengacu pada spesifikasi `FRD-EAICS-001` dan `TRD-EAICS-001`.

Berbeda dari chatbot tanya-jawab biasa, EAICS menggabungkan **orkestrasi keputusan LangGraph (`StateGraph` 9 node)**, **Hybrid RAG Retrieval dengan sitasi terverifikasi**, **Progressive Access Tiering (`AL0`–`AL2`)**, **Human-in-the-Loop & Dual-Custody Approval SHA-256**, **SLA jam kerja Jakarta (`CAL-JKT-STD`)**, **QA berbasis bukti transkrip**, **Analitik Eksekutif bebas PII**, serta **Segregation of Duties RBAC 9 peran** dalam satu arsitektur **Modular Monolith (`ADR-01`)** yang berjalan lokal maupun *live* 24/7 di cloud.

---

## Tautan Live & Identitas Tim

| Item | Informasi |
| :--- | :--- |
| **Live Web App (Vercel `sin1`)** | https://enterprise-agentic-ai-customer-serv.vercel.app/ |
| **Live REST API & Swagger Docs** | https://eaics-backend-api.vercel.app/docs |
| **Cloud Database** | Neon PostgreSQL 16 (AWS Singapore `ap-southeast-1`, 34 tabel) |
| **Kelompok / Tim** | **Kelompok A (`enagent-1`)** — Capstone UKDW × V-TEKI |
| **Anggota Tim** | • **Yohanes Nevan** ([@YohanesNevan](https://github.com/YohanesNevan))<br>• **Andriano** ([@EmperorGinzz01](https://github.com/EmperorGinzz01) / [@EchoGinDev](https://github.com/EchoGinDev))<br>• **Efrant Emmanuel G.** ([@EfrantEmmanuelG](https://github.com/EfrantEmmanuelG)) |

---

## Fitur Utama & Pilar Tata Kelola Enterprise

1. **Orkestrasi Agentik Terkendali — LangGraph `StateGraph` (9 Node Operasional)**  
   Setiap pesan dari Web Chat maupun Email melewati graf keputusan eksplisit (`triage_node`, `verification_node`, `consent_node`, `clarify_node`, `greeting_node`, `tool_node`, `rag_node`, `llm_node`, `handoff_node`) di `app/modules/agent_graph.py`. LLM tidak pernah diberi akses langsung ke database maupun eksekusi tool.
2. **Hybrid RAG Retrieval + Grounding JSON F4 (`gemini-3.5-flash-lite`)**  
   Ekstraksi & chunking otomatis (`PDF`, `DOCX`, `TXT`, `MD`, 1.000 karakter / *overlap* 200) ke PostgreSQL dengan **Hybrid Retrieval** (`55% lexical + 20% specific-term + 25% vector cosine similarity 256-d lokal` / opsi Gemini Embedding `text-embedding-004` + `12% title_boost`), pembersihan *stopwords* sapaan (`halo`, `hai`, dll.), ekspansi sinonim proaktif (`_QUERY_SYNONYMS`), filter anti-kebocoran SOP internal, validasi `claim_map` pada `llm_provider.py`, dan *extractive fallback* bersih (Rule 11).
3. **Progressive Access Tiering (Tier 1–4) & Pop-Up Progresif**  
   - **Tier 1 (Publik / `AL0`):** Mode tamu bertoken `X-Guest-Session` untuk informasi produk & kebijakan publik.  
   - **Tier 2 (Personal / `AL1`):** Akses saldo/mutasi diblokir pada mode tamu dan memunculkan **Pop-Up Login**; setelah masuk, sesi tamu otomatis diklaim (`guest-session/claim`).  
   - **Tier 3 (Sensitif / `AL2` + Consent):** Blokir kartu sementara mewajibkan login, **Pop-Up Step-Up OTP 6 digit** (*auto-resume* setelah login tamu), dan persetujuan eksplisit persisten (`customer_consent`).  
   - **Tier 4 (High-Risk / `PROHIBITED`):** **11 aksi terlarang permanen** (`execute_refund`, `reverse_transaction`, `transfer_funds`, dll.) dikunci mati; perubahan limit kartu (`card_limit_update`) wajib melalui **Dual-Custody 2 Supervisor berbeda**.
4. **Operasional End-to-End Lintas 9 Peran & UI Modern**  
   Mendukung **9 peran RBAC deny-by-default** (JWT HS256 <= 15 mnt), **Dual-Custody SHA-256** (`RBAC-02` anti self-approval + pemisahan `GRANTED` vs `EXECUTED` sesuai `BR-ORC-07`), **Segregation of Duties Admin** (`RBAC-05`), **Audit Trail Hash-Chain** (`RBAC-06`), **SLA jam kerja Jakarta**, **Kanal Email Kanonik**, **Dropdown 9 akun demo + toggle mata password**, serta **Mode Gelap & Mode Terang** (*Dark/Light Mode*).

---

## Arsitektur Sistem & Alur LangGraph

### 1. Arsitektur End-to-End (Lokal & Cloud 24/7)

```mermaid
flowchart TB
    User["Nasabah & Staf Operasional (Browser — Light/Dark Mode)"] --> EdgeUI["Cloud: Vercel Frontend sin1 (React 18 SPA)<br/>Lokal: Vite Dev Proxy :5173"]
    EdgeUI -->|"/v1/* & /api/* Rewrite"| API["Cloud: Vercel Backend sin1 (eaics-backend-api)<br/>Lokal: FastAPI Uvicorn :8000"]

    subgraph CoreBackend["Modular Monolith Backend (app/) — 125 REST Endpoints"]
        direction TB
        API --> MW["CorrelationMiddleware (X-Correlation-Id) + CORSMiddleware + JWT HS256 RBAC (9 Role)"]
        MW --> RoutesA["Domain Pelanggan & AI (routes_a.py): Auth, Chat, Tiering, KB, Complaints"]
        MW --> RoutesB["Domain Operasional (main.py): Queue, Handoff, Cases, SLA, Approvals, QA, Analytics, Admin"]
        MW --> EmailR["Kanal Email Kanonik (email_channel/router.py)"]

        RoutesA --> Graph["LangGraph StateGraph — 9 Node Operasional (agent_graph.py)"]
        EmailR --> Graph
        Graph --> RAG["Hybrid Lexical + Vector 256-d Retrieval (knowledge.py)"]
        Graph --> Policy["Tool Gateway: 19 Tools + 11 PROHIBITED + Circuit Breaker"]
        Policy --> CoreBank["CoreBank DB-Backed Sintetis (corebank.py)"]
    end

    Graph -->|"JSON F4 + claim_map"| Gemini["Google Gemini API (gemini-3.5-flash-lite)"]
    CoreBackend --> PG["PostgreSQL 16 (34 Tabel)<br/>Cloud: Neon Singapore | Lokal: Docker pgvector:pg16"]
    RoutesA --> Redis["Redis 7 (One-Time Refresh JTI — Lokal)"]
    CoreBackend --> Audit["Audit Hash-Chain SHA-256 (RBAC-06)"]
```

### 2. Alur Keputusan LangGraph (`app/modules/agent_graph.py`)

```mermaid
flowchart TD
    Start(["START (AgentState)"]) --> Triage["1. triage_node<br/>Cek Degraded, Session AL, Intent, Tier 1–4, & Need Tool"]
    Triage --> RouteT{"route_after_triage"}

    RouteT -- "Safety / Tier 4 / Strict Handoff" --> Handoff["9. handoff_node<br/>Handoff Context Package + Antrean CS"]
    RouteT -- "Butuh Login / OTP" --> Verify["2. verification_node<br/>Set AWAITING_AUTH + Pop-Up Login/OTP"]
    RouteT -- "Tier 3 Belum Consent" --> Consent["3. consent_node<br/>Catat Persetujuan Eksplisit (DB)"]
    RouteT -- "Samar / Ambigu" --> Clarify{"4. clarify_node<br/>clar_count >= 2?"}
    Clarify -- "Ya" --> Handoff
    Clarify -- "Tidak" --> End(["END"])
    RouteT -- "Sapaan Murni" --> Greeting["5. greeting_node<br/>Salam Cepat Deterministik"]
    RouteT -- "Tool Terizin" --> Tool["6. tool_node<br/>Policy Gateway -> CoreBank DB -> Groundedness"]
    RouteT -- "Info / RAG-First" --> RAG["7. rag_node<br/>Ekspansi Proaktif + Hybrid Search 21 KB + Filter SOP"]

    RAG --> RouteR{"route_after_rag"}
    RouteR -- "zero_result (Knowledge Gap)" --> Handoff
    RouteR -- "Top-5 Bukti Ditemukan" --> LLM["8. llm_node<br/>Gemini 3.5 Flash Lite (F4 + claim_map)<br/>atau Extractive Fallback Bersih"]

    Verify --> End
    Consent --> End
    Greeting --> End
    Tool --> End
    LLM --> End
    Handoff --> End
```

---

## Tech Stack & Deployment

| Lapisan | Teknologi & Implementasi Aktual |
| :--- | :--- |
| **Frontend SPA** | React `18.3` + Vite `5.4` + CSS Modular (`theme-dark.css` Light/Dark Mode), **23 rute** SPA, token *memory-only*. |
| **Backend REST API** | Python `3.12` + FastAPI + Uvicorn + Pydantic v2 (**125 endpoint REST API**, OpenAPI `/docs`). |
| **Agentic Orchestration** | **LangGraph `StateGraph`** (9 node operasional) + `app/modules/orchestrator.py`. |
| **LLM Provider & SDK** | **Google Gemini API — `gemini-3.5-flash-lite`** via `google-genai==2.31.0` (`stub` deterministik untuk `pytest`). |
| **RAG & Knowledge Base** | **Hybrid Retrieval** (Lexical + Stopwords + `title_boost` + 256-dim Local Cosine Vector / opsi Gemini Embedding), `pypdf`, XML DOCX, **21 dokumen Markdown NPB**. |
| **Database & Migrasi** | **PostgreSQL 16** (**34 tabel** SQLAlchemy 2.0 + `psycopg` v3 + Alembic `0001–0007`), Redis 7 (refresh JTI lokal), Mailpit (SMTP lokal). |
| **Cloud Production (24/7)** | **Vercel Frontend (`sin1`)** + **Vercel Backend Python Serverless (`eaics-backend-api`, `sin1`)** + **Neon PostgreSQL (AWS Singapore `ap-southeast-1`)**. |
| **Pengujian Otomatis** | `pytest` (SQLite terisolasi, `11/11 passed` pada suite regresi inti + unit tests Unit 01–18), `node --test`, & Vite production build. |

---

## Matriks 9 Peran RBAC & Aturan Kepatuhan

| No | Peran (`app/core/rbac.py`) | Akun Demo | Rute Utama | Tanggung Jawab & Batasan Kritis |
| :-: | :--- | :--- | :--- | :--- |
| 1 | **`customer`** | `customer_dev` | `/customer/*` | Live Chat AI, Pop-Up Tier 2/3, Pengaduan Resmi & Lacak SLA, Riwayat Sitasi (terisolasi per pemilik akun). |
| 2 | **`ai_agent`** | *(Service Token)* | *(Backend)* | Orkestrator AI; tanpa izin ingest dokumen KB dan diblokir dari 11 aksi `PROHIBITED`. |
| 3 | **`cs_agent`** | `agent_dev` | `/agent/*`, `/knowledge` | Antrean Handoff prioritas, 18-field Context Package, balas nasabah, buat Case, minta bukti (`BR-EV-01`), Email Inbox. |
| 4 | **`supervisor`** | `supervisor_dev` & `supervisor2_dev` | `/supervisor/*`, `/complaints` | Dashboard Ops, **Dual-Custody `WRITE_HIGH`** (`RBAC-02` blokir self-approval, SHA-256, `GRANTED` ≠ `EXECUTED`), SLA/Outbox, Audit (`RBAC-06`). |
| 5 | **`complaint_officer`** | `officer_dev` | `/complaints`, `/knowledge` | Review kasus sengketa & putusan adjudikasi resmi (`UPHELD` / `REJECTED` → `RESOLVED` & SLA `MET`). |
| 6 | **`knowledge_manager`** | `km_dev` | `/knowledge` | Satu-satunya peran `knowledge.write`: siklus artikel `DRAFT → IN_REVIEW → PUBLISHED` (`BR-KM-01` wajib expiry) & Uji Retrieval. |
| 7 | **`qa_analyst`** | `qa_dev` | `/qa`, `/knowledge` | Sampling deterministik (`seed=42`, `BR-QA-01`), rubrik evaluasi wajib sitasi `message_id`, & Temuan QA. |
| 8 | **`management`** | `mgmt_dev` | `/management`, `/knowledge` | KPI eksekutif (`7d`/`30d`), AI Containment Rate, Definisi Metrik & Denominator, Driver-Tree, Export CSV bebas PII. |
| 9 | **`admin`** | `admin_dev` | `/admin`, `/knowledge` | 19 Tool Registry, 11 aksi `PROHIBITED`, Circuit Breaker live, konfigurasi *secret-safe*. **DIBLOKIR KERAS (`RBAC-05`) dari chat nasabah & Audit Trail.** |

---

## Status Kelengkapan 15 Domain FRD & Transparansi Akademik

| No | Domain FRD | Status | Bukti Implementasi & Catatan Jujur |
| :-: | :--- | :--- | :--- |
| 1 | **Percakapan Omnikanal** | **Lengkap** | Web Chat real-time + kanal Email kanonik (`app/modules/email_channel/`, SMTP/Mailpit, thread & OTP email). |
| 2 | **Identitas & Autentikasi** | **Lengkap** | JWT HS256 (15 mnt), Progressive Tiering 1–4 (`AL0`–`AL3`), OTP & Consent durable di PostgreSQL (`otp_challenges`, `customer_consent`). *Catatan:* login demo memakai allowlist dev (belum IdP OIDC/SAML produksi). |
| 3 | **Intent & Sentimen** | **Lengkap** | Klasifikasi 14 intent tertutup, ekstraksi entitas, sentimen/urgensi, deteksi kerentanan & ekspansi kueri (`intent.py`, `agent_graph.py`). |
| 4 | **Knowledge & RAG** | **Lengkap** | Ingest PDF/DOCX/TXT/MD, siklus versi artikel (`BR-KM-01`), **Hybrid Lexical + Cosine Vector 256-d** (+ opsi Gemini Embedding), `title_boost`, filter SOP internal, & sitasi terverifikasi. *Catatan:* image `pgvector:pg16` siap untuk fase ANN skala besar. |
| 5 | **Orkestrasi Agentik** | **Lengkap** | LangGraph `StateGraph` 9 node + Google Gemini `gemini-3.5-flash-lite` (JSON F4 + `claim_map`) + *extractive fallback* Rule 11. |
| 6 | **Integrasi Tool** | **Lengkap** | 19 Tool Registry, 11 aksi `PROHIBITED`, Circuit Breaker, & CoreBank DB stateful (`bank_*`). *Catatan:* data perbankan bersifat sintetis sesuai ketentuan akademik. |
| 7 | **Layanan & Pertanyaan** | **Lengkap** | Portal Nasabah mendukung Mode Guest Tier 1 hingga login Tier 2/3, saldo masked CoreBank, dan riwayat percakapan. |
| 8 | **Keluhan & Case** | **Lengkap** | Pengaduan resmi (`POST/GET /v1/customer/complaints`), `BR-CASE-05`/`BR-CASE-09`, serta adjudikasi Complaint Officer. |
| 9 | **Bukti (Evidence)** | **Lengkap** | Validasi `BR-EV-01` (anti deskripsi generik), upload multipart (PDF/PNG/JPG/WEBP maks 5 MB), checksum SHA-256, & adjudikasi bukti. |
| 10 | **Workspace Agen & Handoff** | **Lengkap** | Antrean prioritas (`/agent/queue`), 18-field Handoff Context Package, balasan agen (`ACTIVE_HUMAN`), & pembuatan Case terhubung. |
| 11 | **Copilot Agen** | **Parsial (Stub)** | Handoff Context Package menampilkan kronologi & rekomendasi; endpoint `POST /v1/copilot/suggest` menerapkan prinsip *human-send only* (saat ini masih *template stub*, siap dihubungkan ke LLM+RAG). |
| 12 | **SLA & Eskalasi** | **Lengkap** | Kalender jam kerja Asia/Jakarta (`CAL-JKT-STD`), worker `sla-tick` (`AT_RISK` 80%, `BREACHED` 100%), eskalasi L1–L3, & Outbox worker (`outbox-drain`). |
| 13 | **Quality Assurance (QA)** | **Lengkap** | Sampling deterministik (`seed=42`, `BR-QA-01`), rubrik evaluasi berbasis `message_id` nyata, & pelacakan Temuan QA. |
| 14 | **Analitik & Manajemen** | **Lengkap** | Dashboard KPI dinamis (`7d`/`30d`), AI Containment Rate, transparansi rumus/denominator, Driver-Tree, & Export CSV bebas PII. |
| 15 | **Keamanan & Audit** | **Lengkap** | 9 Role RBAC deny-by-default, `RBAC-02` Dual-Custody SHA-256, `RBAC-05` isolasi Admin, `RBAC-06` alasan audit ≥ 8 karakter + meta-audit, & verifikasi hash-chain. *Catatan:* log audit saat ini masih *in-memory* (migrasi PostgreSQL `ADR-09` masuk roadmap produksi). |

---

## Galeri Screenshot Aplikasi Live (Production Vercel)

Seluruh tangkapan layar berikut diambil langsung dari deployment produksi **https://enterprise-agentic-ai-customer-serv.vercel.app** pada resolusi desktop `1440×900` (mencakup **Mode Terang** & **Mode Gelap**).

### Portal Pelanggan & AI Assistant

#### 1. Halaman Utama Portal Layanan (`/`)
![Landing Portal EAICS](images/01_landing_portal.png)

#### 2. Portal Login Universal — Dropdown 9 Akun Demo & Toggle Kata Sandi (`/login`)
![Login Dropdown 9 Akun](images/02_login_dropdown.png)

#### 3. Live Chat AI — Jawaban Grounded `gemini-3.5-flash-lite` + Sitasi Dokumen NPB (`/customer/chat`)
![Customer Live Chat AI](images/03_customer_chat_ai.png)

#### 4. Progressive Access Tiering — Pop-Up Wajib Login Tier 2 pada Mode Tamu (`/customer/chat`)
![Tier 2 Login Pop-Up](images/04_customer_tier2_popup.png)

#### 5. Pelacakan Pengaduan Resmi & Target SLA Nasabah (`/customer/requests`)
![Customer Complaints & SLA Tracking](images/05_customer_complaints_sla.png)

---

### Operasional & Pengawasan Staf

#### 6. Supervisor Operations Dashboard — Mode Gelap (`/supervisor`)
![Supervisor Dashboard Dark Mode](images/06_supervisor_dashboard_dark.png)

#### 7. Dual-Custody Approval Workbench — SHA-256 & Pemisahan `GRANTED` vs `EXECUTED` (`/supervisor/approvals`)
![Dual-Custody Approvals](images/07_dual_custody_approvals.png)

#### 8. Antrean Handoff Prioritas CS Agent (`/agent/queue`)
![CS Agent Handoff Queue](images/08_agent_queue_handoff.png)

---

### Knowledge Base, QA, Analitik & Tata Kelola Admin

#### 9. Knowledge Base Manager — Katalog Dokumen, Siklus Artikel & Uji Retrieval (`/knowledge`)
![Knowledge Base Manager](images/09_knowledge_manager.png)

#### 10. QA Review Workbench — Sampling Deterministik & Evaluasi Bukti Transkrip (`/qa`)
![QA Review Workbench](images/10_qa_review_workbench.png)

#### 11. Executive Analytics Dashboard — AI Containment Rate, Driver-Tree & Export CSV (`/management`)
![Management Executive Analytics](images/11_management_analytics.png)

#### 12. System Administration — 19 Tool Registry, 11 Aksi `PROHIBITED` & Circuit Breaker (`/admin`)
![System Admin Governance](images/12_admin_governance.png)

---

## Panduan Menjalankan Secara Lokal (Windows PowerShell)

### Cara Cepat (1 Perintah — Docker Postgres + Backend + Frontend)
```powershell
Copy-Item .env.example .env                # sekali saja, lalu isi LLM_API_KEY & kredensial
python -m pip install -r requirements.txt
npm --prefix web-workspace install
.\start-local.ps1
```
- **Frontend UI:** `http://localhost:5173`
- **Backend API & Swagger:** `http://localhost:8000/docs` (`GET /healthz`, `GET /readyz`)

### Menjalankan Manual (2 Terminal)
```powershell
# 1. Nyalakan PostgreSQL (Docker Compose)
docker compose up -d postgres

# 2. Terminal 1 — Backend FastAPI
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000

# 3. Terminal 2 — Frontend React + Vite
npm --prefix web-workspace run dev
```

### Pengujian Otomatis (Regresi)
```powershell
# Backend regression tests (offline deterministic stub + isolated SQLite)
$env:LLM_PROVIDER="stub"
python -m pytest tests/test_agent_graph.py tests/test_customer_complaints.py -v

# Frontend workspace contract tests & production build
npm --prefix web-workspace run test:workspace
npm --prefix web-workspace run build
```

---

## Struktur Direktori & Dokumentasi Lengkap

```text
├── app/
│   ├── main.py                     # Entrypoint FastAPI, Middleware CORS/Correlation & Domain Operasional
│   ├── core/                       # DB, JWT HS256 & 9-Role RBAC, Audit Hash-Chain, Guest Token, ULID, Masking
│   ├── contracts/                  # Kosakata enum baku (vocabularies.py)
│   └── modules/
│       ├── agent_graph.py          # LangGraph StateGraph (9 node operasional) & RAG-First loop
│       ├── orchestrator.py         # Pintu masuk tunggal run_turn(), CoreBank bridge & Handoff package
│       ├── knowledge.py            # Ingest PDF/DOCX/TXT/MD, Hybrid Retrieval & filter SOP internal
│       ├── gemini_provider.py      # Adapter terstruktur Google Gemini (gemini-3.5-flash-lite, JSON F4)
│       ├── llm_provider.py         # Validasi kontrak F1–F4 & claim_map grounding
│       ├── access_tiers.py         # Progressive Access Tiering (Tier 1–4)
│       ├── tool_gateway.py         # 19 Tool Registry, 11 PROHIBITED, idempotensi & Circuit Breaker
│       ├── approvals.py            # Dual-Custody SHA-256 (RBAC-02 & BR-ORC-07)
│       ├── corebank.py             # CoreBank sintetis stateful di PostgreSQL
│       └── email_channel/          # Adapter Email kanonik, thread & OTP email
├── web-workspace/                  # Frontend React 18 + Vite 5 SPA (23 rute, Light/Dark Mode)
├── alembic/versions/               # Migrasi PostgreSQL (0001–0007)
├── docs/
│   ├── units/Dokumentasi_Teknis_EAICS_V-TEKI.docx  # Dokumentasi Teknis Resmi Template V-TEKI
│   ├── TECH_STACK_AND_SYSTEM_FLOW.md               # Dokumentasi Arsitektur & Alur Sistem
│   ├── system-architecture.md                      # Ringkasan Arsitektur Sistem
│   ├── DEPLOY_ONLINE.md                            # Panduan Deployment Cloud
│   └── folder_contoh_kb/NPB_Knowledge_Base_Gabungan/ # 21 Dokumen KB Markdown NPB
├── images/                         # 12 Screenshot Produksi Terbaru (1440×900)
└── tests/                          # Suite pengujian otomatis pytest
```

### Tautan Dokumen Pendukung
- **Dokumentasi Resmi V-TEKI (Word):** [docs/units/Dokumentasi_Teknis_EAICS_V-TEKI.docx](docs/units/Dokumentasi_Teknis_EAICS_V-TEKI.docx)
- **Tech Stack & Diagram Alur Sistem:** [docs/TECH_STACK_AND_SYSTEM_FLOW.md](docs/TECH_STACK_AND_SYSTEM_FLOW.md)
- **Arsitektur Sistem & Skenario Demo:** [docs/system-architecture.md](docs/system-architecture.md) · [docs/DEMO_SCENARIO.md](docs/DEMO_SCENARIO.md)
- **Panduan Deployment Cloud:** [docs/DEPLOY_ONLINE.md](docs/DEPLOY_ONLINE.md)
