# Panduan Deploy Online EAICS (Backend Infrastruktur V-TEKI / Docker + Frontend Vercel)

Panduan ini menjelaskan paket serah-terima (*handover*) dan langkah deploy backend **EAICS (FastAPI + PostgreSQL)** pada infrastruktur server **V-TEKI** (Docker / Docker Compose) serta penyambungannya dengan frontend **Vercel** (`https://enterprise-agentic-ai-customer-serv.vercel.app`) untuk keperluan demo dan evaluasi Capstone Project.

---

## 1. Deploy Backend + PostgreSQL pada Infrastruktur V-TEKI (Docker)

### A. Kebutuhan Infrastruktur Server V-TEKI
1. **Container Runtime:** Docker / Docker Compose (image dibangun langsung dari `Dockerfile` di root repositori).
2. **Database:** PostgreSQL 16 (dapat memakai instance PostgreSQL milik V-TEKI atau container `postgres` pada `docker-compose.yml`).
3. **Persistent Volume (Wajib agar file tidak hilang saat restart):**
   - `/srv/data/uploads` — penyimpanan dokumen Knowledge Base yang diunggah.
   - `/srv/data/evidence` — penyimpanan berkas bukti pengaduan nasabah (PDF/PNG/JPG/WEBP, integritas SHA-256).
4. **HTTPS Public Endpoint:** Reverse proxy (Nginx/Caddy/Traefik/Cloudflare milik V-TEKI) yang meneruskan domain HTTPS publik (mis. `https://eaics-api.v-teki.com`) ke port container (`PORT`, default `8000`).
5. **Startup Otomatis:** `Dockerfile` otomatis menjalankan `alembic upgrade head` (migrasi `0001`–`0007`) lalu `uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}`.

### B. Environment Variables Backend (Diisi oleh Tim Infrastruktur V-TEKI)
```env
ENVIRONMENT=demo
DEMO_ALLOW_PUBLIC_LOGIN=true
DEV_CUSTOMER_AUTH_ENABLED=true
DEV_STAFF_AUTH_ENABLED=true
OTP_SIMULATOR_ENABLED=true
AUTO_CREATE_SCHEMA=true

# URL PostgreSQL (format postgres:// atau postgresql:// otomatis dinormalisasi ke postgresql+psycopg://)
DATABASE_URL=postgresql+psycopg://eaics:GANTI_PASSWORD_DB@postgres:5432/eaics

# JWT HS256 (JWT_SIGNING_KEY wajib >= 32 karakter acak)
JWT_ISSUER=eaics-demo
JWT_AUDIENCE=eaics-api
JWT_SIGNING_KEY=GANTI_DENGAN_KUNCI_ACAK_MINIMAL_32_KARAKTER

# Tenant & CORS (dikunci ke origin frontend Vercel)
PUBLIC_CHAT_TENANT_ID=tenant-demo-001
DEV_TENANT_ID=tenant-demo-001
CORS_ALLOWED_ORIGINS=https://enterprise-agentic-ai-customer-serv.vercel.app

# LLM Provider (gunakan 'gemini' + API key, atau 'stub' untuk mode offline deterministik)
LLM_PROVIDER=gemini
LLM_MODEL=gemini-2.5-flash
LLM_TIMEOUT_MS=20000
LLM_API_KEY=ISI_API_KEY_GEMINI

# Akun Demo Nasabah (password wajib >= 20 karakter)
DEV_CUSTOMER_USERNAME=customer_demo
DEV_CUSTOMER_PASSWORD=DemoCustomerPass!2026
DEV_CUSTOMER_ID=CUST-DEMO-001

# Akun Demo 7 Peran Staf (password masing-masing wajib >= 20 karakter)
DEV_STAFF_ACCOUNTS={"agent_demo":{"password":"DemoAgentPassword!2026","actor_id":"STAFF-AGT-001","role":"cs_agent","tenant_id":"tenant-demo-001"},"officer_demo":{"password":"DemoOfficerPass!2026","actor_id":"STAFF-OFF-001","role":"complaint_officer","tenant_id":"tenant-demo-001"},"supervisor_demo":{"password":"DemoSupervisor!2026!","actor_id":"STAFF-SUP-001","role":"supervisor","tenant_id":"tenant-demo-001"},"km_demo":{"password":"DemoKnowledgeMgr!2026","actor_id":"STAFF-KM-001","role":"knowledge_manager","tenant_id":"tenant-demo-001"},"qa_demo":{"password":"DemoQaAnalystPass!2026","actor_id":"STAFF-QA-001","role":"qa_analyst","tenant_id":"tenant-demo-001"},"mgmt_demo":{"password":"DemoManagement!2026!","actor_id":"STAFF-MGT-001","role":"management","tenant_id":"tenant-demo-001"},"admin_demo":{"password":"DemoAdminSystem!2026","actor_id":"STAFF-ADM-001","role":"admin","tenant_id":"tenant-demo-001"}}
```

### C. Verifikasi Backend V-TEKI Sudah Aktif
Setelah container berjalan dan diekspos HTTPS, pastikan kedua endpoint berikut mengembalikan HTTP `200 OK`:
- `GET https://<domain-backend-vteki>/healthz` → `{"status": "ok", ...}`
- `GET https://<domain-backend-vteki>/readyz` → `{"status": "ready", ...}`

---

## 2. Hubungkan Frontend Vercel ke Backend V-TEKI

1. Buka dashboard **Vercel** untuk project `enterprise-agentic-ai-customer-serv`.
2. Masuk ke **Settings → Environment Variables**, lalu tambahkan/perbarui (centang **Production** & **Preview**):
   - `API_ORIGIN` = `https://<domain-backend-vteki>` *(HTTPS, tanpa `/` di akhir)*
   - `VITE_ENABLE_DEV_CUSTOMER_AUTH` = `true`
   - `VITE_ENABLE_DEV_STAFF_AUTH` = `true`
3. Buka tab **Deployments → Redeploy** (pastikan branch `main` terbaru yang sudah berisi perbaikan `web-workspace/api/proxy.js` ikut ter-deploy).
4. Uji di `https://enterprise-agentic-ai-customer-serv.vercel.app/`:
   - Login sebagai Knowledge Manager (`km_demo`) → buka `/knowledge` → unggah dokumen KB dari `docs/folder_contoh_kb/` agar AI memiliki bahan sitasi resmi.
   - Uji alur lengkap sesuai [docs/DEMO_SCENARIO.md](./DEMO_SCENARIO.md).

---

## 3. Batas Keamanan Mode Demo Online
- `ENVIRONMENT=demo` + `DEMO_ALLOW_PUBLIC_LOGIN=true` **tetap menegakkan JWT HS256 (masa berlaku 15 menit)** dan **RBAC server-side penuh** (tidak pernah memercayai header `X-Role`).
- `ENVIRONMENT=production` dan `staging` tetap **fail-closed** menolak flag login demo/dev.
- `CORS_ALLOWED_ORIGINS` dikunci hanya ke domain frontend Vercel yang diizinkan.
