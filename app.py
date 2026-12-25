"""
Web Chatbot UI for IT CareerPath Agent.
iPhone frosted-glass interface with soft pastel rose-lavender-aqua gradients,
responsive layout, and interactive multi-turn quick replies.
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
    :root {
        --ink-dark: #2D2235;
        --ink-muted: #6B6073;
        --amber-main: #D6409F;
    }

    html, body, [class*="css"] {
        font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Plus Jakarta Sans", "Segoe UI", sans-serif;
    }

    [data-testid="stToolbar"],
    [data-testid="stDecoration"],
    #MainMenu,
    footer {
        display: none !important;
    }
    [data-testid="stHeader"],
    [data-testid="stBottom"],
    [data-testid="stBottom"] > div,
    [data-testid="stBottomBlockContainer"] {
        background: transparent !important;
    }
    [data-testid="stHeader"] {
        height: 2rem !important;
    }
    .block-container {
        padding-top: 1rem !important;
        padding-bottom: 2.5rem !important;
        max-width: 1020px !important;
    }

    /* Soft pearl-blush, lavender & aqua-ice pastel gradient backdrop */
    .stApp {
        background:
            radial-gradient(ellipse 65% 48% at 14% 14%, rgba(252, 228, 240, 0.88) 0%, transparent 62%),
            radial-gradient(ellipse 58% 48% at 86% 16%, rgba(214, 232, 252, 0.80) 0%, transparent 62%),
            radial-gradient(ellipse 58% 50% at 76% 84%, rgba(236, 224, 252, 0.78) 0%, transparent 60%),
            radial-gradient(ellipse 55% 45% at 18% 88%, rgba(250, 218, 234, 0.82) 0%, transparent 60%),
            linear-gradient(145deg, #FDF4F8 0%, #F4EEF8 50%, #EAF4FC 100%);
        background-attachment: fixed;
        color: var(--ink-dark);
    }

    /* Floating Pearl Frosted Glass Sidebar */
    [data-testid="stSidebar"] {
        background: rgba(255, 251, 253, 0.78) !important;
        backdrop-filter: blur(26px) saturate(165%) !important;
        -webkit-backdrop-filter: blur(26px) saturate(165%) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.86) !important;
        box-shadow: 4px 0 28px rgba(120, 62, 108, 0.06) !important;
    }
    [data-testid="stSidebar"] * {
        color: var(--ink-dark);
    }

    /* Sleek Floating Glass Top Bar */
    .hero-bar {
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        align-items: center;
        gap: 12px;
        padding: 13px 20px;
        margin-bottom: 18px;
        border-radius: 18px;
        background: rgba(255, 252, 254, 0.80);
        backdrop-filter: blur(26px) saturate(165%);
        -webkit-backdrop-filter: blur(26px) saturate(165%);
        border: 1px solid rgba(255, 255, 255, 0.88);
        box-shadow:
            inset 0 1px 0 rgba(255, 255, 255, 0.96),
            0 8px 24px rgba(120, 62, 108, 0.06);
    }
    .hero-bar-left {
        display: flex;
        flex-direction: column;
        gap: 2px;
    }
    .hero-title {
        font-size: clamp(1.05rem, 2vw, 1.22rem);
        font-weight: 700;
        letter-spacing: -0.02em;
        color: var(--ink-dark);
        line-height: 1.25;
    }
    .hero-sub {
        font-size: 0.83rem;
        color: var(--ink-muted);
        line-height: 1.4;
    }
    .hero-bar-right {
        display: flex;
        align-items: center;
        gap: 8px;
        flex-wrap: wrap;
    }
    .hero-chip {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 5px 12px;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
        background: rgba(255, 255, 255, 0.82);
        border: 1px solid rgba(28, 27, 25, 0.08);
        color: var(--ink-dark);
    }
    .hero-dot {
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: var(--amber-main);
    }

    /* Warm Alabaster Glass Buttons (outside dark assistant bubbles) */
    .stButton > button,
    .stDownloadButton > button {
        min-height: 44px;
        border: 1px solid rgba(255, 255, 255, 0.82) !important;
        border-radius: 14px !important;
        background: rgba(248, 246, 242, 0.84) !important;
        backdrop-filter: blur(20px) saturate(160%) !important;
        -webkit-backdrop-filter: blur(20px) saturate(160%) !important;
        color: var(--ink-dark) !important;
        font-weight: 600 !important;
        font-size: 0.94rem !important;
        box-shadow:
            inset 0 1px 0 rgba(255, 255, 255, 0.92),
            0 4px 14px rgba(45, 36, 28, 0.06) !important;
        transition: transform 0.15s ease, box-shadow 0.15s ease, background 0.15s ease !important;
        cursor: pointer !important;
    }
    .stButton > button:hover,
    .stDownloadButton > button:hover {
        background: rgba(255, 255, 255, 0.96) !important;
        border-color: rgba(201, 122, 52, 0.45) !important;
        transform: translateY(-1px);
        box-shadow: 0 8px 20px rgba(45, 36, 28, 0.10) !important;
    }
    .stButton > button:active,
    .stDownloadButton > button:active {
        transform: scale(0.99);
    }
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #D9469F 0%, #B83280 100%) !important;
        border: 1px solid rgba(255, 255, 255, 0.24) !important;
        color: #FFFFFF !important;
        box-shadow: 0 8px 20px rgba(214, 64, 159, 0.26) !important;
    }
    .stButton > button[kind="primary"] p,
    .stButton > button[kind="primary"] span,
    .stButton > button[kind="primary"] div {
        color: #FFFFFF !important;
    }
    .stButton > button[kind="primary"]:hover {
        background: linear-gradient(135deg, #C7368E 0%, #9F266D 100%) !important;
        color: #FFFFFF !important;
        transform: translateY(-1px);
        box-shadow: 0 10px 24px rgba(214, 64, 159, 0.34) !important;
    }
    .stButton > button:focus-visible,
    .stDownloadButton > button:focus-visible,
    [tabindex]:focus-visible {
        outline: 3px solid var(--amber-main) !important;
        outline-offset: 2px !important;
    }

    /* Frosted Alabaster Starter Draft Card */
    .st-key-starter_draft_card,
    [data-testid="stVerticalBlockBorderWrapper"] {
        background: rgba(248, 246, 242, 0.84) !important;
        backdrop-filter: blur(26px) saturate(160%) !important;
        -webkit-backdrop-filter: blur(26px) saturate(160%) !important;
        border: 1px solid rgba(255, 255, 255, 0.86) !important;
        border-radius: 20px !important;
        padding: 18px 20px !important;
        box-shadow:
            inset 0 1px 0 rgba(255, 255, 255, 0.94),
            0 12px 32px rgba(45, 36, 28, 0.08) !important;
    }
    [data-testid="stTextArea"] label p {
        font-size: 0.95rem !important;
        font-weight: 600 !important;
        color: var(--ink-dark) !important;
    }
    [data-testid="stTextArea"] [data-baseweb="textarea"] {
        background: rgba(255, 255, 255, 0.92) !important;
        border: 1px solid rgba(110, 103, 95, 0.22) !important;
        border-radius: 14px !important;
        transition: border-color 0.15s ease, box-shadow 0.15s ease !important;
    }
    [data-testid="stTextArea"] [data-baseweb="textarea"]:focus-within {
        border-color: var(--amber-main) !important;
        background: #FFFFFF !important;
        box-shadow: 0 0 0 3px rgba(201, 122, 52, 0.18) !important;
    }
    [data-testid="stTextArea"] textarea {
        background: transparent !important;
        color: var(--ink-dark) !important;
        font-size: 1rem !important;
        line-height: 1.6 !important;
        font-weight: 500 !important;
    }

    /* Luminous Pearl & Soft Blush-Lavender Frosted Glass Chat Bubbles (zero black) */
    [data-testid="stChatMessage"] {
        border-radius: 20px;
        padding: 1.15rem 1.35rem;
        margin-bottom: 1rem;
        transition: box-shadow 0.16s ease, border-color 0.16s ease;
    }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) {
        background: linear-gradient(145deg, rgba(255, 255, 255, 0.66) 0%, rgba(253, 244, 250, 0.54) 100%);
        backdrop-filter: blur(32px) saturate(200%);
        -webkit-backdrop-filter: blur(32px) saturate(200%);
        border: 1.5px solid rgba(255, 255, 255, 0.92);
        border-radius: 24px 24px 24px 8px;
        max-width: 96%;
        margin-right: auto;
        margin-left: 0;
        color: #2D2235;
        box-shadow:
            inset 0 1.5px 0 rgba(255, 255, 255, 0.98),
            inset 0 -1px 0 rgba(214, 64, 159, 0.08),
            0 14px 36px rgba(157, 78, 134, 0.10);
    }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) [data-testid="stMarkdownContainer"] p,
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) [data-testid="stMarkdownContainer"] li,
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) h1,
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) h2,
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) h3,
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) h4,
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) h5,
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) strong,
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) [data-testid="stCheckbox"] label p {
        color: #2D2235;
    }
    /* Guaranteed white text on active rose primary buttons & active tabs */
    [data-testid="stChatMessage"] .stButton > button[kind="primary"],
    [data-testid="stChatMessage"] .stButton > button[kind="primary"] p,
    [data-testid="stChatMessage"] .stButton > button[kind="primary"] span,
    [data-testid="stChatMessage"] .stTabs [data-baseweb="tab"][aria-selected="true"],
    [data-testid="stChatMessage"] .stTabs [data-baseweb="tab"][aria-selected="true"] p,
    [data-testid="stChatMessage"] .stTabs [data-baseweb="tab"][aria-selected="true"] span {
        color: #FFFFFF !important;
    }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) [data-testid="stCaptionContainer"] p {
        color: #6B5D75 !important;
    }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) code {
        background: rgba(255, 255, 255, 0.72) !important;
        color: #A62673 !important;
        border: 1px solid rgba(217, 70, 159, 0.22);
        border-radius: 6px;
        padding: 2px 6px;
    }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) .stButton > button:not([kind="primary"]) {
        background: linear-gradient(145deg, rgba(255, 255, 255, 0.72) 0%, rgba(253, 242, 249, 0.56) 100%) !important;
        backdrop-filter: blur(20px) saturate(190%) !important;
        -webkit-backdrop-filter: blur(20px) saturate(190%) !important;
        border: 1.5px solid rgba(255, 255, 255, 0.90) !important;
        color: #2D2235 !important;
        box-shadow:
            inset 0 1px 0 rgba(255, 255, 255, 0.96),
            0 4px 14px rgba(157, 78, 134, 0.08) !important;
    }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) .stButton > button:not([kind="primary"]) p {
        color: #2D2235 !important;
    }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) .stButton > button:not([kind="primary"]):hover {
        background: rgba(255, 255, 255, 0.90) !important;
        border-color: rgba(214, 64, 159, 0.45) !important;
    }

    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
        flex-direction: row-reverse;
        background: linear-gradient(135deg, rgba(252, 231, 243, 0.92) 0%, rgba(237, 231, 248, 0.88) 100%);
        backdrop-filter: blur(24px) saturate(180%);
        -webkit-backdrop-filter: blur(24px) saturate(180%);
        border: 1px solid rgba(217, 70, 159, 0.24);
        max-width: 74%;
        margin-left: auto;
        margin-right: 0;
        border-radius: 20px 20px 6px 20px;
        box-shadow:
            inset 0 1px 0 rgba(255, 255, 255, 0.90),
            0 8px 24px rgba(157, 78, 134, 0.10);
    }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stChatMessageContent"] {
        text-align: right;
    }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stChatMessageContent"] p {
        color: #241C2B !important;
    }
    [data-testid="stChatMessageContent"] > div > [data-testid="stElementContainer"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stChatMessageContent"] > div > [data-testid="stElementContainer"] [data-testid="stMarkdownContainer"] li {
        font-size: 1rem;
        line-height: 1.62;
    }

    /* Floating Pearl Glass Chat Input + Rose-Orchid Send Button */
    [data-testid="stChatInput"] {
        background: rgba(255, 252, 254, 0.92) !important;
        backdrop-filter: blur(26px) saturate(180%) !important;
        -webkit-backdrop-filter: blur(26px) saturate(180%) !important;
        border: 1px solid rgba(217, 70, 159, 0.22) !important;
        border-radius: 20px !important;
        padding: 5px 8px !important;
        max-width: 980px !important;
        margin: 0 auto 8px auto !important;
        box-shadow:
            inset 0 1px 0 #FFFFFF,
            0 12px 32px rgba(157, 78, 134, 0.11) !important;
    }
    [data-testid="stChatInput"]:focus-within {
        border-color: rgba(214, 64, 159, 0.60) !important;
        box-shadow:
            inset 0 1px 0 #FFFFFF,
            0 0 0 3px rgba(214, 64, 159, 0.15),
            0 14px 36px rgba(157, 78, 134, 0.14) !important;
    }
    [data-testid="stChatInput"] textarea {
        color: #241C2B !important;
        font-size: 1rem !important;
        font-weight: 500 !important;
    }
    [data-testid="stChatInput"] textarea::placeholder {
        color: #6B6073 !important;
        opacity: 1 !important;
    }
    [data-testid="stChatInputSubmitButton"] {
        background: linear-gradient(135deg, #D9469F 0%, #B83280 100%) !important;
        color: #FFFFFF !important;
        border-radius: 13px !important;
        min-width: 42px !important;
        min-height: 42px !important;
        box-shadow: 0 4px 14px rgba(214, 64, 159, 0.28) !important;
    }
    [data-testid="stChatInputSubmitButton"] svg {
        fill: #FFFFFF !important;
        color: #FFFFFF !important;
    }

    /* iPhone Liquid Glass Segmented Tabs (hide default underline bar, compact label so all 5 fit) */
    .stTabs [data-baseweb="tab-highlight"] {
        display: none !important;
    }
    .stTabs [data-baseweb="tab-border"] {
        background-color: rgba(217, 70, 159, 0.14) !important;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
        border-bottom: none;
        padding-bottom: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        min-height: 36px;
        border-radius: 11px;
        padding: 6px 11px;
        font-size: 0.84rem;
        font-weight: 600;
        color: #5B4E64;
        background: rgba(255, 255, 255, 0.62);
        backdrop-filter: blur(16px) saturate(180%);
        -webkit-backdrop-filter: blur(16px) saturate(180%);
        border: 1px solid rgba(255, 255, 255, 0.88);
        box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.94);
        transition: all 0.15s ease;
    }
    .stTabs [data-baseweb="tab"] p {
        font-size: 0.84rem !important;
        line-height: 1.25 !important;
        color: #5B4E64 !important;
    }
    .stTabs [data-baseweb="tab"]:hover {
        background: rgba(255, 255, 255, 0.88);
        border-color: rgba(214, 64, 159, 0.40);
    }
    .stTabs [data-baseweb="tab"]:hover p {
        color: #2D2235 !important;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #D9469F 0%, #B83280 100%) !important;
        border-color: rgba(255, 255, 255, 0.34) !important;
        color: #FFFFFF !important;
        box-shadow:
            inset 0 1px 0 rgba(255, 255, 255, 0.32),
            0 6px 16px rgba(214, 64, 159, 0.24);
    }
    .stTabs [aria-selected="true"] p,
    .stTabs [aria-selected="true"] span,
    .stTabs [aria-selected="true"] div {
        color: #FFFFFF !important;
    }

    /* iPhone Liquid Glass Banner inside Assistant Bubble */
    .career-banner {
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        align-items: center;
        gap: 10px;
        padding: 14px 18px;
        margin: 10px 0 14px 0;
        background: linear-gradient(135deg, rgba(252, 231, 243, 0.56) 0%, rgba(237, 231, 248, 0.58) 55%, rgba(224, 242, 254, 0.58) 100%);
        backdrop-filter: blur(20px) saturate(190%);
        -webkit-backdrop-filter: blur(20px) saturate(190%);
        border: 1.5px solid rgba(255, 255, 255, 0.88);
        border-radius: 16px;
        box-shadow:
            inset 0 1px 0 rgba(255, 255, 255, 0.94),
            0 6px 20px rgba(157, 78, 134, 0.08);
    }
    .career-banner-title {
        font-size: 1.12rem;
        font-weight: 700;
        color: #241C2B;
    }
    .career-banner-meta {
        font-family: "JetBrains Mono", monospace;
        font-size: 0.78rem;
        color: #6B6073;
    }

    .quest-stage {
        border-left: 3.5px solid #D6409F;
        background: rgba(255, 255, 255, 0.88);
        border-top: 1px solid rgba(217, 70, 159, 0.14);
        border-right: 1px solid rgba(217, 70, 159, 0.14);
        border-bottom: 1px solid rgba(217, 70, 159, 0.14);
        border-radius: 0 14px 14px 0;
        padding: 14px 18px;
        margin-bottom: 10px;
        box-shadow: 0 4px 14px rgba(157, 78, 134, 0.05);
        transition: border-color 0.16s ease, box-shadow 0.16s ease;
    }
    .quest-stage:hover {
        border-top-color: rgba(214, 64, 159, 0.36);
        border-right-color: rgba(214, 64, 159, 0.36);
        border-bottom-color: rgba(214, 64, 159, 0.36);
        box-shadow: 0 8px 22px rgba(157, 78, 134, 0.10);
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
        font-size: 0.72rem;
        font-weight: 700;
        background: linear-gradient(135deg, #D9469F 0%, #B83280 100%);
        color: #FFFFFF;
        padding: 3px 9px;
        border-radius: 6px;
    }
    .quest-stage-dur {
        font-family: "JetBrains Mono", monospace;
        font-size: 0.78rem;
        color: #6B6073;
    }
    .quest-stage-title {
        font-size: 1rem;
        font-weight: 700;
        color: #241C2B;
        margin-bottom: 6px;
    }
    .quest-outcome {
        margin-top: 8px;
        padding: 8px 12px;
        background: rgba(252, 231, 243, 0.58);
        border-left: 3px solid #D6409F;
        border-radius: 0 8px 8px 0;
        color: #241C2B;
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
        background: rgba(255, 255, 255, 0.88);
        border: 1px solid rgba(217, 70, 159, 0.14);
        border-radius: 14px;
        padding: 15px 17px;
        box-shadow: 0 4px 14px rgba(157, 78, 134, 0.05);
        transition: border-color 0.16s ease, box-shadow 0.16s ease;
    }
    .proj-card:hover {
        border-color: rgba(214, 64, 159, 0.38);
        box-shadow: 0 8px 22px rgba(157, 78, 134, 0.10);
    }
    .proj-level {
        font-family: "JetBrains Mono", monospace;
        font-size: 0.72rem;
        font-weight: 700;
        color: #FFFFFF;
        background: linear-gradient(135deg, #D9469F 0%, #B83280 100%);
        display: inline-block;
        padding: 3px 8px;
        border-radius: 6px;
        margin-bottom: 8px;
    }
    .proj-title {
        font-size: 0.98rem;
        font-weight: 700;
        color: #241C2B;
        margin-bottom: 6px;
    }
    .tech-pill {
        display: inline-block;
        padding: 3px 9px;
        border-radius: 999px;
        font-family: "JetBrains Mono", monospace;
        font-size: 0.74rem;
        background: #FDF2F8;
        border: 1px solid rgba(217, 70, 159, 0.28);
        color: #A62673;
        font-weight: 600;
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
            grid-template-columns: 1fr !important;
            gap: 14px !important;
            padding: 18px 18px !important;
            border-radius: 18px !important;
            margin-bottom: 14px !important;
        }
        .hero-rail {
            border-left: none !important;
            border-top: 1px solid rgba(0, 63, 136, 0.12) !important;
            padding-left: 0 !important;
            padding-top: 12px !important;
            flex-direction: row !important;
            flex-wrap: wrap !important;
            gap: 10px 14px !important;
        }
        .hero-sub {
            font-size: 0.88rem !important;
            margin-bottom: 8px !important;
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
    """Render sleek floating frosted-glass top bar."""
    title = html.escape(active_career) if active_career else "IT CareerPath Agent"
    if phase == "recommended" and active_career:
        subtitle = "Detail skill, urutan belajar, ide proyek, dan persiapan melamar kerja"
        step_lbl = "Tahap 3/3"
    elif phase == "awaiting_clarification":
        subtitle = "Ceritakan sedikit lagi supaya rekomendasinya makin pas"
        step_lbl = "Tahap 2/3"
    else:
        subtitle = "Bantu kamu nemuin jalur karier IT yang pas dan langkah belajarnya"
        step_lbl = "Tahap 1/3"

    mode_lbl = "Hybrid Gemini" if is_hybrid else "Offline Lokal"

    st.markdown(
        f"<div class='hero-bar'>"
        f"<div class='hero-bar-left'>"
        f"<div class='hero-title'>{title}</div>"
        f"<div class='hero-sub'>{subtitle}</div>"
        f"</div>"
        f"<div class='hero-bar-right'>"
        f"<span class='hero-chip'>{step_lbl}</span>"
        f"<span class='hero-chip'><span class='hero-dot'></span>{mode_lbl}</span>"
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
        scope_color = "#D6409F" if scope == "Nasional" else "#6D5A9E"
        meta_html = (
            f"<span style='font-size: 0.75rem; color: #6B6073; margin-left: 8px;'>{html.escape(item[badge_meta_key])}</span>"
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
                f"<a href='{html.escape(item['url'])}' target='_blank' rel='noopener noreferrer' style='color: #A62673; text-decoration: underline;'>"
                f"{html.escape(item['name'])}</a></div>"
                f"<div style='font-size: 0.82rem; color: #6B6073; margin-top: 2px;'>{html.escape(item[subtitle_key])}</div>"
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
        st.caption("Pilih salah satu opsi di bawah kalau mau lihat perbandingan detailnya:")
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
                f"<div style='margin: 2px 0 12px 0; display: flex; flex-wrap: wrap; align-items: center; gap: 6px;'>"
                f"<span style='font-size: 0.85rem; font-weight: 600; color: #6B6073;'>Dari ceritamu, kamu tertarik pada:</span>"
                f"{sig_pills}</div>",
                unsafe_allow_html=True,
            )

        st.markdown("#### Kenapa peran ini cocok buatmu?")
        st.write(personal_reason or career["summary"])

        st.markdown("#### Kerjaan sehari-hari di posisi ini")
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
                f"<div style='font-weight: 700; color: #241C2B;'>Peta Roadmap Resmi Industri (roadmap.sh)</div>"
                f"<div style='font-size: 0.84rem; color: #6B6073;'>Lihat diagram visual interaktif materi dan teknologi untuk {html.escape(career['title'])}.</div>"
                f"</div>"
                f"<a href='{html.escape(roadmap_url)}' target='_blank' rel='noopener noreferrer' "
                f"style='background: linear-gradient(135deg, #D9469F 0%, #B83280 100%); color: #FFFFFF; padding: 9px 15px; border-radius: 10px; "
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
            st.markdown(f"**Progres belajarmu:** `{done_count}/{total_stages} tahap selesai`")
            st.progress(done_count / max(1, total_stages))

        st.caption("Urutan belajar dari dasar sampai siap melamar kerja:")
        for stage in career["roadmap"]:
            topics_li = "".join(f"<li>{html.escape(t)}</li>" for t in stage["topics"])
            st.markdown(
                f"<div class='quest-stage'>"
                f"<div class='quest-stage-head'>"
                f"<span class='quest-stage-tag'>TAHAP {stage['stage']}</span>"
                f"<span class='quest-stage-dur'>Estimasi: {html.escape(stage['duration_estimate'])}</span>"
                f"</div>"
                f"<div class='quest-stage-title'>{html.escape(stage['title'])}</div>"
                f"<ul style='margin: 0 0 4px 18px; padding: 0; font-size: 0.9rem;'>{topics_li}</ul>"
                f"<div class='quest-outcome'><strong>Target hasil:</strong> {html.escape(stage['outcome'])}</div>"
                f"</div>",
                unsafe_allow_html=True,
            )
            if is_latest_card:
                st.checkbox(
                    f"Sudah selesai dipelajari (Tahap {stage['stage']})",
                    key=f"quest_done_{career['id']}_{stage['stage']}",
                )

        if career.get("bootcamps"):
            st.markdown("##### Rekomendasi Bootcamp & Pelatihan")
            _render_resource_cards(career["bootcamps"], subtitle_key="focus", badge_meta_key="format")

        st.markdown("##### Sumber Belajar & Akademi Resmi")
        _render_resource_cards(career["learning_resources"], subtitle_key="type")

    with tab4:
        st.caption("Ide proyek yang bisa kamu bangun buat isi portofolio atau GitHub:")
        proj_html = ["<div class='proj-grid'>"]
        for proj in career["portfolio_projects"]:
            feats = "".join(f"<li>{html.escape(f)}</li>" for f in proj["key_features"])
            pills = "".join(f"<span class='tech-pill'>{html.escape(t)}</span>" for t in proj["tech_stack"])
            proj_html.append(
                f"<div class='proj-card'>"
                f"<span class='proj-level'>LEVEL: {html.escape(proj['level'].upper())}</span>"
                f"<div class='proj-title'>{html.escape(proj['name'])}</div>"
                f"<p style='font-size: 0.88rem; color: #6B6073; margin-bottom: 8px;'>{html.escape(proj['description'])}</p>"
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
            st.caption("Gambaran kerja tim dan proses rekrutmen yang biasanya ditemui:")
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
            st.markdown("##### Checklist sebelum mulai melamar")
            if is_latest_card:
                ready_count = sum(
                    1 for idx in range(len(checklist))
                    if st.session_state.get(f"ready_chk_{career['id']}_{idx}", False)
                )
                st.caption(f"Kesiapanmu saat ini: **{ready_count}/{len(checklist)} poin terpenuhi**")
                st.progress(ready_count / max(1, len(checklist)))
                for idx, chk in enumerate(checklist):
                    st.checkbox(chk, key=f"ready_chk_{career['id']}_{idx}")
            else:
                for chk in checklist:
                    st.markdown(f"- [ ] {chk}")

            if cr.get("research_insights"):
                st.markdown("##### Sumber & Referensi")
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
                    "Halo! Aku siap bantu kamu cari jalur karier IT yang cocok.\n\n"
                    "Cerita aja hal apa yang kamu suka, kegiatan yang bikin kamu betah, atau tools yang pernah kamu coba. "
                    "Nanti aku bantu pilihkan peran yang paling pas, lengkap dengan urutan belajar, rekomendasi bootcamp, "
                    "ide proyek portofolio, dan tips masuk perusahaan."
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
        with st.spinner("Lagi membaca ceritamu..."):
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
            with st.container(border=True, key="starter_draft_card"):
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
