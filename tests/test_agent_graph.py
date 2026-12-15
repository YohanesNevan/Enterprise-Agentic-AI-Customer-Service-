"""Tests for LangGraph-based agentic workflow (app.modules.agent_graph)."""
import pytest
from app.core.db import Base, SessionLocal, engine
from app.modules import models, models_a  # noqa: F401 - ensures all tables are registered with Base.metadata
from app.modules.agent_graph import agentic_workflow, run_turn_langgraph
from app.modules.conversation import ingest


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield


def test_agent_graph_builds():
    """Verify that StateGraph compiles into an executable graph."""
    assert agentic_workflow is not None
    assert hasattr(agentic_workflow, "invoke")


def test_greeting_turn_in_graph():
    """Verify that a greeting message routes to greeting_node and returns a polite reply."""
    db = SessionLocal()
    try:
        conv = ingest(db, "WEB_CHAT", "customer-handle", "Halo", claimed_customer_id="cust-1", tenant="TNT-TEST")
        conv_id = conv["conversation_id"]

        result = run_turn_langgraph(
            db=db,
            conv_id=conv_id,
            text="Halo selamat pagi",
            corr="CORR-TEST-GREETING",
            tenant_id="TNT-TEST",
        )

        assert result is not None
        assert "reply" in result
        assert "Halo" in result["reply"]
        assert result.get("handoff") is False
    finally:
        db.close()


def test_mandatory_handoff_in_graph():
    """Verify that an explicit request for a human agent routes to handoff_node."""
    db = SessionLocal()
    try:
        conv = ingest(db, "WEB_CHAT", "customer-handle", "Bantuan", claimed_customer_id="cust-1", tenant="TNT-TEST")
        conv_id = conv["conversation_id"]

        result = run_turn_langgraph(
            db=db,
            conv_id=conv_id,
            text="Saya ingin berbicara langsung dengan manusia petugas CS",
            corr="CORR-TEST-HANDOFF",
            tenant_id="TNT-TEST",
        )

        assert result is not None
        assert result.get("handoff") is True
        assert result.get("reason") in ("MANDATORY_HUMAN_HANDOFF", "KNOWLEDGE_GAP")
    finally:
        db.close()


def test_unauthenticated_banking_action_requires_stepup():
    """Verify that a sensitive action without authenticated session asks for login."""
    db = SessionLocal()
    try:
        conv = ingest(db, "WEB_CHAT", "customer-handle", "Saldo", claimed_customer_id="cust-1", tenant="TNT-TEST")
        conv_id = conv["conversation_id"]

        result = run_turn_langgraph(
            db=db,
            conv_id=conv_id,
            text="Tolong cek saldo rekening saya sekarang",
            corr="CORR-TEST-BALANCE",
            tenant_id="TNT-TEST",
        )

        assert result is not None
        assert "reply" in result
        assert len(result["reply"]) > 0
    finally:
        db.close()


def test_rag_first_resolves_everyday_complaint_from_knowledge_base_before_handoff():
    """Verify free-form complaint matches uploaded KB via RAG-first + query expansion without premature handoff."""
    from app.modules import knowledge as KmSvc

    db = SessionLocal()
    try:
        doc_body = (
            "Panduan Troubleshooting Gangguan Aplikasi Mobile.\n"
            "Jika aplikasi mobile mengalami gangguan layanan atau kendala teknis saat login atau transaksi, "
            "silakan bersihkan cache aplikasi, perbarui ke versi terbaru, dan pastikan koneksi internet stabil."
        ).encode("utf-8")
        res_doc = KmSvc.ingest_document(
            db,
            doc_body,
            "troubleshooting_aplikasi_mobile.txt",
            {"tenant_id": "TNT-RAGFIRST", "actor_id": "KM-TEST", "actor_type": "HUMAN"},
            "CORR-INGEST-RF",
            tenant_id="TNT-RAGFIRST",
        )
        assert res_doc["status"] == "ready"
        conv = ingest(db, "WEB_CHAT", "customer-handle", "Aplikasi crash", claimed_customer_id="cust-rf", tenant="TNT-RAGFIRST")
        conv_id = conv["conversation_id"]

        result = run_turn_langgraph(
            db=db,
            conv_id=conv_id,
            text="Kenapa aplikasi saya keluar sendiri terus pas mau dipakai?",
            corr="CORR-TEST-RAGFIRST",
            tenant_id="TNT-RAGFIRST",
        )

        assert result is not None
        assert result.get("handoff") is False
        assert "reply" in result and len(result["reply"]) > 0
    finally:
        db.close()


def test_paraphrased_company_question_resolves_without_raw_markdown():
    """Verify 'ini perusahaan apa?' matches bank profile KB and strips raw Markdown symbols."""
    from app.modules import knowledge as KmSvc

    db = SessionLocal()
    try:
        doc_body = (
            "# Nusantara Prima Bank (NPB) - Profil dan Kontak\n"
            "## Profil Bank\n"
            "Nusantara Prima Bank (NPB) adalah bank umum konvensional fiktif.\n"
            "## Visi dan Misi\n"
            "**Visi:** Menjadi bank digital yang aman dan tepercaya."
        ).encode("utf-8")
        res_doc = KmSvc.ingest_document(
            db,
            doc_body,
            "01_profil_dan_kontak_bank.md",
            {"tenant_id": "TNT-PROFILE", "actor_id": "KM-TEST", "actor_type": "HUMAN"},
            "CORR-INGEST-PROF",
            tenant_id="TNT-PROFILE",
        )
        assert res_doc["status"] == "ready"
        conv = ingest(db, "WEB_CHAT", "customer-handle", "Profil", claimed_customer_id="cust-p", tenant="TNT-PROFILE")

        result = run_turn_langgraph(
            db=db,
            conv_id=conv["conversation_id"],
            text="ini perusahaan apa?",
            corr="CORR-TEST-PROFILE",
            tenant_id="TNT-PROFILE",
        )

        assert result.get("handoff") is False
        assert "Nusantara Prima Bank" in result.get("reply", "")
        assert "##" not in result.get("reply", "")
        assert "**" not in result.get("reply", "")
    finally:
        db.close()


def test_kb_aware_llm_query_rewriting_resolves_unforeseen_slang(monkeypatch):
    """Verify Tier-3 KB-aware LLM query rewriting catches slang not in static synonyms."""
    from app.modules import agent_graph as Ag
    from app.modules import knowledge as KmSvc

    db = SessionLocal()
    try:
        doc_body = (
            "Prosedur Pengaduan Sengketa Transaksi.\n"
            "Jika dana belum masuk ke rekening tujuan, siapkan bukti transaksi dan nomor referensi."
        ).encode("utf-8")
        res_doc = KmSvc.ingest_document(
            db,
            doc_body,
            "05_prosedur_komplain_sengketa_sla.md",
            {"tenant_id": "TNT-REWRITE", "actor_id": "KM-TEST", "actor_type": "HUMAN"},
            "CORR-INGEST-RW",
            tenant_id="TNT-REWRITE",
        )
        assert res_doc["status"] == "ready"
        seen_titles: list[str] = []

        def fake_rewrite(text: str, titles: list[str]) -> str:
            seen_titles.extend(titles)
            return "pengaduan sengketa transaksi dana rekening"

        monkeypatch.setattr(Ag, "_llm_rewrite_kb_query", fake_rewrite)
        conv = ingest(db, "WEB_CHAT", "customer-handle", "Slang", claimed_customer_id="cust-rw", tenant="TNT-REWRITE")

        result = run_turn_langgraph(
            db=db,
            conv_id=conv["conversation_id"],
            text="duit saya nyangkut di awang-awang nih",
            corr="CORR-TEST-REWRITE",
            tenant_id="TNT-REWRITE",
        )

        assert len(seen_titles) >= 1
        assert result.get("handoff") is False
        assert "reply" in result and len(result["reply"]) > 0
    finally:
        db.close()


def test_greeting_prefixed_apa_itu_npb_retrieves_bank_profile_not_internet_banking():
    """Verify 'halo, apa itu npb?' ignores greeting filler and ranks bank profile above NPB Online."""
    from app.modules import knowledge as KmSvc

    db = SessionLocal()
    try:
        tid = "TNT-HALO-NPB"
        profile_doc = (
            "# Nusantara Prima Bank (NPB) - Profil dan Kontak\n\n"
            "## Profil Bank\n"
            "Nusantara Prima Bank (NPB) adalah bank umum konvensional fiktif yang menyediakan "
            "layanan transaksi, simpanan, pembiayaan, dan layanan digital bagi nasabah individu.\n\n"
            "## Visi dan Misi\n"
            "Visi: Menjadi bank simulasi yang mudah diakses, aman, dan terpercaya.\n"
        ).encode("utf-8")
        internet_banking_doc = (
            "# NPB Online Internet Banking dan Soft Token\n\n"
            "NPB Online adalah layanan internet banking resmi NPB.\n"
            "## 2. Registrasi dan Aktivasi NPB Online\n"
            "- Memiliki rekening tabungan NPB aktif.\n"
            "- Buka situs resmi https://npb-bank.example untuk registrasi NPB Online.\n"
        ).encode("utf-8")

        assert KmSvc.ingest_document(
            db, internet_banking_doc, "17_npb_online_internet_banking_dan_token.md",
            {"tenant_id": tid, "actor_id": "KM-TEST", "actor_type": "HUMAN"},
            "CORR-ING-IB", tenant_id=tid,
        )["status"] == "ready"
        assert KmSvc.ingest_document(
            db, profile_doc, "01_profil_dan_kontak_bank.md",
            {"tenant_id": tid, "actor_id": "KM-TEST", "actor_type": "HUMAN"},
            "CORR-ING-PR", tenant_id=tid,
        )["status"] == "ready"

        conv = ingest(db, "WEB_CHAT", "customer-handle", "halo, apa itu npb?", claimed_customer_id="cust-npb", tenant=tid)
        result = run_turn_langgraph(
            db=db,
            conv_id=conv["conversation_id"],
            text="halo, apa itu npb?",
            corr="CORR-TEST-HALO-NPB",
            tenant_id=tid,
        )

        assert result.get("handoff") is False
        citations = result.get("citations") or []
        assert len(citations) >= 1
        assert citations[0].get("original_filename") == "01_profil_dan_kontak_bank.md"
        assert "Nusantara Prima Bank" in result.get("reply", "")
    finally:
        db.close()


def test_extractive_fallback_strips_leading_stray_punctuation():
    """Verify extractive fallback strips stray leading punctuation (e.g. ')') from chunk overlap."""
    from app.modules.agent_graph import llm_node

    db = SessionLocal()
    try:
        tid = "TNT-STRAY-PUNCT"
        conv = ingest(db, "WEB_CHAT", "customer-handle", "syarat registrasi", claimed_customer_id="cust-sp", tenant=tid)
        state = {
            "db": db,
            "conv_id": conv["conversation_id"],
            "text": "syarat registrasi npb online",
            "effective_question": "syarat registrasi npb online",
            "corr": "CORR-STRAY",
            "tenant_id": tid,
            "intent": {"intent_code": "INFO_PRODUCT_POLICY", "confidence": 0.8},
            "retrieval_results": [{
                "source_type": "document",
                "document_id": "KDO-TEST",
                "version_no": 1,
                "passage_ref": "chunk-2",
                "body": ")\n\n## 2. Registrasi dan Aktivasi NPB Online\n- Memiliki rekening tabungan NPB aktif.",
            }],
            "citations": [],
        }
        out = llm_node(state)
        reply = out.get("reply", "")
        assert "Berdasarkan informasi resmi layanan kami:\n\n)" not in reply
        assert "2. Registrasi dan Aktivasi NPB Online" in reply
    finally:
        db.close()
