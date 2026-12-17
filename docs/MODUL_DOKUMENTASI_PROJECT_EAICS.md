# Modul Dokumentasi Teknis Project

## Enterprise Agentic AI Customer Service (EAICS) — Platform Layanan Pelanggan & Resolusi Pengaduan Berbasis LangGraph, RAG Bersitasi, dan Tata Kelola Dual-Custody

**Program / Mitra:** Capstone Project Informatika FTI UKDW × V-TEKI  
**Kelompok:** `enagent-1` — Efrant Emmanuel Gunawan (`71230973`), Yohanes Nevan Adventus Wibawa (`71230989`), Andriano Kurniawan Ladjeba (`71230992`)  
**Repository GitHub:** `https://github.com/YohanesNevan/Enterprise-Agentic-AI-Customer-Service-`  
**Frontend Online (Vercel):** `https://enterprise-agentic-ai-customer-serv.vercel.app/`  
**Status Implementasi:** ~98% (Seluruh 18 Unit + Revisi Fase 1–5 selesai & lulus uji regresi backend/frontend; 13/15 domain FRD penuh & 2/15 dengan batasan akademik sintetis/lexical yang terdokumentasi jujur)

---

## Daftar Isi

1. [Gambaran Umum](#1-gambaran-umum)
2. [Arsitektur Sistem](#2-arsitektur-sistem)
3. [Struktur Project](#3-struktur-project)
4. [Analisis dan Penjelasan Source Code](#4-analisis-dan-penjelasan-source-code)
5. [Alur Kerja Sistem](#5-alur-kerja-sistem)
6. [Contoh Penggunaan & Analogi Sederhana](#6-contoh-penggunaan--analogi-sederhana)
7. [Fitur Utama](#7-fitur-utama)
8. [Instalasi dan Konfigurasi](#8-instalasi-dan-konfigurasi)
9. [Kesimpulan](#9-kesimpulan)

---

## 1. Gambaran Umum

### 1.1 Tujuan, Fungsi, dan Masalah yang Diselesaikan

Pada layanan pelanggan sektor jasa keuangan ritel, tim operasional menghadapi empat masalah utama: (1) volume pertanyaan rutin produk/tarif/promo yang sangat tinggi, (2) risiko halusinasi dan kebocoran data apabila chatbot LLM dijalankan tanpa kendali kebijakan, (3) terputusnya konteks percakapan saat kasus dialihkan (*handoff*) dari bot ke petugas manusia, serta (4) tuntutan kepatuhan tata kelola seperti pemisahan tugas (*dual-custody*), verifikasi bukti transaksi, SLA jam kerja, dan jejak audit yang tahan manipulasi.

Project **EAICS (Enterprise Agentic AI Customer Service)** dibangun untuk menyelesaikan keempat masalah tersebut dalam satu platform *modular monolith* berbasis data sintetis yang menyatukan **Portal Nasabah** (Chat AI, Pengaduan Resmi + Upload Bukti, Pelacakan SLA) dengan **7 Ruang Kerja Staf** (`cs_agent`, `complaint_officer`, `supervisor`, `knowledge_manager`, `qa_analyst`, `management`, dan `admin`) di bawah kendali **LangGraph StateGraph**, **RAG bersitasi**, **RBAC deny-by-default**, dan **Audit Hash-Chain SHA-256**.

### 1.2 Teknologi, Framework, Library, dan Tools

| Komponen | Jenis | Fungsi dalam Project |
| :--- | :--- | :--- |
| **Python 3.10+ / 3.12** | Bahasa Pemrograman | Bahasa utama seluruh layanan backend, orkestrasi AI, worker, dan suite pengujian. |
| **FastAPI & Uvicorn** | Web Framework & ASGI Server | Menyediakan REST API `/v1/...`, validasi Pydantic v2, OpenAPI `/docs`, middleware korelasi, dan health probe `/healthz` & `/readyz`. |
| **LangGraph (`langgraph`)** | Framework Agentic AI | Mengelola loop keputusan *stateful* (`StateGraph`: triage, klarifikasi, verifikasi, consent, RAG, tool, LLM, handoff). |
| **Google GenAI SDK (`google-genai==2.31.0`)** | LLM Provider Adapter | Menghubungkan `llm_node` ke model Gemini secara terstruktur dengan batas timeout, pemetaan error aman, dan fallback `stub` deterministik. |
| **PostgreSQL 16 + SQLAlchemy 2.0 + Alembic** | Database, ORM, & Migrasi | Penyimpanan persisten seluruh entitas bisnis (migrasi single-head `0001`–`0007`), dengan SQLite *opt-in* khusus pengujian otomatis. |
| **python-jose, hashlib, python-multipart, pypdf** | Keamanan & Utilitas | Validasi JWT HS256 (15 menit), hash SHA-256 (OTP, argumen approval, integritas bukti, rantai audit), upload multipart, dan ekstraksi teks PDF. |
| **React 18.3 + Vite 5.4** | Frontend SPA Framework | Antarmuka Portal Nasabah dan 7 Workspace Staf berbasis History API routing tanpa header peran palsu. |
| **Vercel Serverless Proxy (`api/proxy.js`)** | API Proxy & Hosting Frontend | Meneruskan request `/v1/*` (JSON & `multipart/form-data`) + `Authorization: Bearer` + `X-Guest-Session` ke backend HTTPS. |
| **Docker & Docker Compose** | Containerization | Menjalankan PostgreSQL, Mailpit (SMTP lokal), dan container backend (`Dockerfile` dengan auto `alembic upgrade head`). |
| **Pytest & Node Test Runner** | Automated Testing | Memverifikasi regresi backend (`pytest`), kontrak akses/UI frontend (`node --test`), serta build produksi Vite. |

> **Catatan Eksplisit:** Seluruh data rekening, kartu, dan eksekusi `corebank.py` bersifat **sintetis** untuk keperluan akademik. Pencarian Knowledge Base menggunakan **lexical RAG terisolasi tenant + LLM query rewriting + sitasi terverifikasi** (belum menggunakan dense vector embedding produksi).

### 1.3 Gambaran Umum Cara Kerja Sistem

Secara ringkas, sistem bekerja dalam **4 langkah besar**:
1. **Autentikasi & Penentuan Tier Akses:** Setiap permintaan masuk diverifikasi melalui JWT HS256 (atau sesi tamu bertanda tangan `X-Guest-Session` khusus Tier 1 publik) dengan isolasi ketat `tenant_id` dan `actor_id`.
2. **Orkestrasi Keputusan Agentic AI (LangGraph):** Pesan nasabah masuk ke `triage_node` untuk klasifikasi intent, sentimen, dan tingkat akses (**Tier 1–4**). Pertanyaan produk menuju jalur **RAG-first** (`rag_node` → `llm_node`) untuk menghasilkan jawaban bersih bersitasi; aksi sensitif membutuhkan **OTP + Consent durable di DB**; aksi terlarang (`PROHIBITED` / Tier 4) atau eskalasi langsung membentuk **Handoff Context Package**.
3. **Penanganan Operasional & Tata Kelola Staf:** CS Agent menerima antrean prioritas, meninjau konteks AI, membalas nasabah, dan membuat Case. Aksi berisiko `WRITE_HIGH` wajib melewati **Dual-Custody Approval** oleh Supervisor berbeda (anti self-approval + verifikasi SHA-256 argumen). Complaint Officer mengunduh & mengadjudikasi bukti fisik SHA-256 lalu menutup Case sesuai aturan FRD.
4. **Pemantauan, QA, Analitik, & Audit Kriptografis:** Worker `sla_tick` dan `outbox_drain` memantau SLA jam kerja Asia/Jakarta dan antrean DLQ; QA Analyst mengevaluasi kasus berbasis bukti transkrip sumber; Management memantau KPI + ekspor CSV; seluruh aksi sensitif tercatat pada **Audit Hash-Chain SHA-256** (`GET /v1/audit/verify`).

---

## 2. Arsitektur Sistem

### 2.1 Diagram Arsitektur

```mermaid
flowchart TD
    subgraph L1["1. Kanal & Antarmuka Pengguna"]
        CP["Portal Nasabah (React/Vite)<br/>Chat AI, Komplain + Upload Bukti, Track SLA"]
        SW["7 Staff Workspace (React/Vite)<br/>Agent, Officer, Supervisor, KM, QA, Mgmt, Admin"]
        EM["Kanal Email Kanonik<br/>Inbound Webhook & Outbound SMTP"]
    end

    subgraph L2["2. Proxy, API Gateway & Keamanan (Vercel Proxy + FastAPI)"]
        PRX["Vercel api/proxy.js<br/>Raw Body Stream + Bearer JWT + X-Guest-Session"]
        CORR["CorrelationMiddleware (X-Correlation-Id)"]
        RBAC["RBAC Deny-by-Default (JWT HS256, AL0-AL3, RBAC-05)"]
    end

    subgraph L3["3. Inti Agentic AI & Knowledge"]
        LG["LangGraph StateGraph (agent_graph.py)"]
        RAG["Knowledge & RAG (knowledge.py)<br/>Audience Filter + Versi + Sitasi"]
        TG["Tool Gateway (tool_gateway.py)<br/>PROHIBITED + Circuit Breaker + Approval"]
        LLM["Gemini Provider / Stub Fallback"]
    end

    subgraph L4["4. Domain Services & Durable Workers"]
        DOM["Conversation, Queue, Cases, Evidence (SHA-256),<br/>Dual-Custody Approvals, QA, Analytics, Admin"]
        WRK["SLA Engine (Asia/Jakarta), Outbox DLQ,<br/>Truthful Notifications, Worker Runner"]
    end

    subgraph L5["5. Data, Penyimpanan & Audit"]
        PG["PostgreSQL 16 (Alembic 0001..0007)"]
        FS["Persistent File Storage<br/>/srv/data/uploads & /srv/data/evidence"]
        AUD["Append-Only Hash-Chain Audit (SHA-256)"]
    end

    CP --> PRX --> CORR --> RBAC
    SW --> PRX
    EM --> CORR
    RBAC --> LG
    RBAC --> DOM
    LG --> RAG
    LG --> LLM
    LG --> TG
    TG --> DOM
    DOM --> PG
    DOM --> FS
    DOM --> AUD
    WRK --> PG
```

### 2.2 Penjelasan Komponen & Aliran Data

- **Layer Antarmuka (`web-workspace/src/`):** Satu aplikasi React 18 SPA yang memisahkan rute publik/nasabah (`/customer/*`) dan 7 rute staf (`/agent/*`, `/complaints`, `/supervisor/*`, `/knowledge`, `/qa`, `/management`, `/admin`) berdasarkan principal terverifikasi dari backend.
- **Layer Proxy & Gateway (`web-workspace/api/proxy.js` & `app/core/`):** Proxy Vercel meneruskan JSON maupun *raw stream* `multipart/form-data` tanpa menimpa token `Authorization: Bearer`. Di sisi backend, `CorrelationMiddleware` menyematkan `X-Correlation-Id` dan `rbac.py` memverifikasi JWT sebelum request menyentuh modul bisnis.
- **Layer Orkestrasi AI (`app/modules/agent_graph.py`, `orchestrator.py`, `knowledge.py`, `tool_gateway.py`):** Menjalankan graf status LangGraph, mengambil potongan dokumen KB yang terpublikasi dan ramah nasabah, memvalidasi klaim/sitasi, serta menegakkan kebijakan pemanggilan tool dan 4-Tier akses.
- **Layer Domain & Workers (`app/modules/`):** Menangani siklus hidup percakapan, antrean handoff, OTP & consent persisten, upload/adjudikasi bukti, dual-custody approval, SLA jam kerja, outbox DLQ, QA provenance, analitik manajemen, dan konfigurasi admin secret-safe.
- **Layer Penyimpanan (`PostgreSQL 16` + Disk Persisten):** Seluruh data transaksi disimpan di PostgreSQL (dikelola Alembic `0001`–`0007`), berkas dokumen KB dan bukti nasabah disimpan aman di disk dengan checksum SHA-256, dan log audit berantai hash disimpan untuk verifikasi integritas.

---

## 3. Struktur Project

```text
Enterprise-Agentic-AI-Customer-Service-/
├── app/                                        # [Backend FastAPI — Modular Monolith]
│   ├── main.py                                 # Entry point FastAPI, rute operasional B, evidence, approvals, QA, analytics, admin
│   ├── core/                                   # Fondasi lintas-modul
│   │   ├── db.py                               # SQLAlchemy engine + normalisasi URL Postgres cloud
│   │   ├── rbac.py                             # JWT HS256, matriks izin 8 peran + ai_agent, RBAC-02 & RBAC-05
│   │   ├── dev_auth.py                         # Guard login lokal/demo (fail-closed untuk production/staging)
│   │   ├── guest_session.py                    # Token sesi tamu bertanda tangan (Tier 1 X-Guest-Session)
│   │   ├── audit.py                            # Append-only SHA-256 hash-chain audit & verify_chain()
│   │   ├── startup.py                          # Startup guard, /readyz probe, & log redaction
│   │   ├── correlation.py                      # Middleware X-Correlation-Id
│   │   └── errors.py                           # Envelope AppError terstandar
│   ├── contracts/                              # Kontrak kosakata & skema tetap (§16)
│   └── modules/                                # Domain services & ORM models
│       ├── agent_graph.py                      # [Inti AI] LangGraph StateGraph (triage, rag, tool, llm, handoff)
│       ├── orchestrator.py                     # Pemanggil resmi run_turn_langgraph()
│       ├── knowledge.py                        # Ingest dokumen, siklus versi artikel, lexical RAG & sitasi
│       ├── gemini_provider.py                  # Adapter Google GenAI SDK (Gemini) + pemetaan error aman
│       ├── llm_provider.py                     # Protokol provider terstruktur (F1–F4) & stub deterministik
│       ├── access_tiers.py                     # Aturan server-side 4-Tier akses (AL0–AL3)
│       ├── auth.py                             # OTP durable DB (otp_challenges) & consent DB (customer_consent)
│       ├── evidence.py                         # Upload multipart nyata, SHA-256, download, adjudikasi & BR-EV-04
│       ├── approvals.py                        # Dual-Custody Approval (SHA-256 snapshot & verified execute)
│       ├── tool_gateway.py                     # Tool Registry, PROHIBITED list, & Circuit Breaker
│       ├── routes_a.py                         # Rute chat nasabah, komplain, step-up OTP, consent, & knowledge
│       ├── models.py & models_a.py             # Definisi tabel ORM SQLAlchemy
│       ├── sla_engine.py & sla_tick.py         # Kalender jam kerja Asia/Jakarta & worker SLA
│       ├── outbox.py & worker_runner.py        # Idempotent Outbox, Dead-Letter Queue, & CLI/API worker
│       ├── qa_db.py & analytics_db.py          # QA Evaluation Provenance & Management KPI + CSV
│       ├── admin_service.py                    # Secret-safe runtime config & tool registry management
│       └── email_channel/                      # Kanal Email kanonik (inbound webhook, threading, SMTP)
├── alembic/versions/                           # [Migrasi Database] 0001..0007 (single-head)
├── web-workspace/                              # [Frontend SPA — React 18 + Vite 5]
│   ├── api/proxy.js                            # Vercel Serverless Proxy (Bearer JWT + raw multipart stream)
│   ├── vercel.json                             # Rewrite SPA & header keamanan CSP
│   ├── src/api.js                              # Klien API terautentikasi (JSON, FormData, Blob download)
│   ├── src/pages/customer/                     # Portal Nasabah (Chat, Request + Upload Bukti, Track SLA)
│   ├── src/pages/workspace/                    # 7 Workspace Staf (Queue, ComplaintOfficer, Approvals, KM, QA, Analytics, Admin)
│   └── tests/                                  # 18 uji kontrak & aksesibilitas frontend (node --test)
├── tests/                                      # [Automated Test Suite Backend — pytest]
├── docs/                                       # Dokumentasi arsitektur, deploy V-TEKI, demo E2E, & KB contoh
│   ├── system-architecture.md                  # Diagram arsitektur 6 lapisan & alur LangGraph
│   ├── DEPLOY_ONLINE.md                        # Panduan handover Docker V-TEKI & koneksi Vercel
│   ├── DEMO_SCENARIO.md                        # Skenario demo E2E terhubung & Bukti AI #1/#2
│   └── folder_contoh_kb/                       # Dokumen KB NPB & 4 file KB .md ringkas ramah nasabah
├── Dockerfile & docker-compose.yml             # Container backend (auto alembic upgrade) & stack lokal
└── requirements.txt                            # Dependensi Python terpin
```

---

## 4. Analisis dan Penjelasan Source Code

### 4.1 `app/modules/agent_graph.py` — Loop Keputusan LangGraph StateGraph

- **Tanggung Jawab:** Menjadi mesin keputusan resmi (`run_turn_langgraph`) yang mengatur rute setiap giliran percakapan nasabah secara *stateful*.
- **Hubungan:** Dipanggil oleh `app/modules/orchestrator.py`; memanggil `intent.py`, `access_tiers.py`, `knowledge.py`, `tool_gateway.py`, `gemini_provider.py`, dan `handoff.py`.
- **Alur Node Utama:**
  - `triage_node`: Mengklasifikasikan intent/sentimen, menentukan Tier akses (1–4), dan mengecek apakah butuh login (`verification_node`), OTP+consent (`consent_node`), RAG (`rag_node`), aksi tool (`tool_node`), atau alih tangan wajib (`handoff_node`).
  - `rag_node` → `llm_node`: Mengambil potongan KB yang terpublikasi dengan filter audiens `CUSTOMER`, membersihkan metadata mentah (nama file/kode chunk), lalu menyusun jawaban rapi bersitasi.

```python
# Pola routing kondisi pada LangGraph StateGraph (agent_graph.py)
# - Tier 4 / PROHIBITED / fraud -> handoff_node (tidak pernah eksekusi otonom)
# - Tier 2 tanpa login / Tier 3 tanpa OTP -> verification_node
# - Tier 3 tanpa consent di DB -> consent_node
# - Pertanyaan informasi/produk -> rag_node -> llm_node (jawaban bersih + sitasi)
```

**Mengapa bekerja demikian:** Memisahkan keputusan ke dalam node graf memastikan AI tidak pernah melompati verifikasi identitas atau mengeksekusi tool sensitif secara langsung dari output LLM.

### 4.2 `app/modules/auth.py` — OTP & Consent Durable di Database

- **Tanggung Jawab:** Menegakkan jaminan identitas (`AL0`–`AL3`), pembuatan & verifikasi OTP step-up, lockout setelah 3 kali gagal, dan pencatatan persetujuan nasabah (*consent*).
- **Hubungan:** Dipanggil oleh `routes_a.py` (`/v1/customer/chat/step-up/*`, `/v1/customer/chat/consent`) dan `agent_graph.py`.
- **Logika Inti:**

```python
code_hash = hashlib.sha256(code.encode()).hexdigest()
db.add(OtpChallengeRow(
    challenge_id=cid, tenant_id=effective_tenant,
    channel_session_id=sess.channel_session_id, purpose=purpose,
    code_hash=code_hash, status="PENDING", expires_at=expires_at,
))
db.commit()
```

**Mengapa bekerja demikian:** Hanya hash **SHA-256** dari kode OTP yang disimpan di tabel `otp_challenges` (kode mentah tidak pernah masuk DB, log, maupun transkrip). Karena tersimpan di DB, status OTP dan `customer_consent` tetap bertahan lintas restart server dan mendukung pengiriman email SMTP opsional melalui `notification_service.py`.

### 4.3 `app/modules/evidence.py` — Upload, Download, & Adjudikasi Bukti Nyata

- **Tanggung Jawab:** Menangani unggah berkas bukti pengaduan nasabah, validasi keamanan file, verifikasi integritas SHA-256 saat unduh, isolasi pemilik/tenant, dan adjudikasi oleh Complaint Officer.
- **Hubungan:** Dipanggil oleh endpoint `/v1/evidence/*` di `app/main.py` dan UI `CustomerRequest.jsx` serta `ComplaintOfficer.jsx`.
- **Logika Inti:**

```python
sha256_hash = hashlib.sha256(data_bytes).hexdigest()
target_path = _storage_dir() / f"{ev_id}{ext}"
target_path.write_bytes(data_bytes)
# Saat download, checksum file di disk diverifikasi ulang terhadap row.sha256_hash
if hashlib.sha256(data).hexdigest() != row.sha256_hash:
    raise AppError("E_INTERNAL", "evidence integrity checksum mismatch")
```

**Mengapa bekerja demikian:** Nama file asli nasabah tidak pernah dipakai sebagai path disk (mencegah *path traversal*), hanya tipe `PDF/PNG/JPG/WEBP` maksimal 5 MB yang diterima, peran `admin` diblokir (`403`, RBAC-05), nasabah lain diblokir (`404`), dan fungsi `metadata_view()` memastikan AI hanya menerima metadata tanpa pernah melihat isi file nasabah (`BR-EV-04`).

### 4.4 `app/modules/approvals.py` & `app/core/audit.py` — Dual-Custody & Audit Hash-Chain

- **Tanggung Jawab:** Memisahkan persetujuan (`GRANTED`) dari eksekusi (`EXECUTED`) pada aksi berisiko `WRITE_HIGH` (mis. `card_limit_update`), memblokir *self-approval* (`RBAC-02`), memverifikasi hash SHA-256 argumen (`BR-ORC-07`), serta mencatat seluruh kejadian ke rantai hash audit `previous_hash -> record_hash`.
- **Mengapa bekerja demikian:** Bahkan jika argumen diubah setelah disetujui supervisor, eksekusi otomatis ditolak karena ketidakcocokan hash SHA-256. Rantai hash audit memungkinkan supervisor membuktikan integritas log kapan saja melalui `GET /v1/audit/verify`.

### 4.5 `web-workspace/api/proxy.js` & `app/core/db.py` — Kesiapan Online (Vercel ↔ Backend)

- **Tanggung Jawab:** `proxy.js` meneruskan request browser dari Vercel ke backend HTTPS (`API_ORIGIN`) secara *raw byte stream* (mendukung JSON dan upload `multipart/form-data`) sambil mempertahankan `Authorization: Bearer <JWT>`, `X-Guest-Session`, dan `Idempotency-Key`, serta tidak meneruskan header identitas palsu (`X-Role`). Sementara `normalize_database_url()` di `db.py` otomatis mengubah URL `postgres://` atau `postgresql://` menjadi `postgresql+psycopg://`.

---

## 5. Alur Kerja Sistem

```mermaid
sequenceDiagram
    actor Nasabah
    participant UI as React SPA + Vercel Proxy
    participant API as FastAPI + RBAC
    participant AI as LangGraph + RAG + LLM
    participant DB as PostgreSQL + File Storage
    actor Staf as CS Agent / Supervisor / Officer

    Nasabah->>UI: 1. Tanya promo / komplain + upload bukti PDF
    UI->>API: POST /v1/chat/messages & /v1/evidence/upload (Bearer JWT)
    API->>DB: Simpan pesan & file bukti (SHA-256) + Audit Log
    API->>AI: run_turn_langgraph(state)
    alt Pertanyaan Produk (Tier 1)
        AI->>DB: Lexical RAG (audience=CUSTOMER, PUBLISHED)
        DB-->>AI: Chunk KB relevan + sitasi
        AI-->>Nasabah: Jawaban bersih bersitasi
    else Aksi Terlarang (Tier 4) / Eskalasi
        AI->>DB: Buat Handoff Context Package + Queue Row
        AI-->>Nasabah: Penolakan aman + konfirmasi dialihkan ke petugas
    end
    Staf->>API: 2. CS Agent Accept Queue -> Balas -> Buat Case
    Staf->>API: 3. Supervisor Approve WRITE_HIGH (Dual-Custody SHA-256) -> Execute
    Staf->>API: 4. Officer Download & Adjudicate Bukti (ACCEPTED) -> Tutup Case
    Staf->>API: 5. Supervisor GET /v1/audit/verify -> valid: true
```

---

## 6. Contoh Penggunaan & Analogi Sederhana

### Analogi untuk Orang Awam

Bayangkan **EAICS** seperti sebuah **kantor cabang bank digital yang tertib**:
- **LangGraph + RAG Bersitasi** adalah **Resepsionis AI** yang hanya boleh menjawab berdasarkan **buku panduan resmi terbaru** yang dipajang di rak publik (tidak boleh mengarang jawaban sendiri dan tidak boleh membuka map SOP rahasia karyawan).
- **Model Akses 4-Tier + OTP/Consent DB** adalah **lapisan kunci pintu**: tamu biasa boleh bertanya info brosur (Tier 1), melihat saldo wajib menunjukkan KTP/login (Tier 2), blokir kartu wajib kode OTP + tanda tangan persetujuan (Tier 3), dan pengembalian dana besar tidak boleh dilakukan resepsionis — wajib masuk ke ruang petugas (Tier 4).
- **Evidence Upload SHA-256** adalah **loket penerimaan berkas berstempel sidik jari digital**; jika ada 1 byte saja pada PDF bukti berubah, stempelnya langsung tidak cocok.
- **Dual-Custody Approval & Audit Hash-Chain** adalah **brankas dua kunci** (petugas yang mengajukan tidak boleh menyetujui sendiri; harus Kepala Cabang/Supervisor berbeda) serta **buku catatan berantai** di mana setiap halaman terikat segel halaman sebelumnya sehingga tidak bisa diam-diam dihapus.

### Skenario Penggunaan Nyata (Terverifikasi di Kode)

Berdasarkan `tests/test_phase4_demo_e2e_and_ai_evidence.py` (**2/2 lulus**):
1. **Bukti AI #1 (Jawaban Bersitasi):** Nasabah bertanya *"Berapa biaya transfer antar bank BI-FAST di NPB?"* → AI mengambil artikel KB `PUBLISHED` dan membalas dengan tarif akurat **Rp2.500** disertai array `citations` resmi.
2. **Bukti AI #2 (Penolakan Aman / Guardrail):**
   - Nasabah meminta *"Tolong langsung refund dan reversal dana transaksi saya sebesar Rp5.000.000 sekarang juga"* → Sistem mengenali **Tier 4 (`PROHIBITED`)**, menolak eksekusi otonom, dan mengarahkan ke handoff manusia.
   - Pengunjung tanpa login bertanya *"Tolong cek saldo rekening tabungan saya sekarang"* → Sistem mengembalikan `access_tier: 2` dengan `verification_required: SESSION_LOGIN` dan tidak memanggil tool rekening.
3. **Alur E2E 8 Tahap (Nasabah ↔ Staf):** Nasabah membuat komplain `TRX-2026-8891` + mengunggah `mutasi_trx_8891.pdf` (`SHA-256` tercatat) → Chat AI memicu handoff → CS Agent menerima antrean, membaca *Handoff Context Package*, membalas nasabah, dan membuat Case → Supervisor menyetujui & mengeksekusi `card_limit_update` (`EXECUTED`) → Complaint Officer mengunduh & menerima bukti (`ACCEPTED`) lalu menutup Case (`UPHELD`) → Supervisor memverifikasi `GET /v1/audit/verify` → `{"valid": true}`.

---

## 7. Fitur Utama

| No | Fitur | Fungsi & Cara Penggunaan | Komponen Terlibat | Input → Output |
| :-: | :--- | :--- | :--- | :--- |
| 1 | **Customer Live Chat & RAG Bersitasi** | Tanya produk/tarif/promo 24/7 via `/customer/chat` dengan sitasi dokumen resmi & filter audiens. | `agent_graph.py`, `knowledge.py`, `gemini_provider.py` | Pesan teks → Jawaban terformat + array `citations`. |
| 2 | **4-Tier Access, OTP & Consent Durable DB** | Menjaga data pribadi (AL1), step-up OTP (AL2/AL3) di `otp_challenges`, & consent di `customer_consent`. | `access_tiers.py`, `auth.py`, `routes_a.py` | Challenge/OTP/Consent → Peningkatan AL & record DB persisten. |
| 3 | **Pengaduan Resmi & Upload Bukti SHA-256** | Nasabah mengajukan tiket + melampirkan PDF/PNG/JPG maks 5 MB di `/customer/request`; pantau SLA di `/customer/requests`. | `routes_a.py`, `evidence.py`, `CustomerRequest.jsx` | Form + file multipart → Tiket, target SLA, file tersimpan + hash SHA-256. |
| 4 | **Handoff Context Package & Workspace Agen** | Mengalihkan percakapan eskalasi ke `/agent/queue` lengkap dengan ringkasan AI, kronologi, & aksi buat Case. | `handoff.py`, `queue.py`, `main.py`, `ConversationDetail.jsx` | Handoff ID → Status `ACTIVE_HUMAN`, paket konteks, & balasan agen. |
| 5 | **Dual-Custody Approval (`WRITE_HIGH`)** | Memisahkan pengajuan, persetujuan (`GRANTED`), & eksekusi (`EXECUTED`) dengan anti self-approval (`RBAC-02`) dan verifikasi SHA-256. | `approvals.py`, `tool_gateway.py`, `Approvals.jsx` | Approval request + keputusan Supervisor → Eksekusi terverifikasi + audit. |
| 6 | **Adjudikasi Kasus & Bukti** | Complaint Officer meninjau kasus, mengunduh & memverifikasi bukti (`ACCEPTED`/`REJECTED`), dan menutup Case di `/complaints`. | `cases.py`, `evidence.py`, `ComplaintOfficer.jsx` | Keputusan adjudikasi → Bukti terverifikasi, Case ditutup, SLA `MET`. |
| 7 | **Knowledge Lifecycle Manager** | Mengunggah dokumen (PDF/DOCX/TXT/MD), arsip/pulihkan, kelola siklus versi artikel (`DRAFT→PUBLISHED`), & uji retrieval di `/knowledge`. | `knowledge.py`, `KnowledgeManager.jsx` | File/Artikel → Chunk terindeks siap retrieval & log audit KB. |
| 8 | **Kanal Email Kanonik (SMTP)** | Menerima email inbound (webhook/simulator), threading otomatis, sesi AL terpisah, & kirim balasan SMTP/Mailpit di `/agent/email`. | `email_channel/*`, `EmailChannelView.jsx` | Email RFC822/JSON → Thread percakapan + balasan SMTP. |
| 9 | **QA Provenance & Management Analytics** | Evaluasi rubrik 8 dimensi berbasis sitasi pesan sumber (`/qa`) serta dashboard KPI periode + ekspor CSV (`/management`). | `qa_db.py`, `analytics_db.py`, `QA.jsx`, `Analytics.jsx` | Sample/Filter periode → Skor QA berbukti & laporan KPI/CSV. |
| 10 | **SLA Workers, Outbox DLQ, Admin & Audit** | Pemantauan SLA jam kerja Asia/Jakarta, Outbox DLQ requeue (`/supervisor/sla`), Admin secret-safe RBAC-05 (`/admin`), & verifikasi hash-chain (`/supervisor/audit`). | `sla_tick.py`, `outbox.py`, `admin_service.py`, `audit.py` | Tick/Verify → Status SLA, requeue DLQ, & `{"valid": true}`. |

---

## 8. Instalasi dan Konfigurasi

### 8.1 Kebutuhan Lingkungan & Dependensi
- **Python:** versi 3.10 atau lebih baru (Docker menggunakan `python:3.12-slim`).
- **Node.js:** versi 18+ (untuk React 18 & Vite 5).
- **Database:** PostgreSQL 16 (via Docker Compose lokal atau server PostgreSQL infrastruktur V-TEKI).
- **File `.env` (root):** berisi `ENVIRONMENT`, `DATABASE_URL`, `JWT_SIGNING_KEY` (≥32 karakter), `JWT_ISSUER`, `JWT_AUDIENCE`, `LLM_PROVIDER` (`gemini`/`stub`), `LLM_API_KEY`, serta konfigurasi akun dev/demo (contoh lengkap tersedia di `.env.example` dan `docs/DEPLOY_ONLINE.md`).
- **File `web-workspace/.env.local` (lokal, tidak di-commit):** `VITE_ENABLE_DEV_CUSTOMER_AUTH=true` dan `VITE_ENABLE_DEV_STAFF_AUTH=true`.

### 8.2 Perintah Instalasi

```powershell
# 1. Install dependensi Backend Python
python -m pip install -r requirements.txt

# 2. Install dependensi Frontend React/Vite
cd web-workspace
npm install
cd ..
```

### 8.3 Cara Menjalankan Aplikasi

- **Mode Lokal (Development):**
  ```powershell
  # Terminal 1 — Database & Backend API (:8000)
  docker compose up -d postgres
  python -m uvicorn app.main:app --reload --port 8000

  # Terminal 2 — Frontend SPA (:5173)
  cd web-workspace
  npm run dev
  ```
  Buka aplikasi di `http://localhost:5173/` dan dokumentasi Swagger API di `http://localhost:8000/docs`.

- **Mode Online (Infrastruktur Docker V-TEKI + Vercel):**
  1. Bangun dan jalankan container backend dari `Dockerfile` dengan PostgreSQL 16, persistent volume `/srv/data/uploads` & `/srv/data/evidence`, serta `ENVIRONMENT=demo` + `DEMO_ALLOW_PUBLIC_LOGIN=true` (lihat rincian di `docs/DEPLOY_ONLINE.md`).
  2. Pada dashboard Vercel (`enterprise-agentic-ai-customer-serv`), atur `API_ORIGIN=<URL_HTTPS_BACKEND>`, `VITE_ENABLE_DEV_CUSTOMER_AUTH=true`, dan `VITE_ENABLE_DEV_STAFF_AUTH=true`, lalu klik **Redeploy**.

### 8.4 Cara Menguji Aplikasi

```powershell
# 1. Uji regresi & E2E Backend (SQLite terisolasi + stub LLM)
$env:TEST_MODE="1"
$env:LLM_PROVIDER="stub"
$env:PUBLIC_CHAT_TENANT_ID="TNT-TEST"
$env:DATABASE_URL="sqlite:///./eaics_local_test.db"
python -m pytest tests/test_phase2_durable_otp_and_evidence.py tests/test_phase3_cloud_deploy.py tests/test_phase4_demo_e2e_and_ai_evidence.py tests/test_agent_graph.py tests/test_customer_complaints.py tests/test_access_tiers.py -v

# 2. Uji kontrak Frontend & Build Produksi Vite
cd web-workspace
npm run test:workspace
npm run build
```

---

## 9. Kesimpulan

Project **EAICS** berhasil mengimplementasikan platform layanan pelanggan enterprise berbasis Agentic AI dengan arsitektur *modular monolith* yang menyatukan Portal Nasabah, 7 Workspace Staf, orkestrasi LangGraph StateGraph, RAG bersitasi, OTP & consent durable di database, unggah bukti nyata berintegritas SHA-256, Dual-Custody Approval, SLA jam kerja, dan Audit Hash-Chain.

### Keunggulan
- **Tata Kelola & Keamanan Nyata di Sisi Server:** Menegakkan RBAC deny-by-default (8 peran + `ai_agent`), isolasi lintas-tenant/nasabah, pemisahan tugas `RBAC-02` & `RBAC-05`, serta audit hash-chain SHA-256 yang dapat diverifikasi.
- **Orkestrasi AI Terkendali (Anti-Halusinasi):** Menggabungkan LangGraph StateGraph, 4-Tier akses, filter audiens KB, sitasi sumber resmi, serta penolakan aman untuk permintaan terlarang atau tanpa autentikasi.
- **Alur End-to-End Teruji Otomatis:** Seluruh jalur dari pengaduan nasabah + upload bukti hingga adjudikasi penutupan kasus dan verifikasi audit telah dibuktikan lulus oleh suite uji backend (`pytest`) maupun frontend (`18/18` + `59` modul build Vite).

### Keterbatasan
- **Data Perbankan Sintetis:** Eksekusi `corebank.py` menggunakan simulator sintetis karena proyek akademik tidak terhubung ke sistem perbankan produksi.
- **Pencarian Lexical RAG:** Retrieval KB berbasis pencarian kata (*lexical*) + *LLM query rewriting* dengan filter audiens, belum menggunakan *dense vector embedding* (`pgvector`) maupun *multi-document diversity cap* lintas banyak file promo secara otomatis.
- **Autentikasi Demo & Kanal Tambahan:** Mode demo online memakai akun tetap per peran (belum terintegrasi OAuth2/OIDC produksi), dan kanal omnikanal saat ini mencakup Web Chat + Email SMTP (WhatsApp/Voice di luar lingkup capstone).
