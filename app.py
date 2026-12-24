"""
Streamlit Chatbot UI for IT CareerPath Agent.
Soft, clean, daylight-first aesthetic with interactive 3D Voxel Compass
and clickable Top-3 career switcher.
Run with: streamlit run app.py
"""

from __future__ import annotations

import html
import os
from typing import Any

import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv

from src.agent import ITCareerPathAgent, create_initial_state
from src.classifier import CareerClassifier
from src.knowledge_base import CareerKnowledgeBase
from src.ui_3d import build_3d_voxel_hero_html

load_dotenv()

st.set_page_config(
    page_title="IT CareerPath Agent",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    :root {
        --bg-canvas: #F7F5F0;
        --bg-surface: #FFFFFF;
        --bg-inset: #EFECE4;
        --border-soft: #E2E0D8;
        --ink-primary: #1E242B;
        --ink-muted: #4B5563;
        --brand-blue: #1A73E8;
        --brand-green: #0B7A43;
        --brand-amber: #F4B400;
    }

    .stApp {
        background-color: var(--bg-canvas);
        color: var(--ink-primary);
    }

    /* Soft, clean interactive buttons (>= 44px tap target + visible focus) */
    .stButton > button,
    .stDownloadButton > button {
        min-height: 44px;
        border: 1px solid var(--border-soft) !important;
        border-radius: 10px !important;
        background-color: var(--bg-surface) !important;
        color: var(--ink-primary) !important;
        font-weight: 600 !important;
        box-shadow: 0 2px 6px rgba(30, 36, 43, 0.04) !important;
        transition: all 0.15s ease !important;
        cursor: pointer !important;
    }
    .stButton > button:hover,
    .stDownloadButton > button:hover {
        border-color: var(--brand-blue) !important;
        background-color: #F4F8FE !important;
        box-shadow: 0 4px 10px rgba(26, 115, 232, 0.10) !important;
    }
    .stButton > button[kind="primary"] {
        background-color: var(--brand-blue) !important;
        border-color: var(--brand-blue) !important;
        color: #FFFFFF !important;
        box-shadow: 0 4px 12px rgba(26, 115, 232, 0.18) !important;
    }
    .stButton > button[kind="primary"]:hover {
        background-color: #155EC4 !important;
        border-color: #155EC4 !important;
        color: #FFFFFF !important;
    }
    .stButton > button:focus-visible,
    .stDownloadButton > button:focus-visible,
    [tabindex]:focus-visible {
        outline: 3px solid var(--brand-blue) !important;
        outline-offset: 2px !important;
    }

    /* Soft clean chat message surface: Assistant left, User right */
    [data-testid="stChatMessage"] {
        background-color: var(--bg-surface);
        border: 1px solid var(--border-soft);
        border-radius: 16px 16px 16px 4px;
        padding: 1rem 1.2rem;
        margin-bottom: 0.9rem;
        box-shadow: 0 2px 10px rgba(30, 36, 43, 0.04);
    }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
        flex-direction: row-reverse;
        background-color: #EAF2FE;
        border-color: #C7DCFC;
        max-width: 76%;
        margin-left: auto;
        margin-right: 0;
        border-radius: 16px 16px 4px 16px;
    }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stChatMessageContent"] {
        text-align: right;
    }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) {
        max-width: 96%;
        margin-right: auto;
        margin-left: 0;
    }
    @media (max-width: 768px) {
        [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]),
        [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) {
            max-width: 94%;
        }
    }

    /* Clean pill-free tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
        border-bottom: 1px solid var(--border-soft);
        padding-bottom: 6px;
    }
    .stTabs [data-baseweb="tab"] {
        min-height: 44px;
        border-radius: 10px;
        padding: 8px 14px;
        font-weight: 600;
        color: var(--ink-muted);
        background-color: transparent;
        border: 1px solid transparent;
    }
    .stTabs [data-baseweb="tab"]:hover {
        background-color: var(--bg-inset);
        color: var(--ink-primary);
    }
    .stTabs [aria-selected="true"] {
        background-color: var(--brand-blue) !important;
        color: #FFFFFF !important;
    }

    /* Career banner inside card */
    .career-banner {
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        align-items: baseline;
        gap: 8px;
        padding: 12px 16px;
        margin: 10px 0 12px 0;
        background-color: var(--bg-canvas);
        border: 1px solid var(--border-soft);
        border-radius: 12px;
    }
    .career-banner-title {
        font-size: 1.15rem;
        font-weight: 700;
        color: var(--ink-primary);
    }
    .career-banner-meta {
        font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
        font-size: 0.8rem;
        color: var(--ink-muted);
    }

    /* Soft Quest Roadmap Stages */
    .quest-stage {
        border-left: 4px solid var(--brand-blue);
        background: var(--bg-canvas);
        border-top: 1px solid var(--border-soft);
        border-right: 1px solid var(--border-soft);
        border-bottom: 1px solid var(--border-soft);
        border-radius: 0 12px 12px 0;
        padding: 14px 18px;
        margin-bottom: 12px;
    }
    .quest-stage-head {
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        align-items: center;
        gap: 8px;
        margin-bottom: 6px;
    }
    .quest-stage-tag {
        font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
        font-size: 0.74rem;
        font-weight: 700;
        background: var(--brand-blue);
        color: #FFFFFF;
        padding: 3px 9px;
        border-radius: 6px;
    }
    .quest-stage-dur {
        font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
        font-size: 0.78rem;
        color: var(--ink-muted);
    }
    .quest-stage-title {
        font-size: 1rem;
        font-weight: 700;
        color: var(--ink-primary);
        margin-bottom: 6px;
    }
    .quest-outcome {
        margin-top: 8px;
        padding: 8px 12px;
        background: #EAF6EF;
        border-left: 3px solid var(--brand-green);
        border-radius: 0 8px 8px 0;
        color: var(--ink-primary);
        font-size: 0.88rem;
    }

    /* Soft flat portfolio & company readiness cards */
    .proj-grid {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 12px;
    }
    .company-grid {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 12px;
        margin-bottom: 14px;
    }
    .proj-card {
        background: var(--bg-canvas);
        border: 1px solid var(--border-soft);
        border-radius: 12px;
        padding: 14px 16px;
    }
    .proj-level {
        font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
        font-size: 0.73rem;
        font-weight: 700;
        color: #FFFFFF;
        background: var(--brand-green);
        display: inline-block;
        padding: 3px 8px;
        border-radius: 6px;
        margin-bottom: 8px;
    }
    .proj-title {
        font-size: 0.98rem;
        font-weight: 700;
        color: var(--ink-primary);
        margin-bottom: 6px;
    }
    .tech-pill {
        display: inline-block;
        padding: 3px 8px;
        border-radius: 6px;
        font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
        font-size: 0.74rem;
        background: var(--bg-surface);
        border: 1px solid var(--border-soft);
        color: var(--ink-primary);
        margin: 4px 4px 0 0;
    }

    @media (max-width: 900px) {
        .proj-grid, .company-grid {
            grid-template-columns: 1fr !important;
        }
    }
    @media (prefers-reduced-motion: reduce) {
        .stButton > button, .stDownloadButton > button {
            transition: none !important;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

STARTER_PROMPTS = [
    (
        "Web Frontend & Desain UI/UX",
        "Saya suka membuat tampilan website, tertarik dengan desain UI/UX, dan senang menggunakan HTML, CSS, serta JavaScript.",
    ),
    (
        "Analisis Data & Dashboard BI",
        "Saya senang mengolah data angka di Excel dan SQL, mencari tren penjualan, serta membuat visualisasi dashboard di Tableau atau Power BI.",
    ),
    (
        "AI, NLP & Deep Learning",
        "Saya tertarik melatih model Deep Learning dan NLP pakai PyTorch serta HuggingFace Transformer lalu men-deploy chatbot cerdas.",
    ),
    (
        "Keamanan Siber & Jaringan",
        "Saya suka mengoprek Linux, menganalisis paket jaringan di Wireshark, dan menguji celah keamanan web OWASP secara etis.",
    ),
]

FOLLOWUP_SUGGESTIONS = [
    "Apa perbedaan utama karier ini dengan rekomendasi peringkat ke-2?",
    "Kalau saya masih pemula, urutan belajar paling efektif mulai dari mana?",
    "Apa yang harus disiapkan sebelum melamar ke perusahaan?",
]


@st.cache_resource(show_spinner="Memuat model Pre-trained Transformer dan Basis Pengetahuan...")
def load_core_resources() -> tuple[CareerKnowledgeBase, CareerClassifier]:
    kb = CareerKnowledgeBase()
    clf = CareerClassifier(kb=kb)
    return kb, clf


def render_career_card(
    career: dict[str, Any],
    prediction: dict[str, Any] | None,
    personal_reason: str,
    matched_signals: list[str] | None = None,
    agent: ITCareerPathAgent | None = None,
    state: dict[str, Any] | None = None,
    card_idx: int = 0,
    is_latest_card: bool = False,
) -> None:
    """Render clickable Top-3 career switcher + 5-tab Career Details card."""
    # Interactive Top-3 Career Switcher right inside the active card
    if is_latest_card and prediction and prediction.get("top_k") and agent is not None and state is not None:
        st.caption("Klik salah satu rekomendasi di bawah untuk langsung melihat detail dan roadmap-nya:")
        tier_labels = ["Utama", "Alternatif 1", "Alternatif 2"]
        top_k = prediction["top_k"]
        cols = st.columns(len(top_k))
        for idx, item in enumerate(top_k):
            is_selected = item["title"] == career["title"]
            tag = tier_labels[idx] if idx < len(tier_labels) else f"Opsi {item['rank']}"
            btn_label = f"{'✓ ' if is_selected else ''}{item['title']} ({tag})"
            with cols[idx]:
                if st.button(
                    btn_label,
                    key=f"switch_card_{card_idx}_{idx}",
                    type="primary" if is_selected else "secondary",
                    use_container_width=True,
                ):
                    if not is_selected:
                        res = agent.switch_active_career(item["title"], state)
                        st.session_state.messages.append(
                            {
                                "role": "assistant",
                                "content": res["reply"],
                                "card": {
                                    "career": res["career_data"],
                                    "prediction": res.get("prediction"),
                                    "personal_reason": res.get("personal_reason", ""),
                                    "matched_signals": res.get("matched_signals", []),
                                },
                                "mode_used": res.get("mode_used", ""),
                            }
                        )
                        st.rerun()

    title_esc = html.escape(career["title"])
    onet_esc = html.escape(career["onet_reference"])
    st.markdown(
        f"<div class='career-banner'>"
        f"<span class='career-banner-title'>{title_esc}</span>"
        f"<span class='career-banner-meta'>Referensi O*NET: {onet_esc}</span>"
        f"</div>",
        unsafe_allow_html=True,
    )

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Ringkasan & Alasan",
        "Skill & Tech Stack",
        "Quest Roadmap (4 Tahap)",
        "Proyek Portfolio",
        "Persiapan Perusahaan",
    ])

    with tab1:
        if matched_signals:
            sig_pills = "".join(f"<span class='tech-pill'>{html.escape(s)}</span>" for s in matched_signals)
            st.markdown(
                f"<div style='margin: 2px 0 12px 0;'>"
                f"<span style='font-size: 0.84rem; font-weight: 600; color: #4B5563;'>Sinyal yang Terdeteksi dari Ceritamu: </span>"
                f"{sig_pills}</div>",
                unsafe_allow_html=True,
            )

        st.markdown("#### Mengapa Karier Ini Cocok Untukmu?")
        st.write(personal_reason or career["summary"])

        st.markdown("#### Tanggung Jawab Harian di Industri")
        for duty in career["daily_responsibilities"]:
            st.markdown(f"- {duty}")

    with tab2:
        c1, c2, c3 = st.columns(3)
        skills = career["skills"]
        with c1:
            st.markdown("##### Fundamental")
            for s in skills["fundamental"]:
                st.markdown(f"- {s}")
        with c2:
            st.markdown("##### Teknis & Tools")
            for s in skills["technical_and_tools"]:
                st.markdown(f"- {s}")
        with c3:
            st.markdown("##### Soft Skills")
            for s in skills["soft_skills"]:
                st.markdown(f"- {s}")

    with tab3:
        roadmap_url = career.get("official_roadmap_url", "")
        if roadmap_url:
            st.markdown(
                f"<div class='career-banner' style='margin-top: 2px; margin-bottom: 14px;'>"
                f"<div>"
                f"<div style='font-weight: 700; color: #1E242B;'>Peta Roadmap Resmi Industri (roadmap.sh)</div>"
                f"<div style='font-size: 0.84rem; color: #4B5563;'>Lihat diagram visual interaktif materi dan teknologi untuk {html.escape(career['title'])}.</div>"
                f"</div>"
                f"<a href='{html.escape(roadmap_url)}' target='_blank' rel='noopener noreferrer' "
                f"style='background: #1A73E8; color: #FFFFFF; padding: 8px 14px; border-radius: 8px; "
                f"font-size: 0.84rem; font-weight: 600; text-decoration: none; white-space: nowrap;'>"
                f"Buka Roadmap Resmi</a>"
                f"</div>",
                unsafe_allow_html=True,
            )

        st.caption("Peta belajar bertahap dari fundamental hingga tingkat siap melamar pekerjaan:")
        for stage in career["roadmap"]:
            topics_li = "".join(f"<li>{html.escape(t)}</li>" for t in stage["topics"])
            st.markdown(
                f"<div class='quest-stage'>"
                f"<div class='quest-stage-head'>"
                f"<span class='quest-stage-tag'>STAGE 0{stage['stage']}</span>"
                f"<span class='quest-stage-dur'>Estimasi: {html.escape(stage['duration_estimate'])}</span>"
                f"</div>"
                f"<div class='quest-stage-title'>{html.escape(stage['title'])}</div>"
                f"<ul style='margin: 0 0 4px 18px; padding: 0; font-size: 0.9rem;'>{topics_li}</ul>"
                f"<div class='quest-outcome'><strong>Target Capaian:</strong> {html.escape(stage['outcome'])}</div>"
                f"</div>",
                unsafe_allow_html=True,
            )

        if career.get("bootcamps"):
            st.markdown("##### Rekomendasi Bootcamp & Program Pelatihan (Nasional & Internasional)")
            bc_cols = st.columns(2)
            for idx, bc in enumerate(career["bootcamps"]):
                scope = bc.get("scope", "Resmi")
                scope_color = "#0B7A43" if scope == "Nasional" else "#1A73E8"
                with bc_cols[idx % 2]:
                    st.markdown(
                        f"<div class='proj-card' style='margin-bottom: 10px;'>"
                        f"<span style='font-family: ui-monospace, monospace; font-size: 0.72rem; font-weight: 700; "
                        f"color: #FFFFFF; background: {scope_color}; padding: 2px 7px; border-radius: 5px;'>{html.escape(scope.upper())}</span>"
                        f"<span style='font-size: 0.75rem; color: #4B5563; margin-left: 8px;'>{html.escape(bc['format'])}</span>"
                        f"<div style='margin-top: 6px; font-weight: 700;'>"
                        f"<a href='{html.escape(bc['url'])}' target='_blank' rel='noopener noreferrer' style='color: #1E242B; text-decoration: underline;'>"
                        f"{html.escape(bc['name'])}</a></div>"
                        f"<div style='font-size: 0.82rem; color: #4B5563; margin-top: 2px;'>{html.escape(bc['focus'])}</div>"
                        f"</div>",
                        unsafe_allow_html=True,
                    )

        st.markdown("##### Sumber Belajar & Akademi Resmi (Nasional & Internasional)")
        res_cols = st.columns(2)
        for idx, res in enumerate(career["learning_resources"]):
            scope = res.get("scope", "Resmi")
            scope_color = "#0B7A43" if scope == "Nasional" else "#1A73E8"
            with res_cols[idx % 2]:
                st.markdown(
                    f"<div class='proj-card' style='margin-bottom: 10px;'>"
                    f"<span style='font-family: ui-monospace, monospace; font-size: 0.72rem; font-weight: 700; "
                    f"color: #FFFFFF; background: {scope_color}; padding: 2px 7px; border-radius: 5px;'>{html.escape(scope.upper())}</span>"
                    f"<div style='margin-top: 6px; font-weight: 700;'>"
                    f"<a href='{html.escape(res['url'])}' target='_blank' rel='noopener noreferrer' style='color: #1E242B; text-decoration: underline;'>"
                    f"{html.escape(res['name'])}</a></div>"
                    f"<div style='font-size: 0.82rem; color: #4B5563; margin-top: 2px;'>{html.escape(res['type'])}</div>"
                    f"</div>",
                    unsafe_allow_html=True,
                )

    with tab4:
        st.caption("Bangun proyek berikut secara bertahap sebagai bukti portofolio di GitHub atau CV:")
        proj_html = ["<div class='proj-grid'>"]
        for proj in career["portfolio_projects"]:
            feats = "".join(f"<li>{html.escape(f)}</li>" for f in proj["key_features"])
            pills = "".join(f"<span class='tech-pill'>{html.escape(t)}</span>" for t in proj["tech_stack"])
            proj_html.append(
                f"<div class='proj-card'>"
                f"<span class='proj-level'>LEVEL: {html.escape(proj['level'].upper())}</span>"
                f"<div class='proj-title'>{html.escape(proj['name'])}</div>"
                f"<p style='font-size: 0.88rem; color: #4B5563; margin-bottom: 8px;'>{html.escape(proj['description'])}</p>"
                f"<ul style='margin: 0 0 8px 16px; padding: 0; font-size: 0.84rem;'>{feats}</ul>"
                f"<div>{pills}</div>"
                f"</div>"
            )
        proj_html.append("</div>")
        st.markdown("".join(proj_html), unsafe_allow_html=True)

    with tab5:
        cr = career.get("company_readiness", {})
        if not cr:
            st.info("Data persiapan perusahaan belum tersedia untuk karier ini.")
        else:
            st.caption("Berdasarkan praktik kerja tim IT di industri serta riset pasar kerja resmi:")
            culture_li = "".join(f"<li>{html.escape(w)}</li>" for w in cr.get("workplace_culture", []))
            recruit_li = "".join(f"<li>{html.escape(r)}</li>" for r in cr.get("recruitment_process", []))
            st.markdown(
                f"<div class='company-grid'>"
                f"<div class='proj-card'>"
                f"<div class='proj-title'>Alur Kerja & Budaya Tim</div>"
                f"<ul style='margin:0 0 4px 18px; padding:0; font-size:0.88rem;'>{culture_li}</ul>"
                f"</div>"
                f"<div class='proj-card'>"
                f"<div class='proj-title'>Fokus Tes & Wawancara</div>"
                f"<ul style='margin:0 0 4px 18px; padding:0; font-size:0.88rem;'>{recruit_li}</ul>"
                f"</div>"
                f"</div>",
                unsafe_allow_html=True,
            )

            st.markdown("##### Checklist Siap Melamar")
            for chk in cr.get("readiness_checklist", []):
                st.markdown(f"- [ ] {chk}")

            if cr.get("research_insights"):
                st.markdown("##### Landasan Riset & Referensi Resmi")
                for ins in cr["research_insights"]:
                    st.markdown(f"- **[{ins['source_name']}]({ins['url']})**: {ins['finding']}")


def init_session() -> None:
    if "agent_state" not in st.session_state:
        st.session_state.agent_state = create_initial_state()
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": (
                    "Halo! Saya **IT CareerPath Agent**.\n\n"
                    "Ceritakan **minat, aktivitas yang kamu sukai, atau teknologi/tools** yang pernah kamu coba. "
                    "Model **Pre-trained Transformer** akan memetakan profilmu ke karier IT paling relevan, "
                    "lalu menyusun daftar skill, roadmap belajar 4 tahap, ide portfolio, serta persiapan masuk perusahaan."
                ),
                "card": None,
            }
        ]
    if "custom_api_key" not in st.session_state:
        st.session_state.custom_api_key = os.getenv("GEMINI_API_KEY", "")
    if "starter_draft" not in st.session_state:
        st.session_state.starter_draft = ""


def process_user_turn(agent: ITCareerPathAgent, prompt: str) -> None:
    clean = (prompt or "").strip()
    if not clean:
        return
    st.session_state.starter_draft = ""
    st.session_state.messages.append({"role": "user", "content": clean, "card": None})
    history_for_llm = [
        {"role": m["role"], "content": m["content"]}
        for m in st.session_state.messages[:-1]
    ]
    try:
        with st.spinner("Menganalisis profil minat dengan Pre-trained Transformer..."):
            result = agent.respond(
                user_message=clean,
                state=st.session_state.agent_state,
                chat_history=history_for_llm,
            )
    except Exception as exc:
        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": f"Maaf, terjadi kendala saat memproses permintaanmu: `{exc}`. Silakan coba lagi.",
                "card": None,
                "mode_used": "Error Guardrail",
            }
        )
        return

    card_payload = None
    if result.get("show_career_card") and result.get("career_data"):
        card_payload = {
            "career": result["career_data"],
            "prediction": result.get("prediction"),
            "personal_reason": result.get("personal_reason", ""),
            "matched_signals": result.get("matched_signals", []),
        }
    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": result["reply"],
            "card": card_payload,
            "mode_used": result.get("mode_used", ""),
        }
    )


def main() -> None:
    init_session()

    try:
        kb, classifier = load_core_resources()
    except FileNotFoundError as err:
        st.error(f"Gagal memuat model atau basis pengetahuan: {err}")
        st.stop()

    agent = ITCareerPathAgent(
        classifier=classifier,
        kb=kb,
        gemini_api_key=st.session_state.custom_api_key,
    )
    state = st.session_state.agent_state

    with st.sidebar:
        st.markdown("### IT CareerPath Agent")
        st.caption("Transformer Multi-class Classifier + Knowledge Base + Hybrid Agent")

        mode_label = (
            "Hybrid Active (Transformer + Gemini LLM)"
            if agent.is_hybrid_configured
            else "Offline Lokal (Transformer + KB)"
        )
        st.info(f"**Mode:** {mode_label}")

        with st.expander("Konfigurasi Gemini API (Opsional)"):
            api_input = st.text_input(
                "GEMINI_API_KEY",
                value=st.session_state.custom_api_key,
                type="password",
                help="Kosongkan untuk Mode Offline Lokal. Isi API key Gemini untuk narasi & tanya jawab LLM.",
            )
            if api_input != st.session_state.custom_api_key:
                st.session_state.custom_api_key = api_input.strip()
                st.rerun()

        st.divider()

        pred = state.get("last_prediction")
        if pred and pred.get("top_k"):
            st.subheader("Rekomendasi Karier")
            tier_tags = ["Utama", "Alternatif 1", "Alternatif 2"]
            for idx, item in enumerate(pred["top_k"]):
                tag = tier_tags[idx] if idx < len(tier_tags) else f"Opsi {item['rank']}"
                st.markdown(f"**{item['rank']}. {item['title']}** *({tag})*")

            with st.expander("Inspeksi Model NLP (Mode QA / UAS)"):
                st.caption(
                    f"Model: `{classifier.config.get('best_key', 'transformer')}` | "
                    f"Latensi: `{pred.get('latency_ms', 0):.1f} ms` | "
                    f"Entropy: `{pred.get('entropy', 0):.3f}`"
                )
                st.caption("Distribusi probabilitas softmax Transformer (bukan skor kecakapan user):")
                for item in pred["top_k"]:
                    st.markdown(f"{item['rank']}. {item['title']}: `{item['percentage']:.1f}%`")
                    st.progress(min(1.0, max(0.0, float(item["probability"]))))

            st.divider()
            st.subheader("Jelajahi 12 Karier IT")
            all_titles = kb.get_all_titles()
            current_active = state.get("active_career") or pred["top_k"][0]["title"]
            current_idx = all_titles.index(current_active) if current_active in all_titles else 0
            selected_career = st.selectbox(
                "Atau pilih karier lain di luar Top-3:",
                options=all_titles,
                index=current_idx,
            )
            if state.get("active_career") and selected_career != state.get("active_career"):
                res = agent.switch_active_career(selected_career, state)
                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": res["reply"],
                        "card": {
                            "career": res["career_data"],
                            "prediction": res.get("prediction"),
                            "personal_reason": res.get("personal_reason", ""),
                            "matched_signals": res.get("matched_signals", []),
                        },
                        "mode_used": res.get("mode_used", ""),
                    }
                )
                st.rerun()

            if state.get("active_career"):
                active_title = state["active_career"]
                md_export = kb.export_career_markdown(
                    career_title=active_title,
                    user_profile=state.get("combined_profile", ""),
                    top_recommendations=pred.get("top_k"),
                    personal_reason=state.get("personal_reasons", {}).get(active_title, ""),
                )
                slug = active_title.lower().replace(" ", "_").replace("/", "_")
                st.download_button(
                    label="Unduh Roadmap & Panduan (.md)",
                    data=md_export.encode("utf-8"),
                    file_name=f"roadmap_{slug}.md",
                    mime="text/markdown",
                    use_container_width=True,
                )
        else:
            st.caption("Belum ada profil dianalisis. Ketik minatmu di kolom chat atau klik salah satu contoh.")

        st.divider()
        if st.button("Mulai Ulang Percakapan", use_container_width=True):
            st.session_state.agent_state = create_initial_state()
            st.session_state.starter_draft = ""
            del st.session_state["messages"]
            st.rerun()

    components.html(
        build_3d_voxel_hero_html(
            active_career=state.get("active_career"),
            phase=state.get("phase", "onboarding"),
        ),
        height=198,
    )

    if state.get("phase") == "onboarding" and len(st.session_state.messages) <= 2:
        st.markdown("##### Butuh inspirasi? Pilih contoh untuk diedit sesuai minatmu:")
        s_cols = st.columns(2)
        for idx, (label, sample_text) in enumerate(STARTER_PROMPTS):
            with s_cols[idx % 2]:
                if st.button(label, key=f"starter_{idx}", use_container_width=True):
                    st.session_state.starter_draft = sample_text
                    st.rerun()

        if st.session_state.starter_draft:
            with st.container(border=True):
                edited = st.text_area(
                    "Sesuaikan deskripsi minat, aktivitas, dan tools yang pernah kamu coba:",
                    value=st.session_state.starter_draft,
                    height=95,
                    key="starter_editor",
                )
                b1, b2 = st.columns([2, 1])
                with b1:
                    if st.button("Kirim & Analisis Profil", key="send_draft", type="primary", use_container_width=True):
                        process_user_turn(agent, edited)
                        st.rerun()
                with b2:
                    if st.button("Batal", key="cancel_draft", use_container_width=True):
                        st.session_state.starter_draft = ""
                        st.rerun()

    last_card_idx = max(
        (i for i, m in enumerate(st.session_state.messages) if m.get("card")),
        default=-1,
    )
    for idx, msg in enumerate(st.session_state.messages):
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("card"):
                render_career_card(
                    career=msg["card"]["career"],
                    prediction=msg["card"].get("prediction"),
                    personal_reason=msg["card"].get("personal_reason", ""),
                    matched_signals=msg["card"].get("matched_signals", []),
                    agent=agent,
                    state=state,
                    card_idx=idx,
                    is_latest_card=(idx == last_card_idx),
                )
            if msg.get("mode_used"):
                st.caption(f"Diproses melalui: {msg['mode_used']}")

    if state.get("phase") == "recommended" and state.get("active_career"):
        st.markdown("##### Pertanyaan Lanjutan Cepat:")
        f_cols = st.columns(3)
        for idx, q_text in enumerate(FOLLOWUP_SUGGESTIONS):
            with f_cols[idx]:
                if st.button(q_text, key=f"followup_{idx}", use_container_width=True):
                    process_user_turn(agent, q_text)
                    st.rerun()

    placeholder_text = (
        f"Tanyakan lebih lanjut seputar {state['active_career']} atau ketik 'analisis ulang: ...'"
        if state.get("phase") == "recommended" and state.get("active_career")
        else "Tuliskan minat, aktivitas yang disukai, dan teknologi yang kamu kuasai..."
    )
    if user_prompt := st.chat_input(placeholder_text):
        process_user_turn(agent, user_prompt)
        st.rerun()


if __name__ == "__main__":
    main()
