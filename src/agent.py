"""
Hybrid Agentic AI Orchestrator for IT CareerPath Agent.
Combines:
  - Tool 1: Fine-tuned Pre-trained Transformer (Multi-class Text Classifier)
  - Tool 2: Structured 12-Career Indonesian Knowledge Base
  - Conversational Layer: Gemini REST API (Hybrid Mode) with automatic 100% Local Fallback
"""

from __future__ import annotations

import json
import os
from collections.abc import Callable
from typing import Any

import requests
from dotenv import load_dotenv

from src.knowledge_base import CareerKnowledgeBase, normalize_user_text

load_dotenv()

REPROFILE_TRIGGERS = (
    "analisis ulang",
    "rekomendasi ulang",
    "ganti profil",
    "kalau minat saya sebenarnya",
    "coba klasifikasi",
    "profil baru:",
)

COMPARISON_TRIGGERS = (
    "beda",
    "bedanya",
    "perbedaan",
    "banding",
    "bandingkan",
    "dibanding",
    "versus",
    " vs ",
    "mending mana",
    "pilih mana",
)

SWITCH_TRIGGERS = (
    "ganti ke",
    "pindah ke",
    "fokus ke",
    "tampilkan roadmap",
    "lihat roadmap",
    "lihat detail",
    "pilihan kedua",
    "pilihan ke-2",
    "pilihan 2",
    "nomor 2",
    "pilihan ketiga",
    "pilihan ke-3",
    "pilihan 3",
    "nomor 3",
)


def create_initial_state() -> dict[str, Any]:
    """Create a fresh serializable session state dictionary."""
    return {
        "phase": "onboarding",  # "onboarding" | "awaiting_clarification" | "recommended"
        "user_profile_parts": [],
        "combined_profile": "",
        "active_career": None,
        "last_prediction": None,
        "personal_reasons": {},
        "matched_signals": {},
        "clarification_count": 0,
        "last_mode_used": "Standby",
    }


class ITCareerPathAgent:
    """Agentic orchestrator managing profiling, clarification, recommendation, and follow-up Q&A."""

    def __init__(
        self,
        classifier: Any = None,
        kb: CareerKnowledgeBase | None = None,
        gemini_api_key: str | None = None,
        gemini_model: str | None = None,
        classifier_loader: Callable[[], Any] | None = None,
    ) -> None:
        self.kb = kb or CareerKnowledgeBase()
        self._classifier = classifier
        self._classifier_loader = classifier_loader
        self.gemini_api_key = (
            gemini_api_key if gemini_api_key is not None else os.getenv("GEMINI_API_KEY", "")
        ).strip()
        self.gemini_model = (
            gemini_model or os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        ).strip()

    @property
    def classifier(self) -> Any:
        if self._classifier is None:
            if self._classifier_loader is not None:
                self._classifier = self._classifier_loader()
            else:
                from src.classifier import CareerClassifier

                self._classifier = CareerClassifier(kb=self.kb)
        return self._classifier

    def set_api_key(self, api_key: str, model_name: str | None = None) -> None:
        self.gemini_api_key = (api_key or "").strip()
        if model_name:
            self.gemini_model = model_name.strip()

    @property
    def is_hybrid_configured(self) -> bool:
        return bool(self.gemini_api_key)

    def _call_gemini(self, system_prompt: str, user_prompt: str, chat_history: list[dict[str, str]] | None = None) -> str | None:
        """Call Gemini REST API via requests. Returns None on missing key or network/API error."""
        if not self.gemini_api_key:
            return None

        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.gemini_model}:generateContent"
        contents: list[dict[str, Any]] = []
        if chat_history:
            for msg in chat_history[-6:]:
                role = "user" if msg.get("role") == "user" else "model"
                text = (msg.get("content") or "").strip()
                if text:
                    contents.append({"role": role, "parts": [{"text": text[:1500]}]})
        contents.append({"role": "user", "parts": [{"text": user_prompt}]})

        payload = {
            "systemInstruction": {"parts": [{"text": system_prompt}]},
            "contents": contents,
            "generationConfig": {
                "temperature": 0.45,
                "maxOutputTokens": 750,
            },
        }
        try:
            resp = requests.post(
                url,
                params={"key": self.gemini_api_key},
                json=payload,
                timeout=18,
            )
            if resp.status_code != 200:
                return None
            data = resp.json()
            candidates = data.get("candidates") or []
            if not candidates:
                return None
            parts = candidates[0].get("content", {}).get("parts", [])
            text = "".join(p.get("text", "") for p in parts).strip()
            return text or None
        except Exception:
            return None

    def _build_local_personal_reason(
        self,
        user_profile: str,
        top_k: list[dict[str, Any]],
        target_title: str,
    ) -> str:
        career = self.kb.get_career(target_title)
        if not career:
            return ""
        signals = self.kb.extract_matched_signals(user_profile, target_title)
        top1 = top_k[0]
        top2 = top_k[1] if len(top_k) > 1 else None

        if signals:
            sig_str = ", ".join(f"**{s}**" for s in signals)
            opening = (
                f"Dari ceritamu soal {sig_str}, peran **{career['title']}** kelihatan paling nyambung dengan minatmu."
            )
        else:
            opening = (
                f"Dari aktivitas dan minat yang kamu ceritakan, peran **{career['title']}** kelihatan paling cocok buatmu."
            )

        body = f"{opening} {career['summary']}"

        if top2 and target_title == top1["title"]:
            gap = top1["percentage"] - top2["percentage"]
            if gap <= 18.0:
                alt_signals = self.kb.extract_matched_signals(user_profile, top2["title"])
                alt_note = f" (terutama di bagian {', '.join(alt_signals[:3])})" if alt_signals else ""
                body += (
                    f"\n\nMinatmu juga cukup dekat dengan **{top2['title']}**"
                    f"{alt_note}. Kamu bisa bandingkan keduanya atau pindah fokus kapan saja."
                )
        return body

    def _generate_recommendation_message(
        self,
        user_profile: str,
        pred: PredictionResult,
        target_title: str,
        chat_history: list[dict[str, str]] | None = None,
    ) -> tuple[str, str, str]:
        """Return (personal_reason, chat_reply_markdown, mode_used)."""
        career = self.kb.get_career(target_title)
        assert career is not None
        signals = self.kb.extract_matched_signals(user_profile, target_title)
        local_reason = self._build_local_personal_reason(user_profile, pred.top_k, target_title)

        system_prompt = (
            "Kamu adalah IT CareerPath Agent, konsultan karier IT berbahasa Indonesia yang ramah, objektif, dan terstruktur. "
            "Klasifikasi karier SUDAH dilakukan oleh model Pre-trained Transformer. "
            "Tugasmu adalah menjelaskan alasan personal mengapa rekomendasi utama cocok dengan input pengguna (2 paragraf ringkas) "
            "berdasarkan sinyal kata kunci/minat yang benar-benar ditulis pengguna, menyebutkan 2 alternatif terdekatnya, "
            "lalu mengajak pengguna mengeksplorasi tab Skill, Quest Roadmap, dan Proyek Portfolio di bawah. "
            "JANGAN menyebutkan angka persentase kecocokan mentah (seperti 78% atau 90%) agar tidak membingungkan pengguna; "
            "gunakan penjelasan berbasis bukti minat dan teknologi yang mereka tulis."
        )
        user_prompt = (
            f"Deskripsi minat pengguna: \"{user_profile}\"\n"
            f"Hasil Top-3 Transformer Classifier: {[item['title'] for item in pred.top_k]}\n"
            f"Karier fokus utama: {career['title']} ({career['onet_reference']})\n"
            f"Sinyal kata kunci yang cocok: {signals}\n"
            f"Ringkasan peran KB: {career['summary']}\n"
            f"Skill teknis utama KB: {career['skills']['technical_and_tools']}\n"
            "Tuliskan pengantar rekomendasi & alasan personal dalam Bahasa Indonesia yang hangat dan to-the-point (maksimal 160 kata)."
        )

        llm_text = self._call_gemini(system_prompt, user_prompt, chat_history)
        if llm_text:
            return llm_text, llm_text, "Hybrid (Transformer + Gemini LLM)"

        reply = (
            f"Dari ceritamu, **{career['title']}** kelihatan paling cocok buatmu.\n\n"
            f"Kalau mau lihat alternatif lain, klik aja langsung pilihan antara "
            f"**{pred.top_k[0]['title']}**, **{pred.top_k[1]['title']}**, atau **{pred.top_k[2]['title']}** "
            f"di bawah buat cek skill, urutan belajar, ide proyek, dan persiapan kerjanya."
        )
        return local_reason, reply, "Offline Lokal (Transformer + Knowledge Base)"

    def _generate_out_of_scope_reply(self, user_text: str, chat_history: list[dict[str, str]] | None) -> tuple[str, str]:
        norm = normalize_user_text(user_text)
        is_greeting = any(g in norm.split()[:3] for g in ["halo", "hai", "hi", "hello", "selamat", "pagi", "siang", "sore", "malam", "assalamualaikum"])

        if is_greeting:
            msg = (
                "Halo! Aku siap bantu kamu cari jalur karier IT yang pas.\n\n"
                "Cerita aja hal yang kamu suka, kegiatan yang bikin betah, atau tools yang pernah kamu coba. Misalnya:\n"
                "- *\"Aku suka bikin tampilan website, tertarik desain UI/UX, dan pernah coba HTML, CSS, sama JavaScript.\"*\n"
                "- *\"Aku senang ngolah data di Excel dan SQL lalu bikin dashboard.\"*\n"
                "- *\"Aku tertarik keamanan jaringan, Linux, dan cari celah keamanan web.\"*"
            )
            return msg, "Offline Lokal (Guardrail)"

        msg = (
            "Makasih sudah cerita! Saat ini aku memang fokus membantu memilih **jalur karier di bidang IT**.\n\n"
            "Kalau kamu penasaran bidang IT mana yang bisa nyambung dengan minatmu, coba cerita aktivitas digital "
            "apa yang paling bikin kamu tertarik, misalnya **bikin desain tampilan aplikasi (UI/UX)**, "
            "**bikin website atau aplikasi HP**, **ngolah data & angka**, **nyari bug di aplikasi**, atau **urusan keamanan & server**."
        )
        return msg, "Offline Lokal (Out-of-Scope Guardrail)"

    def _generate_clarification_reply(
        self,
        combined_text: str,
        pred: PredictionResult,
        chat_history: list[dict[str, str]] | None,
    ) -> tuple[str, str]:
        c1, c2 = pred.top_k[0]["title"], pred.top_k[1]["title"]
        system_prompt = (
            "Kamu adalah IT CareerPath Agent. Deskripsi minat pengguna saat ini masih terlalu singkat atau ambigu "
            "sehingga skor keyakinan klasifikasi belum cukup tinggi. Ajukan tepat 2 pertanyaan klarifikasi singkat, "
            "ramah, dan mudah dijawab pemula untuk memperjelas minat mereka di bidang IT."
        )
        user_prompt = (
            f"Input pengguna sejauh ini: \"{combined_text}\"\n"
            f"Alasan perlu klarifikasi: {pred.status_reason}\n"
            f"Kandidat sementara teratas: {c1} dan {c2}.\n"
            "Tuliskan respons singkat (maks 90 kata) berisi 2 pertanyaan klarifikasi bernomor."
        )
        llm_text = self._call_gemini(system_prompt, user_prompt, chat_history)
        if llm_text:
            return llm_text, "Hybrid (Transformer + Gemini LLM)"

        reply = (
            "Biar rekomendasinya pas dan nggak meleset, boleh cerita sedikit lagi?\n\n"
            "1. **Kegiatan apa yang paling bikin kamu betah?** "
            "(misalnya: *bikin desain tampilan di Figma*, *ngoding web atau aplikasi HP*, *ngurus logika server & API*, "
            "*ngolah data/AI*, *nyari bug aplikasi*, atau *ngoprek jaringan & server Linux*?)\n"
            "2. **Ada tools, bahasa pemrograman, atau mata kuliah** yang pernah kamu coba dan kamu suka?"
        )
        return reply, "Offline Lokal (Agentic Clarification)"

    def _generate_comparison_reply(
        self,
        career_a_title: str,
        career_b_title: str,
        user_question: str,
        user_profile: str,
        chat_history: list[dict[str, str]] | None,
    ) -> tuple[str, str]:
        ca = self.kb.get_career(career_a_title)
        cb = self.kb.get_career(career_b_title)
        if not ca or not cb:
            return "Maaf, data perbandingan karier tidak ditemukan.", "Offline Lokal"

        system_prompt = (
            "Kamu adalah IT CareerPath Agent. Bandingkan dua karier IT berikut secara objektif, ringkas, dan jelas "
            "berdasarkan data Knowledge Base yang diberikan, lalu beri saran kapan pengguna sebaiknya memilih masing-masing "
            "sesuai profil minatnya. Gunakan format poin atau tabel markdown singkat."
        )
        user_prompt = (
            f"Profil pengguna: \"{user_profile}\"\n"
            f"Pertanyaan pengguna: \"{user_question}\"\n"
            f"Karier A ({ca['title']}): {ca['summary']} | Tools: {ca['skills']['technical_and_tools']}\n"
            f"Karier B ({cb['title']}): {cb['summary']} | Tools: {cb['skills']['technical_and_tools']}"
        )
        llm_text = self._call_gemini(system_prompt, user_prompt, chat_history)
        if llm_text:
            return llm_text, "Hybrid (Transformer + Gemini LLM)"

        tools_a = ", ".join(ca["skills"]["technical_and_tools"][:4])
        tools_b = ", ".join(cb["skills"]["technical_and_tools"][:4])
        reply = (
            f"Berikut perbandingan utama antara **{ca['title']}** dan **{cb['title']}**:\n\n"
            f"| Aspek | {ca['title']} | {cb['title']} |\n"
            f"| :--- | :--- | :--- |\n"
            f"| **Fokus Utama** | {ca['summary']} | {cb['summary']} |\n"
            f"| **Tools / Stack Inti** | {tools_a} | {tools_b} |\n"
            f"| **Contoh Tugas Harian** | {ca['daily_responsibilities'][0]} | {cb['daily_responsibilities'][0]} |\n\n"
            f"**Tips Memilih:**\n"
            f"- Pilih **{ca['title']}** jika kamu lebih menikmati *{ca['daily_responsibilities'][1].lower()}*\n"
            f"- Pilih **{cb['title']}** jika kamu lebih tertarik pada *{cb['daily_responsibilities'][1].lower()}*\n\n"
            f"Kamu juga bisa klik pemilih karier di sidebar jika ingin melihat roadmap lengkap **{cb['title']}**."
        )
        return reply, "Offline Lokal (Transformer + Knowledge Base)"

    def _generate_followup_reply(
        self,
        question: str,
        active_career_title: str,
        user_profile: str,
        chat_history: list[dict[str, str]] | None,
    ) -> tuple[str, str]:
        retrieved = self.kb.retrieve_faq_and_sections(question, active_career_title)
        career = retrieved.get("career")
        if not career:
            return "Silakan ceritakan minat IT-mu terlebih dahulu agar kita bisa membahas karier yang tepat.", "Offline Lokal"

        system_prompt = (
            "Kamu adalah IT CareerPath Agent yang menjawab pertanyaan lanjutan pengguna mengenai karier IT yang sedang dibahas. "
            "Jawablah dalam Bahasa Indonesia yang jelas, suportif, praktis, dan TERIKAT KETAT pada data Knowledge Base berikut "
            "(jangan berhalusinasi di luar konteks karier IT tersebut)."
        )
        kb_context = {
            "title": career["title"],
            "summary": career["summary"],
            "daily_responsibilities": career["daily_responsibilities"],
            "skills": career["skills"],
            "roadmap": career["roadmap"],
            "official_roadmap_url": career.get("official_roadmap_url", ""),
            "bootcamps": career.get("bootcamps", []),
            "portfolio_projects": career["portfolio_projects"],
            "company_readiness": career.get("company_readiness", {}),
            "learning_resources": career["learning_resources"],
            "relevant_faq": retrieved["top_faqs"],
        }
        user_prompt = (
            f"Profil awal pengguna: \"{user_profile}\"\n"
            f"Karier yang sedang dibahas: {career['title']}\n"
            f"Data Knowledge Base: {json.dumps(kb_context, ensure_ascii=False)}\n"
            f"Pertanyaan lanjutan pengguna: \"{question}\"\n"
            "Berikan jawaban yang langsung menjawab pertanyaan pengguna secara terstruktur (maksimal 220 kata)."
        )
        llm_text = self._call_gemini(system_prompt, user_prompt, chat_history)
        if llm_text:
            return llm_text, "Hybrid (Transformer + Gemini LLM)"

        # Smart local grounded Q&A fallback
        focus = retrieved["focus"]
        faqs = retrieved["top_faqs"]
        lines = [f"Terkait **{career['title']}**:"]

        if focus == "roadmap":
            s1, s2 = career["roadmap"][0], career["roadmap"][1]
            total_dur = "sekitar 4–6 bulan belajar konsisten"
            lines.append(
                f"\nUntuk pemula, disarankan mulai berurutan ({total_dur} hingga siap magang/melamar kerja):\n"
                f"1. **Tahap 1 ({s1['title']}, {s1['duration_estimate']})**: Fokus pada {', '.join(s1['topics'][:3])}. *Target*: {s1['outcome']}\n"
                f"2. **Tahap 2 ({s2['title']}, {s2['duration_estimate']})**: Lanjut ke {', '.join(s2['topics'][:3])}.\n"
                f"Setelah itu baru masuk ke Tahap 3 (*{career['roadmap'][2]['title']}*) dan Tahap 4 (*Persiapan Portfolio & Wawancara*)."
            )
        elif focus == "skills":
            sk = career["skills"]
            lines.append(
                f"\nPrioritas keterampilan untuk **{career['title']}**:\n"
                f"- **Pondasi Wajib**: {', '.join(sk['fundamental'][:3])}\n"
                f"- **Tools & Teknologi Utama**: {', '.join(sk['technical_and_tools'][:5])}\n"
                f"- **Soft Skills Pendukung**: {', '.join(sk['soft_skills'][:3])}"
            )
        elif focus == "portfolio":
            lines.append("\nBerikut urutan proyek portfolio yang paling efektif untuk dilirik rekruter:")
            for p in career["portfolio_projects"]:
                lines.append(f"- **Level {p['level']} ({p['name']})**: {p['description']} (*Stack*: {', '.join(p['tech_stack'])})")
        elif focus == "resources":
            if career.get("official_roadmap_url"):
                lines.append(f"\n**Peta Roadmap Resmi (roadmap.sh):** {career['official_roadmap_url']}")
            if career.get("bootcamps"):
                lines.append("\n**Rekomendasi Bootcamp & Program Pelatihan (Nasional & Internasional):**")
                for bc in career["bootcamps"]:
                    lines.append(f"- **[{bc['scope']}] {bc['name']}** ({bc['format']}): {bc['focus']} | {bc['url']}")
            lines.append("\n**Platform & Akademi Belajar Resmi Lainnya:**")
            for r in career["learning_resources"]:
                scope = r.get("scope", "Resmi")
                lines.append(f"- **[{scope}] {r['name']}** ({r['type']}): {r['url']}")
        elif focus == "company_readiness":
            cr = career.get("company_readiness", {})
            if cr:
                lines.append("\nBerikut hal utama yang perlu disiapkan untuk masuk ke lingkungan perusahaan:")
                lines.append("**1. Alur Kerja Tim di Perusahaan:**")
                for w in cr.get("workplace_culture", [])[:3]:
                    lines.append(f"- {w}")
                lines.append("\n**2. Yang Umumnya Diuji Saat Rekrutmen:**")
                for r in cr.get("recruitment_process", [])[:3]:
                    lines.append(f"- {r}")
                lines.append("\n**3. Checklist Siap Melamar:**")
                for chk in cr.get("readiness_checklist", [])[:3]:
                    lines.append(f"- {chk}")
                if cr.get("research_insights"):
                    ins = cr["research_insights"][0]
                    lines.append(f"\n*Rujukan Riset ({ins['source_name']})*: {ins['finding']}")
        elif focus == "responsibilities":
            lines.append("\nGambaran tugas sehari-hari di industri:")
            for d in career["daily_responsibilities"]:
                lines.append(f"- {d}")
        else:
            lines.append(f"\n{career['summary']}")

        if faqs:
            best_faq = faqs[0]
            lines.append(f"\n**Info Tambahan ({best_faq['question']})**\n{best_faq['answer']}")

        return "\n".join(lines), "Offline Lokal (Transformer + Knowledge Base)"

    def switch_active_career(
        self,
        new_career_title: str,
        state: dict[str, Any],
        chat_history: list[dict[str, str]] | None = None,
    ) -> dict[str, Any]:
        """Switch active career focus (from sidebar or chat) and prepare structured card payload."""
        career = self.kb.get_career(new_career_title)
        if not career:
            return {
                "reply": f"Karier '{new_career_title}' tidak ditemukan dalam basis pengetahuan.",
                "show_career_card": False,
                "career_data": None,
                "prediction": state.get("last_prediction"),
                "mode_used": state.get("last_mode_used", "Offline Lokal"),
            }

        state["active_career"] = career["title"]
        pred_dict = state.get("last_prediction")
        top_k = pred_dict["top_k"] if pred_dict else [{"rank": 1, "title": career["title"], "probability": 1.0, "percentage": 100.0}]
        reason = self._build_local_personal_reason(state.get("combined_profile", ""), top_k, career["title"])
        signals = self.kb.extract_matched_signals(state.get("combined_profile", ""), career["title"])
        state.setdefault("personal_reasons", {})[career["title"]] = reason
        state.setdefault("matched_signals", {})[career["title"]] = signals

        reply = (
            f"Fokus karier sekarang dialihkan ke **{career['title']}**. "
            f"Silakan jelajahi detail skill, roadmap belajar, proyek portfolio, dan persiapan perusahaan pada tab di bawah."
        )
        return {
            "reply": reply,
            "show_career_card": True,
            "career_data": career,
            "personal_reason": reason,
            "matched_signals": signals,
            "prediction": pred_dict,
            "mode_used": state.get("last_mode_used", "Offline Lokal (Transformer + Knowledge Base)"),
        }

    def respond(
        self,
        user_message: str,
        state: dict[str, Any],
        chat_history: list[dict[str, str]] | None = None,
    ) -> dict[str, Any]:
        """Process one user message, update session state in-place, and return structured response."""
        clean_msg = " ".join((user_message or "").strip().split())
        lower_msg = clean_msg.lower()

        wants_reprofile = any(trig in lower_msg for trig in REPROFILE_TRIGGERS)
        if wants_reprofile:
            for trig in REPROFILE_TRIGGERS:
                if lower_msg.startswith(trig):
                    clean_msg = clean_msg[len(trig):].lstrip(" :-,")
                    break
            state["phase"] = "onboarding"
            state["user_profile_parts"] = []
            state["clarification_count"] = 0

        if state.get("phase") == "recommended" and state.get("active_career") and not wants_reprofile:
            active_title: str = state["active_career"]
            pred_dict = state.get("last_prediction") or {}
            top_k = pred_dict.get("top_k", [])

            if any(trig in lower_msg for trig in COMPARISON_TRIGGERS):
                other_title = self.kb.detect_career_mention(clean_msg)
                if (not other_title or other_title == active_title) and len(top_k) > 1:
                    other_title = top_k[1]["title"] if top_k[0]["title"] == active_title else top_k[0]["title"]
                if other_title and other_title != active_title:
                    reply, mode = self._generate_comparison_reply(
                        active_title, other_title, clean_msg, state.get("combined_profile", ""), chat_history
                    )
                    state["last_mode_used"] = mode
                    return {
                        "reply": reply,
                        "show_career_card": False,
                        "career_data": None,
                        "prediction": pred_dict,
                        "mode_used": mode,
                    }

            if any(trig in lower_msg for trig in SWITCH_TRIGGERS):
                target_title = self.kb.detect_career_mention(clean_msg)
                if not target_title and len(top_k) >= 2 and any(k in lower_msg for k in ["kedua", "ke-2", "nomor 2", "pilihan 2"]):
                    target_title = top_k[1]["title"]
                elif not target_title and len(top_k) >= 3 and any(k in lower_msg for k in ["ketiga", "ke-3", "nomor 3", "pilihan 3"]):
                    target_title = top_k[2]["title"]
                if target_title:
                    return self.switch_active_career(target_title, state, chat_history)

            mentioned_career = self.kb.detect_career_mention(clean_msg)
            qa_target = mentioned_career or active_title
            reply, mode = self._generate_followup_reply(
                clean_msg, qa_target, state.get("combined_profile", ""), chat_history
            )
            state["last_mode_used"] = mode
            return {
                "reply": reply,
                "show_career_card": False,
                "career_data": None,
                "prediction": pred_dict,
                "mode_used": mode,
            }

        # Fast-path pure greetings on onboarding without waiting for Transformer load
        if not state.get("user_profile_parts"):
            norm_first = normalize_user_text(clean_msg)
            first_tokens = norm_first.split()
            if (
                not clean_msg
                or (
                    len(first_tokens) <= 10
                    and self.kb.count_it_domain_signals(clean_msg) == 0
                    and any(
                        g in first_tokens[:3]
                        for g in ("halo", "hai", "hi", "hello", "selamat", "assalamualaikum", "permisi", "tes", "test", "ping")
                    )
                )
            ):
                reply, mode = self._generate_out_of_scope_reply(clean_msg, chat_history)
                state["last_mode_used"] = mode
                return {
                    "reply": reply,
                    "show_career_card": False,
                    "career_data": None,
                    "prediction": None,
                    "mode_used": mode,
                }

        candidate_parts = list(state.get("user_profile_parts", [])) + ([clean_msg] if clean_msg else [])
        combined_candidate = ". ".join(candidate_parts)
        pred = self.classifier.predict(combined_candidate, top_n=3)

        if pred.status == "out_of_scope" and not state.get("user_profile_parts"):
            reply, mode = self._generate_out_of_scope_reply(clean_msg, chat_history)
            state["last_mode_used"] = mode
            return {
                "reply": reply,
                "show_career_card": False,
                "career_data": None,
                "prediction": None,
                "mode_used": mode,
            }

        # Save valid user description piece into session profile
        if clean_msg:
            state.setdefault("user_profile_parts", []).append(clean_msg)
            state["combined_profile"] = ". ".join(state["user_profile_parts"])

        needs_guided_followup = (
            len(state.get("user_profile_parts", [])) == 1
            and state.get("clarification_count", 0) == 0
            and len(clean_msg.split()) < 10
            and pred.it_signal_count <= 2
        )

        if (pred.status == "ambiguous" or needs_guided_followup) and state.get("clarification_count", 0) < 2:
            state["phase"] = "awaiting_clarification"
            state["clarification_count"] = int(state.get("clarification_count", 0)) + 1
            state["last_prediction"] = pred.to_dict()
            reply, mode = self._generate_clarification_reply(state["combined_profile"], pred, chat_history)
            state["last_mode_used"] = mode
            return {
                "reply": reply,
                "show_career_card": False,
                "career_data": None,
                "prediction": pred.to_dict(),
                "mode_used": mode,
            }

        # Confident recommendation (or max clarification turns reached)
        top1_title = pred.top_k[0]["title"]
        career = self.kb.get_career(top1_title)
        signals = self.kb.extract_matched_signals(state["combined_profile"], top1_title)
        personal_reason, reply, mode = self._generate_recommendation_message(
            state["combined_profile"], pred, top1_title, chat_history
        )

        state["phase"] = "recommended"
        state["active_career"] = top1_title
        state["last_prediction"] = pred.to_dict()
        state.setdefault("personal_reasons", {})[top1_title] = personal_reason
        state.setdefault("matched_signals", {})[top1_title] = signals
        state["last_mode_used"] = mode

        return {
            "reply": reply,
            "show_career_card": True,
            "career_data": career,
            "personal_reason": personal_reason,
            "matched_signals": signals,
            "prediction": pred.to_dict(),
            "mode_used": mode,
        }
