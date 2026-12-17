# Kesimpulan Revisi Berdasarkan Hasil Percobaan Live Chat & Online EAICS

Dokumen ini merangkum temuan nyata dari hasil pengujian langsung **Customer Live Chat (Agentic AI + RAG)** dan **Deployment Online (Vercel + Tunnel)**, beserta daftar revisi prioritas yang perlu diselesaikan tim sebelum presentasi akhir.

---

## 1. Ringkasan 5 Bagian yang Perlu Direvisi

| No | Prioritas | Bagian & Lokasi File | Masalah yang Ditemukan Saat Percobaan | Solusi / Revisi yang Dibutuhkan |
| :-: | :---: | :--- | :--- | :--- |
| **1** | **Tinggi** | **Multi-Document Retrieval (RAG)**<br>`app/modules/knowledge.py`<br>`app/modules/agent_graph.py` (`rag_node`) | Saat terdapat **2 file promo berbeda**, AI hanya menyarankan promo dari file pertama dan melewatkan promo ke-2 (serta promo baru lain yang nanti diunggah). | Terapkan *per-document diversity cap* (membatasi jumlah chunk per file agar retrieval mengambil potongan terbaik dari **semua dokumen promo aktif**, bukan hanya 1 file teratas). |
| **2** | **Tinggi** | **Memori Percakapan Multi-Turn**<br>`app/modules/agent_graph.py` (`rag_node`, `llm_node`)<br>`app/modules/gemini_provider.py` | AI baru membaca 1 pertanyaan sebelumnya (`_previous_customer_question`), belum mengingat keseluruhan alur percakapan dari awal sampai terbaru sehingga kurang adaptif pada pertanyaan lanjutan (*follow-up*). | Ambil **6–8 pesan terakhir** dalam `conversation_id` yang sama dari `MessageRow` dan kirimkan ke *query rewriting* serta prompt `llm_node` agar jawaban selalu relevan (*relate*) hingga masalah nasabah selesai. |
| **3** | **Tinggi** | **Normalisasi Singkatan & Bahasa Santai Indonesia**<br>`app/modules/knowledge.py`<br>`app/modules/intent.py` | Ketikan singkat/informal nasabah (mis. `cb`, `tf`, `trf`, `adm`, `rek`, `blkr`, `krt`, `otp gk masuk`, `dobel`, `kepotong 2x`) berisiko meleset di pencarian *lexical* bila tidak tertulis persis di dokumen KB. | Tambahkan kamus normalisasi singkatan & sinonim Bahasa Indonesia ringan sebelum pencarian *lexical* di `knowledge.py` (melengkapi *KB-aware LLM query rewriting* yang sudah ada). |
| **4** | **Sedang** | **Pemisahan Dokumen SOP Internal vs KB Nasabah**<br>`app/modules/knowledge.py`<br>`app/modules/models_a.py` + `KnowledgeManager.jsx` | Dokumen panduan/SOP internal yang berisi teks *"Jawaban yang diharapkan:"* dan *"4.4 Pertanyaan yang Membutuhkan Klarifikasi"* ikut terambil dan tampil mentah di chat nasabah. | 1. Segera **arsipkan/hapus** dokumen SOP/panduan prompt dari Knowledge Base customer.<br>2. Tambahkan pilihan audiens (**`CUSTOMER` vs `INTERNAL`**) pada unggah dokumen + filter pengaman agar teks meta-instruksi tidak pernah tampil ke nasabah. |
| **5** | **Kritis (Presentasi)** | **Hosting Backend 24/7 (Anti Error HTTP 530)**<br>Infrastruktur Backend + Vercel `API_ORIGIN` | Menggunakan Cloudflare Quick Tunnel dari laptop lokal memicu **HTTP 530** setiap kali tunnel mati, laptop tidur, atau URL `trycloudflare.com` berubah. | Pindahkan backend ke server 24 jam (infrastruktur Docker **V-TEKI**, atau alternatif gratis permanen **Hugging Face Spaces Docker + Neon.tech PostgreSQL**), lalu pasang URL HTTPS tetapnya pada `API_ORIGIN` di Vercel + **Redeploy**. |

---

## 2. Urutan Eksekusi Cepat Sebelum Presentasi

1. **Perbaiki Kestabilan Online (Poin #5):** Pastikan backend online 24/7 dan 3 Environment Variables di Vercel (`API_ORIGIN`, `VITE_ENABLE_DEV_CUSTOMER_AUTH=true`, `VITE_ENABLE_DEV_STAFF_AUTH=true`) aktif agar link `https://enterprise-agentic-ai-customer-serv.vercel.app/` tidak pernah terkena error `530`.
2. **Rapikan Isi Knowledge Base (Poin #4):**
   - Arsipkan/hapus dokumen panduan SOP internal yang membocorkan teks *"Jawaban yang diharapkan"*.
   - Unggah 4 file KB bersih ramah nasabah yang sudah disiapkan di `docs/folder_contoh_kb/`:
     - `kb_promo_dan_layanan_nexora_ringkas.md` (ringkas per program, tidak memuntahkan seluruh dokumen)
     - `kb_faq_bahasa_sehari_hari_nexora.md` (memetakan singkatan & bahasa santai Indonesia)
     - `kb_panduan_bertahap_dan_tindak_lanjut_nexora.md` (penjelasan sederhana & langkah bertahap)
     - `kb_katalog_semua_promo_aktif_nexora.md` (indeks gabungan seluruh promo aktif)
3. **Tingkatkan Kualitas AI di Kode (Poin #1, #2, #3):**
   - Terapkan *multi-document diversity retrieval*, *multi-turn conversation memory*, dan normalisasi singkatan Indonesia di `app/modules/knowledge.py` & `app/modules/agent_graph.py`.
   - Wajib verifikasi regresi dengan:
     ```powershell
     python -m pytest tests/test_agent_graph.py tests/test_customer_complaints.py -v
     ```

---

## 3. Catatan Pengingat Pengumpulan Email
- Kirim ke `idha.kristiana@v-teki.com` dengan subjek `[Capstone] enagent-1 – Enterprise Agentic AI Customer Service (EAICS)`:
  - Link Repository GitHub (`main` terbaru)
  - File `.env` (via email saja, jangan di-commit ke Git)
  - Link aplikasi online + daftar akun demo per peran (8 peran)
- Pastikan aplikasi online **sudah dites langsung dari browser (bisa dibuka, login, chat AI, dan data tampil)** sebelum email dikirim dan sebelum presentasi.
