"""
Knowledge Base loader, signal extractor, local Q&A retriever, and Markdown exporter
for IT CareerPath Agent.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_KB_PATH = ROOT_DIR / "data" / "career_knowledge_base.json"

# Common Indonesian/English IT typo normalization map for robust signal matching
TYPO_NORMALIZATION: dict[str, str] = {
    "mendesaign": "desain",
    "desaign": "desain",
    "tampialn": "tampilan",
    "websit": "website",
    "webiste": "website",
    "maslaah": "masalah",
    "javscript": "javascript",
    "javascritp": "javascript",
    "frontned": "frontend",
    "fronend": "frontend",
    "bckend": "backend",
    "backned": "backend",
    "backnd": "backend",
    "fulstack": "fullstack",
    "fullstak": "fullstack",
    "devloper": "developer",
    "wirframe": "wireframe",
    "mokup": "mockup",
    "penguna": "pengguna",
    "pengalamn": "pengalaman",
    "usabilty": "usability",
    "uiux": "ui/ux",
    "andorid": "android",
    "moblie": "mobile",
    "fluttr": "flutter",
    "aplkasi": "aplikasi",
    "apliksi": "aplikasi",
    "playstor": "play store",
    "exel": "excel",
    "dasboard": "dashboard",
    "dasbord": "dashboard",
    "tablau": "tableau",
    "visualisai": "visualisasi",
    "laporn": "laporan",
    "bisns": "bisnis",
    "penjulan": "penjualan",
    "pyton": "python",
    "pythorch": "pytorch",
    "statstika": "statistika",
    "statistka": "statistika",
    "lerning": "learning",
    "scince": "science",
    "scientst": "scientist",
    "predksi": "prediksi",
    "jupytr": "jupyter",
    "tranformer": "transformer",
    "kecerdasn": "kecerdasan",
    "datbase": "database",
    "databse": "database",
    "pipelin": "pipeline",
    "airflw": "airflow",
    "enginer": "engineer",
    "arsitektr": "arsitektur",
    "postmn": "postman",
    "playwrite": "playwright",
    "selenum": "selenium",
    "cypres": "cypress",
    "jirra": "jira",
    "softwere": "software",
    "softwar": "software",
    "testr": "tester",
    "muttu": "mutu",
    "cyberscurity": "cybersecurity",
    "wireshrk": "wireshark",
    "burpsuit": "burp suite",
    "keamanaan": "keamanan",
    "keamananan": "keamanan",
    "haking": "hacking",
    "pentsting": "pentesting",
    "seragan": "serangan",
    "jaringn": "jaringan",
    "dokcer": "docker",
    "doker": "docker",
    "kubernets": "kubernetes",
    "teraform": "terraform",
    "grafna": "grafana",
    "linx": "linux",
    "servr": "server",
    "githb": "github",
    "tailwnd": "tailwind",
}

GENERAL_IT_TERMS: set[str] = {
    "coding", "ngoding", "kode", "program", "programming", "programmer", "software",
    "aplikasi", "website", "web", "sistem", "teknologi", "informatika", "developer",
    "data", "database", "sql", "python", "java", "javascript", "html", "css", "react",
    "desain", "ui", "ux", "figma", "mobile", "android", "ios", "flutter", "kotlin",
    "server", "api", "backend", "frontend", "fullstack", "cloud", "docker", "linux",
    "jaringan", "network", "security", "keamanan", "siber", "cyber", "hacker", "bug",
    "testing", "tester", "qa", "ai", "machine learning", "nlp", "algoritma", "logika",
    "dashboard", "excel", "tableau", "statistik", "statistika",
}


def normalize_user_text(text: str) -> str:
    """Lowercase and normalize common typos for reliable keyword matching."""
    lowered = text.lower()
    tokens = re.findall(r"[a-z0-9+#./-]+", lowered)
    normalized_tokens = [TYPO_NORMALIZATION.get(tok, tok) for tok in tokens]
    return " ".join(normalized_tokens)


class CareerKnowledgeBase:
    """Structured access to the 12-career Indonesian Knowledge Base."""

    def __init__(self, kb_path: Path | str = DEFAULT_KB_PATH) -> None:
        self.kb_path = Path(kb_path)
        raw = json.loads(self.kb_path.read_text(encoding="utf-8"))
        self.version: str = raw.get("version", "1.0")
        self.careers: list[dict[str, Any]] = raw["careers"]
        self._by_title: dict[str, dict[str, Any]] = {c["title"]: c for c in self.careers}
        self._by_id: dict[str, dict[str, Any]] = {c["id"]: c for c in self.careers}
        self._by_lower_title: dict[str, dict[str, Any]] = {c["title"].lower(): c for c in self.careers}

    def get_all_titles(self) -> list[str]:
        return [c["title"] for c in self.careers]

    def get_career(self, title_or_id: str) -> dict[str, Any] | None:
        if not title_or_id:
            return None
        if title_or_id in self._by_title:
            return self._by_title[title_or_id]
        if title_or_id in self._by_id:
            return self._by_id[title_or_id]
        return self._by_lower_title.get(title_or_id.strip().lower())

    def detect_career_mention(self, text: str) -> str | None:
        """Detect if a user explicitly mentions one of the 12 career titles or common aliases."""
        norm = normalize_user_text(text)
        aliases: list[tuple[str, str]] = [
            ("full stack", "Full-Stack Web Developer"),
            ("fullstack", "Full-Stack Web Developer"),
            ("full-stack", "Full-Stack Web Developer"),
            ("frontend", "Frontend Developer"),
            ("front end", "Frontend Developer"),
            ("backend", "Backend Developer"),
            ("back end", "Backend Developer"),
            ("ui/ux", "UI/UX Designer"),
            ("ui ux", "UI/UX Designer"),
            ("mobile app", "Mobile App Developer"),
            ("mobile developer", "Mobile App Developer"),
            ("data analyst", "Data Analyst / Business Intelligence"),
            ("business intelligence", "Data Analyst / Business Intelligence"),
            ("data scientist", "Data Scientist"),
            ("ai / machine learning", "AI / Machine Learning Engineer"),
            ("ai engineer", "AI / Machine Learning Engineer"),
            ("machine learning engineer", "AI / Machine Learning Engineer"),
            ("ml engineer", "AI / Machine Learning Engineer"),
            ("data engineer", "Database / Data Engineer"),
            ("database", "Database / Data Engineer"),
            ("quality assurance", "Software Quality Assurance (QA) & Tester"),
            ("qa", "Software Quality Assurance (QA) & Tester"),
            ("software tester", "Software Quality Assurance (QA) & Tester"),
            ("cybersecurity", "Cybersecurity Analyst"),
            ("cyber security", "Cybersecurity Analyst"),
            ("keamanan siber", "Cybersecurity Analyst"),
            ("devops", "DevOps / Cloud Engineer"),
            ("cloud engineer", "DevOps / Cloud Engineer"),
        ]
        for career in self.careers:
            if career["title"].lower() in norm:
                return career["title"]
        padded = f" {norm} "
        for alias, canonical in aliases:
            if f" {alias} " in padded:
                return canonical
        return None

    def extract_matched_signals(self, user_text: str, career_title: str) -> list[str]:
        """Return matched interest/technology keywords connecting user_text to career_title."""
        career = self.get_career(career_title)
        if not career:
            return []
        norm = normalize_user_text(user_text)
        padded = f" {norm} "
        matched: list[str] = []

        candidates = list(career.get("match_keywords", []))
        for tool_line in career.get("skills", {}).get("technical_and_tools", []):
            for token in re.findall(r"[A-Za-z0-9+#./-]+", tool_line):
                if len(token) >= 3 and token.lower() not in {"dan", "atau", "untuk", "dasar"}:
                    candidates.append(token.lower())

        seen: set[str] = set()
        for kw in candidates:
            kw_clean = kw.strip().lower()
            if not kw_clean or kw_clean in seen:
                continue
            if " " in kw_clean:
                is_hit = kw_clean in norm
            else:
                is_hit = f" {kw_clean} " in padded
            if is_hit:
                seen.add(kw_clean)
                matched.append(kw.strip())
        return matched[:8]

    def count_it_domain_signals(self, user_text: str) -> int:
        """Count how many IT domain keywords or career signals appear in user_text."""
        norm = normalize_user_text(user_text)
        padded = f" {norm} "
        hits: set[str] = set()
        for term in GENERAL_IT_TERMS:
            if (" " in term and term in norm) or (f" {term} " in padded):
                hits.add(term)
        for career in self.careers:
            for kw in career.get("match_keywords", []):
                kw_l = kw.lower()
                if (" " in kw_l and kw_l in norm) or (f" {kw_l} " in padded):
                    hits.add(kw_l)
        return len(hits)

    def retrieve_faq_and_sections(self, question: str, career_title: str) -> dict[str, Any]:
        """Retrieve relevant KB sections and best matching FAQ items for follow-up Q&A."""
        career = self.get_career(career_title)
        if not career:
            return {}
        q_norm = normalize_user_text(question)
        q_words = set(q_norm.split())

        # Score FAQ entries by lexical overlap
        scored_faqs: list[tuple[int, dict[str, str]]] = []
        for item in career.get("faq", []):
            faq_words = set(normalize_user_text(item["question"] + " " + item["answer"]).split())
            overlap = len(q_words & faq_words)
            scored_faqs.append((overlap, item))
        scored_faqs.sort(key=lambda x: x[0], reverse=True)
        top_faqs = [f for score, f in scored_faqs[:2] if score > 0] or career.get("faq", [])[:2]

        # Detect topic focus of the follow-up question (specific intents before general 'belajar')
        focus = "general"
        if any(w in q_norm for w in ["perusahaan", "industri", "wawancara", "interview", "rekrutmen", "melamar", "lamar", "tes masuk", "budaya kerja", "siap kerja"]):
            focus = "company_readiness"
        elif any(w in q_norm for w in ["sumber", "referensi", "platform", "akademi", "kursus", "sertifikasi", "link", "dokumentasi", "dicoding", "coursera", "ibm", "aws", "cisco", "bootcamp", "pelatihan", "beasiswa", "hacktiv8", "binar", "purwadhika", "roadmap.sh"]):
            focus = "resources"
        elif any(w in q_norm for w in ["proyek", "project", "portfolio", "portofolio", "latihan", "magang", "capstone"]):
            focus = "portfolio"
        elif any(w in q_norm for w in ["skill", "keterampilan", "tools", "teknologi", "bahasa", "stack", "kuasai"]):
            focus = "skills"
        elif any(w in q_norm for w in ["roadmap", "tahap", "urutan", "mulai", "belajar", "berapa lama", "langkah", "pemula"]):
            focus = "roadmap"
        elif any(w in q_norm for w in ["tugas", "kerjaan", "sehari", "tanggung jawab", "ngapain"]):
            focus = "responsibilities"

        return {
            "career": career,
            "focus": focus,
            "top_faqs": top_faqs,
        }

    def export_career_markdown(
        self,
        career_title: str,
        user_profile: str = "",
        top_recommendations: list[dict[str, Any]] | None = None,
        personal_reason: str = "",
    ) -> str:
        """Export a complete, cleanly formatted Markdown study plan for the user."""
        career = self.get_career(career_title)
        if not career:
            return f"# Karier tidak ditemukan: {career_title}\n"

        lines: list[str] = [
            f"# Roadmap & Panduan Karier IT: {career['title']}",
            f"*Referensi O*NET: {career['onet_reference']}*",
            "",
        ]
        if user_profile:
            lines.extend([
                "## Profil Minat & Kemampuan Pengguna",
                f"> {user_profile}",
                "",
            ])
        if top_recommendations:
            lines.append("## Top-3 Rekomendasi Karier IT")
            for idx, rec in enumerate(top_recommendations, start=1):
                lines.append(f"{idx}. **{rec['title']}** — Skor Kecocokan: `{rec['percentage']:.1f}%`")
            lines.append("")
        if personal_reason:
            lines.extend([
                "## Alasan Rekomendasi",
                personal_reason,
                "",
            ])

        lines.extend([
            "## Ringkasan Peran",
            career["summary"],
            "",
            "### Tanggung Jawab Sehari-hari",
        ])
        for item in career["daily_responsibilities"]:
            lines.append(f"- {item}")

        skills = career["skills"]
        lines.extend([
            "",
            "## Keterampilan & Teknologi yang Perlu Dikuasai",
            "### 1. Fundamental",
        ])
        for s in skills["fundamental"]:
            lines.append(f"- {s}")
        lines.append("\n### 2. Keterampilan Teknis & Tools")
        for s in skills["technical_and_tools"]:
            lines.append(f"- {s}")
        lines.append("\n### 3. Soft Skills")
        for s in skills["soft_skills"]:
            lines.append(f"- {s}")

        lines.extend(["", "## Roadmap Belajar Bertahap (Fundamental hingga Siap Kerja)"])
        if career.get("official_roadmap_url"):
            lines.append(f"*Peta Roadmap Resmi Interaktif: [{career['official_roadmap_url']}]({career['official_roadmap_url']})*")
        for stage in career["roadmap"]:
            lines.append(f"\n### Tahap {stage['stage']}: {stage['title']} ({stage['duration_estimate']})")
            for topic in stage["topics"]:
                lines.append(f"- {topic}")
            lines.append(f"- **Target Capaian**: {stage['outcome']}")

        lines.extend(["", "## Rekomendasi Proyek & Portfolio"])
        for proj in career["portfolio_projects"]:
            lines.append(f"\n### Level {proj['level']}: {proj['name']}")
            lines.append(proj["description"])
            lines.append(f"- **Tech Stack**: {', '.join(proj['tech_stack'])}")
            for feat in proj["key_features"]:
                lines.append(f"  - {feat}")

        cr = career.get("company_readiness")
        if cr:
            lines.extend(["", "## Persiapan Masuk Perusahaan (Berbasis Riset)"])
            lines.append("### Alur Kerja & Budaya Tim Perusahaan")
            for w in cr.get("workplace_culture", []):
                lines.append(f"- {w}")
            lines.append("\n### Fokus Tes & Wawancara Rekrutmen")
            for r in cr.get("recruitment_process", []):
                lines.append(f"- {r}")
            lines.append("\n### Checklist Siap Melamar")
            for chk in cr.get("readiness_checklist", []):
                lines.append(f"- [ ] {chk}")
            lines.append("\n### Landasan Riset Industri")
            for ins in cr.get("research_insights", []):
                lines.append(f"- [{ins['source_name']}]({ins['url']}): {ins['finding']}")

        if career.get("bootcamps"):
            lines.extend(["", "## Rekomendasi Bootcamp & Program Pelatihan"])
            for bc in career["bootcamps"]:
                lines.append(f"- [{bc['scope']}] [{bc['name']}]({bc['url']}) ({bc['format']}): {bc['focus']}")

        lines.extend(["", "## Sumber Belajar Rujukan (Nasional & Internasional)"])
        for res in career["learning_resources"]:
            scope = res.get("scope", "Umum")
            lines.append(f"- [{scope}] [{res['name']}]({res['url']}) ({res['type']})")

        return "\n".join(lines) + "\n"
