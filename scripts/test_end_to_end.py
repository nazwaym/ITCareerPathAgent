"""
End-to-end integration test suite for IT CareerPath Agent (Fase 3 & Fase 4).
Verifies classifier guardrails, multi-turn agentic flows (clarification, recommendation,
comparison, career switch, follow-up Q&A), and Markdown roadmap export.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.agent import ITCareerPathAgent, create_initial_state
from src.classifier import CareerClassifier
from src.knowledge_base import CareerKnowledgeBase


def main() -> None:
    kb = CareerKnowledgeBase()
    clf = CareerClassifier(kb=kb)
    # Force local mode first to verify deterministic offline reliability
    agent = ITCareerPathAgent(classifier=clf, kb=kb, gemini_api_key="")

    print(f"Loaded model: {clf.model_name} (threshold={clf.threshold})")

    # 1. Greeting / Out-of-scope guardrail
    state = create_initial_state()
    r_greet = agent.respond("Halo selamat pagi!", state)
    assert not r_greet["show_career_card"], "Greeting should not trigger career card"
    assert state["phase"] == "onboarding"
    print("[PASS] 1. Greeting guardrail handled cleanly.")

    r_oos = agent.respond("Saya suka memasak kue dan berkebun bunga di rumah.", state)
    assert not r_oos["show_career_card"], "Non-IT hobby should not trigger career card"
    assert state["phase"] == "onboarding"
    print("[PASS] 2. Out-of-scope non-IT guardrail handled cleanly.")

    # 2. Ambiguous input -> Agentic Clarification -> Confident Recommendation
    state2 = create_initial_state()
    r_amb = agent.respond("tertarik IT tapi masih bingung mau fokus ke mana", state2)
    assert state2["phase"] == "awaiting_clarification", f"Expected awaiting_clarification, got {state2['phase']}"
    assert not r_amb["show_career_card"]
    print("[PASS] 3. Ambiguous input triggered proactive agentic clarification.")

    r_resolved = agent.respond("Saya suka menganalisis angka penjualan pakai SQL, Excel, dan bikin dashboard Tableau.", state2)
    assert state2["phase"] == "recommended"
    assert r_resolved["show_career_card"]
    assert state2["active_career"] == "Data Analyst / Business Intelligence", f"Got {state2['active_career']}"
    print(f"[PASS] 4. Clarification answer resolved to: {state2['active_career']}")

    # 3. Exact PRD prompt + old notebook failure prompt
    state3 = create_initial_state()
    prd_prompt = "Saya suka membuat tampilan website, tertarik dengan desain UI/UX, dan senang menggunakan HTML, CSS, serta JavaScript."
    r_prd = agent.respond(prd_prompt, state3)
    assert r_prd["show_career_card"]
    assert state3["active_career"] in ("Frontend Developer", "UI/UX Designer"), f"Unexpected: {state3['active_career']}"
    print(f"[PASS] 5. PRD prompt classified to: {state3['active_career']} (Top-3: {[x['title'] for x in r_prd['prediction']['top_k']]})")

    # 4. Follow-up comparison Q&A
    r_cmp = agent.respond("Apa bedanya karier ini dengan rekomendasi peringkat kedua?", state3)
    assert not r_cmp["show_career_card"]
    assert "|" in r_cmp["reply"] or "Fokus" in r_cmp["reply"]
    print("[PASS] 6. Multi-turn career comparison Q&A succeeded.")

    # 5. Follow-up learning roadmap & portfolio Q&A
    r_road = agent.respond("Kalau pemula mulai belajar dari tahap mana dulu?", state3)
    assert "Tahap 1" in r_road["reply"]
    print("[PASS] 7. Multi-turn roadmap follow-up Q&A succeeded.")

    # 6. Career switch & Markdown export
    r_sw = agent.respond("Ganti ke Backend Developer", state3)
    assert r_sw["show_career_card"]
    assert state3["active_career"] == "Backend Developer"
    md = kb.export_career_markdown(
        career_title=state3["active_career"],
        user_profile=state3["combined_profile"],
        top_recommendations=state3["last_prediction"]["top_k"],
        personal_reason=r_sw["personal_reason"],
    )
    assert "## Roadmap Belajar Bertahap" in md and "## Rekomendasi Proyek & Portfolio" in md
    print(f"[PASS] 8. Career switch & Markdown export succeeded ({len(md)} chars).")

    # 7. Old notebook Cell 22 typo case
    pred_old = clf.predict("frontend, mendesaign web. frontend. react. maslaah website")
    assert pred_old.top_k[0]["title"] == "Frontend Developer", f"Got {pred_old.top_k}"
    print(f"[PASS] 9. Old notebook typo case -> {pred_old.top_k[0]['title']} ({pred_old.top_k[0]['percentage']:.1f}%), latency={pred_old.latency_ms:.1f}ms")

    print("\nALL END-TO-END TESTS PASSED!")


if __name__ == "__main__":
    main()
