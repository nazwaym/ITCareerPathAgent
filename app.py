"""
Streamlit Chatbot UI for IT CareerPath Agent.
Run with: streamlit run app.py
"""

from __future__ import annotations

import os
from typing import Any

import streamlit as st
from dotenv import load_dotenv

from src.agent import ITCareerPathAgent, create_initial_state
from src.classifier import CareerClassifier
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
    .career-badge {
        display: inline-block;
        padding: 0.25rem 0.7rem;
        border-radius: 999px;
        font-size: 0.82rem;
        font-weight: 600;
        background: rgba(56, 189, 248, 0.16);
        border: 1px solid rgba(56, 189, 248, 0.4);
        margin-right: 0.4rem;
        margin-bottom: 0.35rem;
    }
    .tech-pill {
        display: inline-block;
        padding: 0.18rem 0.55rem;
        border-radius: 6px;
        font-size: 0.78rem;
        background: rgba(148, 163, 184, 0.18);
        border: 1px solid rgba(148, 163, 184, 0.35);
        margin-right: 0.35rem;
        margin-bottom: 0.3rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

STARTER_PROMPTS = [
    (
        "🎨 Web & Desain UI/UX",
        "Saya suka membuat tampilan website, tertarik dengan desain UI/UX, dan senang menggunakan HTML, CSS, serta JavaScript.",
    ),
    (
        "📊 Analisis Data & Dashboard",
        "Saya senang mengolah data angka di Excel dan SQL, mencari tren penjualan, serta membuat visualisasi dashboard di Tableau atau Power BI.",
    ),
    (
        "🤖 AI, NLP & Deep Learning",
        "Saya tertarik melatih model Deep Learning dan NLP pakai PyTorch serta HuggingFace Transformer lalu men-deploy chatbot cerdas.",
    ),
    (
        "🛡️ Keamanan Siber & Jaringan",
        "Saya suka mengoprek Linux, menganalisis paket jaringan di Wireshark, dan menguji celah keamanan web OWASP secara etis.",
    ),
]

FOLLOWUP_SUGGESTIONS = [
    "Apa perbedaan utama karier ini dengan rekomendasi peringkat ke-2?",
    "Kalau saya masih pemula, urutan belajar paling efektif mulai dari mana?",
    "Proyek portfolio mana yang paling penting disiapkan untuk melamar magang?",
]


@st.cache_resource(show_spinner="Memuat model Pre-trained Transformer & Basis Pengetahuan...")
def load_core_resources() -> tuple[CareerKnowledgeBase, CareerClassifier]:
    kb = CareerKnowledgeBase()
    clf = CareerClassifier(kb=kb)
    return kb, clf


def render_career_card(
    career: dict[str, Any],
    prediction: dict[str, Any] | None,
    personal_reason: str,
    card_key: str,
) -> None:
    """Render structured 4-tab Career Recommendation, Skills, Roadmap, and Portfolio card."""
    st.markdown(
        f"<span class='career-badge'>🎯 Fokus Karier: {career['title']}</span>"
        f"<span class='career-badge'>📋 O*NET: {career['onet_reference']}</span>",
        unsafe_allow_html=True,
    )

    tab1, tab2, tab3, tab4 = st.tabs([
        "🎯 Ringkasan & Alasan",
        "🛠️ Skill & Tech Stack",
        "🗺️ Roadmap Belajar",
        "💼 Proyek Portfolio",
    ])

    with tab1:
        if prediction and prediction.get("top_k"):
            cols = st.columns(len(prediction["top_k"]))
            for idx, item in enumerate(prediction["top_k"]):
                with cols[idx]:
                    medal = ["🥇 Peringkat 1", "🥈 Peringkat 2", "🥉 Peringkat 3"][idx]
                    st.metric(
                        label=f"{medal}",
                        value=f"{item['percentage']:.1f}%",
                        delta=item["title"],
                        delta_color="off",
                    )
        st.markdown("#### Mengapa Karier Ini Relevan dengan Profilmu?")
        st.write(personal_reason or career["summary"])

        st.markdown("#### Tanggung Jawab Harian di Industri")
        for duty in career["daily_responsibilities"]:
            st.markdown(f"- {duty}")

    with tab2:
        c1, c2, c3 = st.columns(3)
        skills = career["skills"]
        with c1:
            st.markdown("##### 🧱 Fundamental")
            for s in skills["fundamental"]:
                st.markdown(f"- {s}")
        with c2:
            st.markdown("##### ⚙️ Teknis & Tools")
            for s in skills["technical_and_tools"]:
                st.markdown(f"- {s}")
        with c3:
            st.markdown("##### 🤝 Soft Skills")
            for s in skills["soft_skills"]:
                st.markdown(f"- {s}")

    with tab3:
        st.caption("Urutan belajar bertahap dari pondasi dasar hingga siap melamar pekerjaan/magang:")
        for stage in career["roadmap"]:
            expanded = stage["stage"] in (1, 2)
            with st.expander(
                f"Tahap {stage['stage']}: {stage['title']}  •  ⏱️ Estimasi {stage['duration_estimate']}",
                expanded=expanded,
            ):
                st.markdown("**Materi & Topik Utama:**")
                for topic in stage["topics"]:
                    st.markdown(f"- {topic}")
                st.info(f"**Target Capaian:** {stage['outcome']}")

        st.markdown("##### 📚 Sumber Belajar Rujukan")
        res_cols = st.columns(min(4, len(career["learning_resources"])))
        for idx, res in enumerate(career["learning_resources"]):
            with res_cols[idx % len(res_cols)]:
                st.markdown(f"**[{res['name']}]({res['url']})**  \n*{res['type']}*")

    with tab4:
        st.caption("Bangun proyek berikut secara bertahap sebagai bukti kemampuan di GitHub / CV:")
        p_cols = st.columns(3)
        for idx, proj in enumerate(career["portfolio_projects"]):
            with p_cols[idx % 3]:
                with st.container(border=True):
                    st.markdown(f"**Level {proj['level']}**")
                    st.markdown(f"#### {proj['name']}")
                    st.write(proj["description"])
                    st.markdown("**Fitur Kunci:**")
                    for feat in proj["key_features"]:
                        st.markdown(f"- {feat}")
                    pills = "".join(f"<span class='tech-pill'>{t}</span>" for t in proj["tech_stack"])
                    st.markdown(pills, unsafe_allow_html=True)


def init_session() -> None:
    if "agent_state" not in st.session_state:
        st.session_state.agent_state = create_initial_state()
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": (
                    "Halo! Saya **IT CareerPath Agent** 👋\n\n"
                    "Ceritakan **minat, aktivitas yang kamu sukai, ketertarikan, atau teknologi/tools** yang pernah kamu pelajari. "
                    "Saya akan mengklasifikasikan bidang karier IT yang paling relevan menggunakan **Pre-trained Transformer**, "
                    "menjelaskan alasannya, serta menyusun **daftar skill, roadmap belajar bertahap, dan ide proyek portfolio** untukmu."
                ),
                "card": None,
            }
        ]
    if "custom_api_key" not in st.session_state:
        st.session_state.custom_api_key = os.getenv("GEMINI_API_KEY", "")


def process_user_turn(agent: ITCareerPathAgent, prompt: str) -> None:
    st.session_state.messages.append({"role": "user", "content": prompt, "card": None})
    history_for_llm = [
        {"role": m["role"], "content": m["content"]}
        for m in st.session_state.messages[:-1]
    ]
    result = agent.respond(
        user_message=prompt,
        state=st.session_state.agent_state,
        chat_history=history_for_llm,
    )
    card_payload = None
    if result.get("show_career_card") and result.get("career_data"):
        card_payload = {
            "career": result["career_data"],
            "prediction": result.get("prediction"),
            "personal_reason": result.get("personal_reason", ""),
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
        st.error(str(err))
        st.stop()

    agent = ITCareerPathAgent(
        classifier=classifier,
        kb=kb,
        gemini_api_key=st.session_state.custom_api_key,
    )
    state = st.session_state.agent_state

    # ----------------------------------------------------------------- Sidebar
    with st.sidebar:
        st.title("🧭 IT CareerPath Agent")
        st.caption("Multi-class Transformer Classifier + Knowledge Base + Hybrid Agent")

        mode_label = (
            "🟢 Hybrid (Transformer + Gemini LLM)"
            if agent.is_hybrid_configured
            else "🔵 Offline Lokal (Transformer + KB)"
        )
        st.info(f"**Mode Aktif:** {mode_label}")

        with st.expander("⚙️ Konfigurasi Gemini API (Opsional)"):
            api_input = st.text_input(
                "GEMINI_API_KEY",
                value=st.session_state.custom_api_key,
                type="password",
                help="Kosongkan jika ingin memakai Mode Offline Lokal. Isi API key Gemini untuk penjelasan & tanya jawab LLM.",
            )
            if api_input != st.session_state.custom_api_key:
                st.session_state.custom_api_key = api_input.strip()
                st.rerun()

        st.divider()

        pred = state.get("last_prediction")
        if pred and pred.get("top_k"):
            st.subheader("📊 Hasil Klasifikasi Top-3")
            for item in pred["top_k"]:
                st.markdown(f"**{item['rank']}. {item['title']}** (`{item['percentage']:.1f}%`)")
                st.progress(min(1.0, max(0.0, float(item["probability"]))))
            st.caption(
                f"Model: `{classifier.config.get('best_key', 'transformer')}` • "
                f"Latensi: `{pred.get('latency_ms', 0):.1f} ms`"
            )

            st.divider()
            st.subheader("🔄 Fokus Karier Aktif")
            all_titles = kb.get_all_titles()
            current_active = state.get("active_career") or pred["top_k"][0]["title"]
            current_idx = all_titles.index(current_active) if current_active in all_titles else 0
            selected_career = st.selectbox(
                "Pilih karier untuk dijelajahi / ditanyakan:",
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
                    label="📥 Unduh Roadmap & Panduan (.md)",
                    data=md_export.encode("utf-8"),
                    file_name=f"roadmap_{slug}.md",
                    mime="text/markdown",
                    use_container_width=True,
                )
        else:
            st.caption("Belum ada profil minat yang dianalisis. Ketik deskripsi minatmu di kolom chat!")

        st.divider()
        if st.button("🗑️ Mulai Ulang Percakapan", use_container_width=True):
            st.session_state.agent_state = create_initial_state()
            del st.session_state["messages"]
            st.rerun()

    # --------------------------------------------------------------- Main Area
    st.markdown("## 🧭 IT CareerPath Agent")
    st.caption(
        "Agen AI Rekomendasi Karier dan Roadmap Belajar di Bidang IT • "
        "Pre-trained Transformer Multi-class Text Classification"
    )

    # Starter prompts before first classification
    if state.get("phase") == "onboarding" and len(st.session_state.messages) <= 2:
        st.markdown("##### 💡 Coba Contoh Deskripsi Minat:")
        s_cols = st.columns(2)
        for idx, (label, sample_text) in enumerate(STARTER_PROMPTS):
            with s_cols[idx % 2]:
                if st.button(label, key=f"starter_{idx}", use_container_width=True):
                    process_user_turn(agent, sample_text)
                    st.rerun()

    # Render chat history
    for idx, msg in enumerate(st.session_state.messages):
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("card"):
                render_career_card(
                    career=msg["card"]["career"],
                    prediction=msg["card"].get("prediction"),
                    personal_reason=msg["card"].get("personal_reason", ""),
                    card_key=f"card_{idx}",
                )
            if msg.get("mode_used"):
                st.caption(f"⚡ Diproses melalui: *{msg['mode_used']}*")

    # Quick follow-up suggestion chips once a career is recommended
    if state.get("phase") == "recommended" and state.get("active_career"):
        st.markdown("##### 💬 Pertanyaan Lanjutan Cepat:")
        f_cols = st.columns(3)
        for idx, q_text in enumerate(FOLLOWUP_SUGGESTIONS):
            with f_cols[idx]:
                if st.button(q_text, key=f"followup_{idx}", use_container_width=True):
                    process_user_turn(agent, q_text)
                    st.rerun()

    # Chat input box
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
