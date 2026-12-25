"""
Web Chatbot UI for IT CareerPath Agent.
Soft GDGoC IPB-inspired gradient interface with responsive mobile/desktop layout
and interactive multi-turn quick replies inside the conversation.
"""

from __future__ import annotations

import html
import os
import threading
from typing import Any

import streamlit as st
from dotenv import load_dotenv

from src.agent import ITCareerPathAgent, create_initial_state
from src.knowledge_base import CareerKnowledgeBase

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
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;600;700&display=swap');

    :root {
        --bg-canvas: #F4F8FE;
        --bg-surface: #FFFFFF;
        --bg-sidebar: #EBF2FC;
        --bg-inset: #EBF3FF;
        --stroke-dark: #334155;
        --stroke-soft: #93C5FD;
        --ink-primary: #0F172A;
        --ink-muted: #475569;
        --brand-blue: #2563EB;
        --brand-royal: #1D4ED8;
        --brand-sky: #0284C7;
    }

    html, body, [class*="css"] {
        font-family: "Plus Jakarta Sans", "Segoe UI", system-ui, -apple-system, sans-serif;
    }

    [data-testid="stToolbar"],
    [data-testid="stDecoration"],
    #MainMenu,
    footer {
        display: none !important;
    }
    [data-testid="stHeader"] {
        background: transparent !important;
        height: 2rem !important;
    }
    .block-container {
        padding-top: 1rem !important;
        padding-bottom: 2.5rem !important;
        max-width: 1080px !important;
    }

    .stApp {
        background: radial-gradient(circle at 12% 0%, #EEF2FF 0%, #F4F8FE 45%, #F8FAFC 100%);
        color: var(--ink-primary);
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #F1F5FD 0%, #EBF2FC 100%) !important;
        border-right: 1px solid #DBEAFE !important;
    }

    /* GDGoC IPB-inspired Soft Multi-stop Gradient Hero Banner */
    .hero-gradient {
        padding: 22px 26px;
        margin-bottom: 18px;
        border-radius: 18px;
        background: linear-gradient(135deg, #4285F4 0%, #4F46E5 55%, #0EA5E9 100%);
        color: #FFFFFF;
        border: 1px solid rgba(255, 255, 255, 0.25);
        box-shadow: 0 12px 30px rgba(66, 133, 244, 0.22);
    }
    .hero-top-row {
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        align-items: center;
        gap: 10px;
        margin-bottom: 10px;
    }
    .hero-badge {
        font-family: "JetBrains Mono", monospace;
        font-size: 0.74rem;
        font-weight: 700;
        padding: 4px 10px;
        border-radius: 8px;
        background: rgba(255, 255, 255, 0.16);
        border: 1px solid rgba(255, 255, 255, 0.36);
        color: #FFFFFF;
    }
    .hero-title {
        font-size: clamp(1.18rem, 2.5vw, 1.45rem);
        font-weight: 800;
        line-height: 1.25;
        color: #FFFFFF;
        margin-bottom: 6px;
    }
    .hero-sub {
        font-size: 0.92rem;
        line-height: 1.5;
        color: rgba(255, 255, 255, 0.93);
        max-width: 720px;
    }
    .hero-steps {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        margin-top: 14px;
    }
    .h-step {
        font-family: "JetBrains Mono", monospace;
        font-size: 0.74rem;
        font-weight: 700;
        padding: 4px 10px;
        border-radius: 8px;
        background: rgba(255, 255, 255, 0.14);
        border: 1px solid rgba(255, 255, 255, 0.32);
        color: rgba(255, 255, 255, 0.9);
    }
    .h-step.active {
        background: #DBEAFE;
        border-color: #1E3A8A;
        color: #0F172A;
    }
    .h-step.done {
        background: #FFFFFF;
        border-color: #FFFFFF;
        color: #1D4ED8;
    }

    /* Soft GDGoC-inspired interactive buttons with diffused shadow */
    .stButton > button,
    .stDownloadButton > button {
        min-height: 44px;
        border: 1px solid #DBEAFE !important;
        border-radius: 12px !important;
        background: linear-gradient(180deg, #FFFFFF 0%, #F8FAFC 100%) !important;
        color: var(--ink-primary) !important;
        font-weight: 600 !important;
        font-size: 0.95rem !important;
        box-shadow: 0 3px 10px rgba(66, 133, 244, 0.08) !important;
        transition: transform 0.15s ease, box-shadow 0.15s ease, border-color 0.15s ease, background 0.15s ease !important;
        cursor: pointer !important;
    }
    .stButton > button:hover,
    .stDownloadButton > button:hover {
        border-color: #60A5FA !important;
        background: linear-gradient(135deg, #EFF6FF 0%, #EEF2FF 100%) !important;
        transform: translateY(-2px);
        box-shadow: 0 8px 18px rgba(66, 133, 244, 0.16) !important;
    }
    .stButton > button:active,
    .stDownloadButton > button:active {
        transform: translateY(0);
        box-shadow: 0 2px 6px rgba(66, 133, 244, 0.12) !important;
    }
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #4285F4 0%, #4F46E5 100%) !important;
        border: 1px solid #3B82F6 !important;
        color: #FFFFFF !important;
        box-shadow: 0 6px 18px rgba(79, 70, 229, 0.24) !important;
    }
    .stButton > button[kind="primary"] p,
    .stButton > button[kind="primary"] span,
    .stButton > button[kind="primary"] div {
        color: #FFFFFF !important;
    }
    .stButton > button[kind="primary"]:hover {
        background: linear-gradient(135deg, #2563EB 0%, #4338CA 100%) !important;
        color: #FFFFFF !important;
        transform: translateY(-2px);
        box-shadow: 0 10px 24px rgba(79, 70, 229, 0.30) !important;
    }
    .stButton > button:focus-visible,
    .stDownloadButton > button:focus-visible,
    [tabindex]:focus-visible {
        outline: 3px solid var(--brand-blue) !important;
        outline-offset: 2px !important;
    }

    /* Living Prompt Editor Card (Starter Draft Container) */
    [data-testid="stVerticalBlockBorderWrapper"] {
        background: linear-gradient(180deg, #FFFFFF 0%, #F8FBFF 100%) !important;
        border: 1.5px solid #93C5FD !important;
        border-radius: 16px !important;
        padding: 16px 18px !important;
        box-shadow: 0 4px 0 #BFDBFE, 0 12px 26px rgba(37, 99, 235, 0.10) !important;
    }
    [data-testid="stTextArea"] label p {
        font-size: 0.96rem !important;
        font-weight: 600 !important;
        color: var(--ink-primary) !important;
    }
    [data-testid="stTextArea"] [data-baseweb="textarea"] {
        background: #FFFFFF !important;
        border: 1.5px solid #CBD5E1 !important;
        border-radius: 12px !important;
        box-shadow: inset 0 1px 3px rgba(15, 23, 42, 0.04) !important;
        transition: border-color 0.15s ease, box-shadow 0.15s ease !important;
    }
    [data-testid="stTextArea"] [data-baseweb="textarea"]:focus-within {
        border-color: var(--brand-blue) !important;
        box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.16) !important;
    }
    [data-testid="stTextArea"] textarea {
        background: #FFFFFF !important;
        color: #0F172A !important;
        font-size: 1rem !important;
        line-height: 1.6 !important;
        font-weight: 500 !important;
    }

    /* Distinct stroked & shadowed chat bubbles: Assistant left, User right */
    [data-testid="stChatMessage"] {
        background: linear-gradient(180deg, #FFFFFF 0%, #F8FBFF 100%);
        border: 1.5px solid #CBD5E1;
        border-radius: 18px 18px 18px 4px;
        padding: 1.1rem 1.3rem;
        margin-bottom: 1rem;
        box-shadow: 0 4px 0 #CBD5E1, 0 10px 24px rgba(15, 23, 42, 0.07);
        transition: transform 0.16s ease, box-shadow 0.16s ease;
    }
    [data-testid="stChatMessage"]:hover {
        box-shadow: 0 5px 0 #93C5FD, 0 12px 28px rgba(37, 99, 235, 0.11);
    }
    [data-testid="stChatMessageContent"] p,
    [data-testid="stChatMessageContent"] li {
        font-size: 1rem !important;
        line-height: 1.62 !important;
        color: var(--ink-primary);
    }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
        flex-direction: row-reverse;
        background: linear-gradient(135deg, #EBF3FF 0%, #DBEAFE 100%);
        border: 1.5px solid #2563EB;
        max-width: 76%;
        margin-left: auto;
        margin-right: 0;
        border-radius: 18px 18px 4px 18px;
        box-shadow: 0 4px 0 #2563EB, 0 10px 22px rgba(37, 99, 235, 0.14);
    }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stChatMessageContent"] {
        text-align: right;
    }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) {
        max-width: 97%;
        margin-right: auto;
        margin-left: 0;
    }

    /* High-visibility Chat Input Bar */
    [data-testid="stChatInput"] {
        background: #FFFFFF !important;
        border: 2px solid #93C5FD !important;
        border-radius: 16px !important;
        padding: 4px 6px !important;
        box-shadow: 0 4px 0 #BFDBFE, 0 12px 28px rgba(37, 99, 235, 0.12) !important;
    }
    [data-testid="stChatInput"]:focus-within {
        border-color: var(--brand-blue) !important;
        box-shadow: 0 4px 0 #2563EB, 0 0 0 3px rgba(37, 99, 235, 0.18) !important;
    }
    [data-testid="stChatInput"] textarea {
        color: #0F172A !important;
        font-size: 1rem !important;
        font-weight: 500 !important;
    }
    [data-testid="stChatInput"] textarea::placeholder {
        color: #475569 !important;
        opacity: 1 !important;
    }
    [data-testid="stChatInputSubmitButton"] {
        background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%) !important;
        color: #FFFFFF !important;
        border-radius: 11px !important;
        min-width: 42px !important;
        min-height: 42px !important;
    }
    [data-testid="stChatInputSubmitButton"] svg {
        fill: #FFFFFF !important;
        color: #FFFFFF !important;
    }

    /* Soft GDGoC-inspired gradient tabs with crisp white active label */
    .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
        border-bottom: 1px solid #DBEAFE;
        padding-bottom: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        min-height: 42px;
        border-radius: 10px;
        padding: 8px 12px;
        font-size: 0.9rem;
        font-weight: 600;
        color: var(--ink-muted);
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        transition: all 0.15s ease;
    }
    .stTabs [data-baseweb="tab"]:hover {
        background: linear-gradient(135deg, #EFF6FF 0%, #EEF2FF 100%);
        color: var(--ink-primary);
        border-color: #93C5FD;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #4285F4 0%, #4F46E5 100%) !important;
        border-color: #3B82F6 !important;
        color: #FFFFFF !important;
        box-shadow: 0 4px 12px rgba(79, 70, 229, 0.22);
    }
    .stTabs [aria-selected="true"] p,
    .stTabs [aria-selected="true"] span,
    .stTabs [aria-selected="true"] div {
        color: #FFFFFF !important;
    }

    .career-banner {
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        align-items: center;
        gap: 10px;
        padding: 15px 20px;
        margin: 10px 0 14px 0;
        background: linear-gradient(135deg, #EFF6FF 0%, #EEF2FF 55%, #ECFDF5 100%);
        border: 1px solid #BFDBFE;
        border-radius: 14px;
        box-shadow: 0 4px 16px rgba(66, 133, 244, 0.08);
    }
    .career-banner-title {
        font-size: 1.15rem;
        font-weight: 800;
        color: var(--ink-primary);
    }
    .career-banner-meta {
        font-family: "JetBrains Mono", monospace;
        font-size: 0.78rem;
        color: var(--ink-muted);
    }

    .quest-stage {
        border-left: 5px solid var(--brand-blue);
        background: linear-gradient(180deg, #FFFFFF 0%, #F8FBFF 100%);
        border-top: 1.5px solid #CBD5E1;
        border-right: 1.5px solid #CBD5E1;
        border-bottom: 1.5px solid #CBD5E1;
        border-radius: 0 14px 14px 0;
        padding: 14px 18px;
        margin-bottom: 10px;
        box-shadow: 0 3px 0 #CBD5E1, 0 6px 14px rgba(15, 23, 42, 0.06);
        transition: transform 0.16s ease, box-shadow 0.16s ease, border-color 0.16s ease;
    }
    .quest-stage:hover {
        transform: translateY(-2px);
        border-top-color: var(--brand-blue);
        border-right-color: var(--brand-blue);
        border-bottom-color: var(--brand-blue);
        box-shadow: 0 5px 0 #2563EB, 0 10px 20px rgba(37, 99, 235, 0.14);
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
        font-family: "JetBrains Mono", monospace;
        font-size: 0.74rem;
        font-weight: 700;
        background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%);
        color: #FFFFFF;
        padding: 3px 9px;
        border-radius: 6px;
    }
    .quest-stage-dur {
        font-family: "JetBrains Mono", monospace;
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
        background: #EBF3FF;
        border-left: 3px solid var(--brand-sky);
        border-radius: 0 8px 8px 0;
        color: var(--ink-primary);
        font-size: 0.9rem;
    }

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
        background: linear-gradient(180deg, #FFFFFF 0%, #F8FBFF 100%);
        border: 1.5px solid #CBD5E1;
        border-radius: 14px;
        padding: 15px 17px;
        box-shadow: 0 4px 0 #CBD5E1, 0 8px 18px rgba(15, 23, 42, 0.06);
        transition: transform 0.16s ease, box-shadow 0.16s ease, border-color 0.16s ease;
    }
    .proj-card:hover {
        transform: translateY(-3px);
        border-color: var(--brand-blue);
        box-shadow: 0 6px 0 #2563EB, 0 12px 24px rgba(37, 99, 235, 0.15);
    }
    .proj-level {
        font-family: "JetBrains Mono", monospace;
        font-size: 0.73rem;
        font-weight: 700;
        color: #FFFFFF;
        background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%);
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
        border-radius: 7px;
        font-family: "JetBrains Mono", monospace;
        font-size: 0.74rem;
        background: #EBF3FF;
        border: 1px solid #93C5FD;
        color: var(--ink-primary);
        margin: 4px 4px 0 0;
    }

    @media (max-width: 960px) {
        .proj-grid {
            grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
        }
        .company-grid {
            grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
        }
    }
    @media (max-width: 640px) {
        .stApp, .block-container {
            overflow-x: hidden !important;
        }
        .block-container {
            padding-left: 0.75rem !important;
            padding-right: 0.75rem !important;
            padding-top: 0.65rem !important;
            padding-bottom: 1.5rem !important;
        }
        .hero-gradient {
            padding: 16px 16px !important;
            border-radius: 14px !important;
            margin-bottom: 14px !important;
        }
        .hero-sub {
            font-size: 0.88rem !important;
        }
        .hero-steps {
            gap: 6px !important;
            margin-top: 10px !important;
        }
        [data-testid="stHorizontalBlock"] {
            gap: 0.55rem !important;
        }
        .stTabs [data-baseweb="tab-list"] {
            flex-wrap: wrap !important;
            gap: 5px !important;
            padding-bottom: 6px !important;
        }
        .stTabs [data-baseweb="tab"] {
            min-height: 40px !important;
            padding: 6px 10px !important;
            font-size: 0.82rem !important;
        }
        .career-banner {
            padding: 12px 14px !important;
            gap: 8px !important;
        }
        .career-banner-title {
            font-size: 1.04rem !important;
        }
        .career-banner a {
            width: 100% !important;
            text-align: center !important;
        }
        .proj-grid, .company-grid {
            grid-template-columns: 1fr !important;
            gap: 10px !important;
        }
        .quest-stage, .proj-card {
            padding: 12px 14px !important;
        }
        [data-testid="stChatMessage"] {
            padding: 0.85rem 0.95rem !important;
            gap: 0.55rem !important;
            border-radius: 14px !important;
            margin-bottom: 0.75rem !important;
            overflow-wrap: anywhere !important;
            word-break: break-word !important;
        }
        [data-testid="stChatMessage"] code {
            white-space: pre-wrap !important;
            word-break: break-word !important;
        }
        [data-testid="stChatMessageContent"] p,
        [data-testid="stChatMessageContent"] li {
            font-size: 0.95rem !important;
            line-height: 1.56 !important;
        }
        [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) {
            max-width: 100% !important;
        }
        [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
            max-width: 90% !important;
        }
        [data-testid="stChatInput"] textarea {
            font-size: 0.95rem !important;
        }
    }
    @media (prefers-reduced-motion: reduce) {
        .stButton > button, .stDownloadButton > button, .quest-stage, .proj-card, [data-testid="stChatMessage"] {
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

CLARIFICATION_QUICK_REPLIES = [
    "Saya lebih suka merancang desain visual & tampilan di Figma atau web",
    "Saya lebih suka ngoding logika server, API, dan database",
    "Saya lebih suka mengolah data, statistik, dan melatih model AI",
    "Saya tertarik keamanan jaringan, server Linux, dan testing aplikasi",
]

FOLLOWUP_SUGGESTIONS = [
    "Apa perbedaan utama karier ini dengan rekomendasi peringkat ke-2?",
    "Kalau saya masih pemula, urutan belajar paling efektif mulai dari mana?",
    "Rekomendasi bootcamp dan link roadmap resminya apa?",
    "Apa yang harus disiapkan sebelum melamar ke perusahaan?",
]


@st.cache_resource
def _prewarm_state() -> dict[str, Any]:
    """Process-wide singleton state shared across Streamlit reruns and sessions."""
    return {"lock": threading.Lock(), "classifier": None, "started": False}


def _get_or_load_classifier(kb: CareerKnowledgeBase) -> Any:
    """Thread-safe singleton loader shared between background pre-warm and chat turns."""
    state = _prewarm_state()
    if state["classifier"] is not None:
        return state["classifier"]
    with state["lock"]:
        if state["classifier"] is None:
            from src.classifier import CareerClassifier

            state["classifier"] = CareerClassifier(kb=kb)
    return state["classifier"]


def _start_background_prewarm(kb: CareerKnowledgeBase) -> None:
    """Pre-load the Transformer model once in a daemon thread after initial UI render."""
    state = _prewarm_state()
    if state["started"] or state["classifier"] is not None:
        return
    state["started"] = True

    def _worker() -> None:
        try:
            _get_or_load_classifier(kb)
        except Exception:
            pass

    threading.Thread(
        target=_worker,
        daemon=True,
        name="career-classifier-prewarm",
    ).start()


@st.cache_resource
def load_kb() -> CareerKnowledgeBase:
    return CareerKnowledgeBase()


@st.cache_resource(show_spinner="Menyiapkan model NLP untuk pesan pertama...")
def load_classifier(_kb: CareerKnowledgeBase):
    return _get_or_load_classifier(_kb)


def render_hero_banner(active_career: str | None, phase: str, is_hybrid: bool) -> None:
    """Render gradient header with step progress."""
    title = html.escape(active_career) if active_career else "IT CareerPath Agent"
    if phase == "recommended" and active_career:
        subtitle = "Jalur aktif terkunci. Jelajahi Skill, Quest Roadmap 4 Tahap, Portfolio, dan Persiapan Perusahaan di bawah."
        stage_idx = 3
    elif phase == "awaiting_clarification":
        subtitle = "Sedikit lagi. Pilih jawaban cepat di bawah atau ketik detail tambahan agar rekomendasi makin akurat."
        stage_idx = 1
    else:
        subtitle = "Ceritakan minat, aktivitas, atau tools IT favoritmu pada kolom chat di bawah untuk memetakan jalur karier dan roadmap belajarmu."
        stage_idx = 0

    mode_lbl = "Hybrid LLM Active" if is_hybrid else "Offline Lokal (Transformer + KB)"
    s1_cls = "h-step done" if stage_idx >= 1 else "h-step active"
    s2_cls = "h-step done" if stage_idx >= 3 else ("h-step active" if stage_idx == 1 else "h-step")
    s3_cls = "h-step active" if stage_idx >= 3 else "h-step"

    st.markdown(
        f"<div class='hero-gradient'>"
        f"<div class='hero-top-row'>"
        f"<span class='hero-badge'>12 JALUR KARIER IT • TRANSFORMER NLP</span>"
        f"<span class='hero-badge'>{mode_lbl}</span>"
        f"</div>"
        f"<div class='hero-title'>{title}</div>"
        f"<div class='hero-sub'>{subtitle}</div>"
        f"<div class='hero-steps'>"
        f"<span class='{s1_cls}'>01 Minat & Tools</span>"
        f"<span class='{s2_cls}'>02 Klasifikasi NLP</span>"
        f"<span class='{s3_cls}'>03 Roadmap & Kesiapan Kerja</span>"
        f"</div>"
        f"</div>",
        unsafe_allow_html=True,
    )


def _render_resource_cards(
    items: list[dict[str, str]],
    subtitle_key: str,
    badge_meta_key: str | None = None,
) -> None:
    """Render a 2-column grid of bootcamp or learning-resource cards."""
    cols = st.columns(2)
    for idx, item in enumerate(items):
        scope = item.get("scope", "Resmi")
        scope_color = "#1D4ED8" if scope == "Nasional" else "#0F172A"
        meta_html = (
            f"<span style='font-size: 0.75rem; color: #475569; margin-left: 8px;'>{html.escape(item[badge_meta_key])}</span>"
            if badge_meta_key and item.get(badge_meta_key)
            else ""
        )
        with cols[idx % 2]:
            st.markdown(
                f"<div class='proj-card' style='margin-bottom: 10px;'>"
                f"<span style='font-family: JetBrains Mono, monospace; font-size: 0.72rem; font-weight: 700; "
                f"color: #FFFFFF; background: {scope_color}; padding: 2px 7px; border-radius: 5px;'>{html.escape(scope.upper())}</span>"
                f"{meta_html}"
                f"<div style='margin-top: 6px; font-weight: 700;'>"
                f"<a href='{html.escape(item['url'])}' target='_blank' rel='noopener noreferrer' style='color: #0F172A; text-decoration: underline;'>"
                f"{html.escape(item['name'])}</a></div>"
                f"<div style='font-size: 0.82rem; color: #475569; margin-top: 2px;'>{html.escape(item[subtitle_key])}</div>"
                f"</div>",
                unsafe_allow_html=True,
            )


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
                f"<span style='font-size: 0.84rem; font-weight: 600; color: #57534E;'>Sinyal yang Terdeteksi dari Ceritamu: </span>"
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
                f"<div style='font-weight: 700; color: #0F172A;'>Peta Roadmap Resmi Industri (roadmap.sh)</div>"
                f"<div style='font-size: 0.84rem; color: #475569;'>Lihat diagram visual interaktif materi dan teknologi untuk {html.escape(career['title'])}.</div>"
                f"</div>"
                f"<a href='{html.escape(roadmap_url)}' target='_blank' rel='noopener noreferrer' "
                f"style='background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%); color: #FFFFFF; padding: 9px 15px; border-radius: 10px; "
                f"font-size: 0.84rem; font-weight: 600; text-decoration: none; white-space: nowrap;'>"
                f"Buka Roadmap Resmi</a>"
                f"</div>",
                unsafe_allow_html=True,
            )

        if is_latest_card:
            done_count = sum(
                1 for s in career["roadmap"]
                if st.session_state.get(f"quest_done_{career['id']}_{s['stage']}", False)
            )
            total_stages = len(career["roadmap"])
            st.markdown(f"**Progres Quest Belajar Kamu:** `{done_count}/{total_stages} Tahap Selesai`")
            st.progress(done_count / max(1, total_stages))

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
            if is_latest_card:
                st.checkbox(
                    f"Tandai Stage 0{stage['stage']} selesai dipelajari",
                    key=f"quest_done_{career['id']}_{stage['stage']}",
                )

        if career.get("bootcamps"):
            st.markdown("##### Rekomendasi Bootcamp & Program Pelatihan (Nasional & Internasional)")
            _render_resource_cards(career["bootcamps"], subtitle_key="focus", badge_meta_key="format")

        st.markdown("##### Sumber Belajar & Akademi Resmi (Nasional & Internasional)")
        _render_resource_cards(career["learning_resources"], subtitle_key="type")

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
                f"<p style='font-size: 0.88rem; color: #475569; margin-bottom: 8px;'>{html.escape(proj['description'])}</p>"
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

            checklist = cr.get("readiness_checklist", [])
            st.markdown("##### Checklist Siap Melamar (Interaktif)")
            if is_latest_card:
                ready_count = sum(
                    1 for idx in range(len(checklist))
                    if st.session_state.get(f"ready_chk_{career['id']}_{idx}", False)
                )
                st.caption(f"Kesiapanmu saat ini: **{ready_count}/{len(checklist)} syarat terpenuhi**")
                st.progress(ready_count / max(1, len(checklist)))
                for idx, chk in enumerate(checklist):
                    st.checkbox(chk, key=f"ready_chk_{career['id']}_{idx}")
            else:
                for chk in checklist:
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
                    "Saya akan memetakan profilmu ke karier IT paling relevan, lalu menyusun skill, "
                    "roadmap belajar 4 tahap, rekomendasi bootcamp, ide portfolio, dan persiapan perusahaan."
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
        kb = load_kb()
    except FileNotFoundError as err:
        st.error(f"Gagal memuat basis pengetahuan: {err}")
        st.stop()

    # Mirror Streamlit Secrets into env for cloud deployments (e.g., HF_MODEL_REPO, GEMINI_API_KEY)
    for secret_key in ("HF_MODEL_REPO", "GEMINI_API_KEY", "GEMINI_MODEL"):
        if not os.getenv(secret_key):
            try:
                if secret_key in st.secrets:
                    os.environ[secret_key] = str(st.secrets[secret_key])
            except Exception:
                pass

    agent = ITCareerPathAgent(
        kb=kb,
        classifier_loader=lambda: load_classifier(kb),
        gemini_api_key=st.session_state.custom_api_key or os.getenv("GEMINI_API_KEY", ""),
    )
    _start_background_prewarm(kb)
    state = st.session_state.agent_state

    with st.sidebar:
        st.markdown("### Navigasi & Kontrol")
        st.caption("Transformer Multi-class + Knowledge Base + Hybrid Agent")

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
                    f"Model: `{pred.get('model_name', 'indobert-transformer')}` | "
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
            st.caption("Belum ada profil dianalisis. Ketik minatmu di kolom chat atau pilih topik contoh.")

        st.divider()
        if st.button("Mulai Ulang Percakapan", use_container_width=True):
            st.session_state.agent_state = create_initial_state()
            st.session_state.starter_draft = ""
            del st.session_state["messages"]
            st.rerun()

    render_hero_banner(
        active_career=state.get("active_career"),
        phase=state.get("phase", "onboarding"),
        is_hybrid=agent.is_hybrid_configured,
    )

    if state.get("phase") == "onboarding" and len(st.session_state.messages) <= 2:
        st.markdown("##### Pilih topik contoh untuk diedit sesuai minatmu:")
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

    # Interactive quick-reply chips during clarification
    if state.get("phase") == "awaiting_clarification":
        st.markdown("##### Atau pilih jawaban cepat di bawah:")
        c_cols = st.columns(2)
        for idx, reply_opt in enumerate(CLARIFICATION_QUICK_REPLIES):
            with c_cols[idx % 2]:
                if st.button(reply_opt, key=f"clarify_{idx}", use_container_width=True):
                    process_user_turn(agent, reply_opt)
                    st.rerun()

    # Interactive follow-up chips once recommended
    if state.get("phase") == "recommended" and state.get("active_career"):
        st.markdown("##### Lanjutkan Diskusi Cepat:")
        f_cols = st.columns(2)
        for idx, q_text in enumerate(FOLLOWUP_SUGGESTIONS):
            with f_cols[idx % 2]:
                if st.button(q_text, key=f"followup_{idx}", use_container_width=True):
                    process_user_turn(agent, q_text)
                    st.rerun()

    placeholder_text = (
        f"Tanyakan lebih lanjut seputar {state['active_career']} atau ketik 'analisis ulang: ...'"
        if state.get("phase") == "recommended" and state.get("active_career")
        else "Ketik minat, aktivitas yang kamu sukai, dan teknologi/tools di sini lalu tekan Enter..."
    )
    if user_prompt := st.chat_input(placeholder_text):
        process_user_turn(agent, user_prompt)
        st.rerun()


if __name__ == "__main__":
    main()
