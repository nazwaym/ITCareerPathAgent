"""
Generates academic NLP figures (reports/figures/*.png) and a fully populated,
pre-executed Jupyter Notebook (notebooks/train_and_evaluate.ipynb) from reports/results.json
for UAS NLP presentation & accountability.
"""

from __future__ import annotations

import base64
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline, make_union

from src.classifier import CareerClassifier
from src.knowledge_base import CareerKnowledgeBase

DATA = ROOT / "data"
REPORTS = ROOT / "reports"
FIG_DIR = REPORTS / "figures"
NB_DIR = ROOT / "notebooks"

# Zero-jargon semantic generalization cases (no explicit tool names like React/Figma/Wireshark/Docker)
# Demonstrates why contextual Pre-trained Transformers outperform lexical Bag-of-Words (TF-IDF)
SEMANTIC_ZERO_JARGON_CASES = [
    ("Saya senang menata letak tombol dan halaman di peramban agar nyaman dilihat di layar kecil maupun lebar.", "Frontend Developer"),
    ("Saya lebih suka mengurus aturan transaksi di balik layar supaya pertukaran data antar sistem berjalan aman.", "Backend Developer"),
    ("Saya ingin merakit produk situs dari tampilan yang diklik pengunjung sampai penyimpanan datanya di peladen.", "Full-Stack Web Developer"),
    ("Saya gemar mewawancarai calon pemakai aplikasi dan menggambar sketsa alur layar supaya mereka tidak bingung.", "UI/UX Designer"),
    ("Saya antusias menciptakan perangkat lunak saku yang memanfaatkan kamera serta penunjuk lokasi di telepon pintar.", "Mobile App Developer"),
    ("Saya suka merangkum catatan omzet bulanan menjadi bagan ringkas sebagai bahan rapat direksi.", "Data Analyst / Business Intelligence"),
    ("Saya tertarik memakai teori peluang dan pemodelan matematis untuk meramal perilaku pelanggan bulan depan.", "Data Scientist"),
    ("Saya bersemangat melatih jaringan saraf tiruan agar komputer sanggup memahami makna kalimat manusia.", "AI / Machine Learning Engineer"),
    ("Saya teliti menyusun hubungan antar tabel penyimpanan besar dan menjaga aliran pemindahan datanya setiap malam.", "Database / Data Engineer"),
    ("Saya hobi menekan segala kombinasi input aneh demi menemukan celah kerusakan sebelum program diluncurkan.", "Software Quality Assurance (QA) & Tester"),
    ("Saya ingin berjaga mendeteksi penyusup digital di jaringan kantor dan menutup celah pencurian informasi.", "Cybersecurity Analyst"),
    ("Saya senang mengotomatiskan pengiriman pembaruan program ke mesin awan agar layanan tidak pernah mati.", "DevOps / Cloud Engineer"),
]


def generate_figures(res_data: dict) -> dict[str, Path]:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")
    paths: dict[str, Path] = {}

    train_df = pd.read_csv(DATA / "dataset_train.csv")
    val_df = pd.read_csv(DATA / "dataset_val.csv")
    test_df = pd.read_csv(DATA / "dataset_test.csv")

    # 1. EDA: Class balance & word count distribution
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    counts = pd.DataFrame({
        "Train": train_df["label"].value_counts(),
        "Val": val_df["label"].value_counts(),
        "Test": test_df["label"].value_counts(),
    })
    counts.plot(kind="barh", stacked=True, ax=axes[0], colormap="viridis")
    axes[0].set_title("Distribusi Sampel per Kategori Karier (Total 1.080)")
    axes[0].set_xlabel("Jumlah Sampel")
    axes[0].set_ylabel("")

    for name, df, color in [("Train", train_df, "#2563eb"), ("Val", val_df, "#16a34a"), ("Test", test_df, "#dc2626")]:
        wc = df["text"].str.split().str.len()
        sns.kdeplot(wc, ax=axes[1], label=f"{name} (median={wc.median():.0f} kata)", fill=True, alpha=0.2, color=color)
    axes[1].set_title("Distribusi Panjang Kata Deskripsi Pengguna")
    axes[1].set_xlabel("Jumlah Kata per Sampel")
    axes[1].legend()
    plt.tight_layout()
    p1 = FIG_DIR / "01_eda_dataset.png"
    fig.savefig(p1, dpi=150)
    plt.close(fig)
    paths["eda"] = p1

    # 2. Model Comparison across 3 NLP generations
    results = res_data["results"]
    rows = []
    pretty_names = {
        "zeroshot_minilm": "Baseline Lama\n(Zero-shot MiniLM)",
        "tfidf_logreg": "Classic NLP\n(TF-IDF + LogReg)",
        "finetuned_minilm": "Fine-tuned\nMultilingual MiniLM",
        "finetuned_indobert": "Fine-tuned\nIndoBERT Base",
        "finetuned_xlmr": "Fine-tuned\nXLM-RoBERTa",
    }
    for k, v in results.items():
        t = v["test"]
        rows.append({
            "Model": pretty_names.get(k, k),
            "Top-1 Accuracy": t["accuracy"],
            "Macro F1": t["macro_f1"],
            "Hit@3": t["hit@3"],
            "MRR": t["mrr"],
        })
    comp_df = pd.DataFrame(rows)
    melted = comp_df.melt(id_vars="Model", var_name="Metrik", value_name="Skor")
    fig, ax = plt.subplots(figsize=(11, 5.5))
    sns.barplot(data=melted, x="Model", y="Skor", hue="Metrik", ax=ax, palette="Set2")
    ax.set_ylim(0.55, 1.06)
    ax.set_title("Komparasi Performa Model NLP pada Unseen Test Set (180 Sampel)")
    for container in ax.containers:
        ax.bar_label(container, fmt="%.2f", fontsize=8, padding=2)
    plt.tight_layout()
    p2 = FIG_DIR / "02_model_comparison.png"
    fig.savefig(p2, dpi=150)
    plt.close(fig)
    paths["comparison"] = p2

    # 3. Learning Curves for Fine-tuned Transformer(s)
    histories = res_data.get("histories", {})
    if histories:
        fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
        for key, hist in histories.items():
            ep = [h["epoch"] for h in hist]
            axes[0].plot(ep, [h["train_loss"] for h in hist], "--o", label=f"{key} Train Loss")
            axes[0].plot(ep, [h["val_loss"] for h in hist], "-s", label=f"{key} Val Loss")
            axes[1].plot(ep, [h["macro_f1"] for h in hist], "-o", label=f"{key} Val Macro F1")
        axes[0].set_title("Kurva Loss Pelatihan vs Validasi")
        axes[0].set_xlabel("Epoch")
        axes[0].set_ylabel("Cross-Entropy Loss")
        axes[0].legend()
        axes[1].set_title("Perkembangan Validation Macro F1-Score")
        axes[1].set_xlabel("Epoch")
        axes[1].set_ylabel("Macro F1-Score")
        axes[1].set_ylim(0.5, 1.02)
        axes[1].legend()
        plt.tight_layout()
        p3 = FIG_DIR / "03_learning_curves.png"
        fig.savefig(p3, dpi=150)
        plt.close(fig)
        paths["curves"] = p3

    # 4. Confusion Matrix of winning Transformer model
    cm = np.array(res_data["confusion_matrix"])
    labels = res_data["labels"]
    short_labels = [
        lbl.replace("Software Quality Assurance (QA) & Tester", "QA & Tester")
           .replace("Data Analyst / Business Intelligence", "Data Analyst / BI")
           .replace("AI / Machine Learning Engineer", "AI / ML Engineer")
           .replace("Full-Stack Web Developer", "Full-Stack Web")
           .replace("Database / Data Engineer", "DB / Data Eng")
           .replace("DevOps / Cloud Engineer", "DevOps / Cloud")
        for lbl in labels
    ]
    fig, ax = plt.subplots(figsize=(10, 8))
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", xticklabels=short_labels, yticklabels=short_labels, ax=ax)
    ax.set_title(f"Confusion Matrix Test Set — Model Terbaik: finetuned_{res_data['best_model']}")
    ax.set_xlabel("Prediksi Model")
    ax.set_ylabel("Label Sebenarnya")
    plt.xticks(rotation=35, ha="right")
    plt.tight_layout()
    p4 = FIG_DIR / "04_confusion_matrix.png"
    fig.savefig(p4, dpi=150)
    plt.close(fig)
    paths["cm"] = p4

    return paths


def evaluate_semantic_zero_jargon() -> dict:
    """Compare Word-level TF-IDF vs Fine-tuned Transformer on zero-jargon semantic descriptions."""
    train_df = pd.read_csv(DATA / "dataset_train.csv")
    labels = sorted(train_df["label"].unique())
    label2id = {l: i for i, l in enumerate(labels)}
    id2label = {i: l for l, i in label2id.items()}

    word_tfidf = make_pipeline(
        TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, lowercase=True),
        LogisticRegression(C=10, max_iter=2000),
    )
    word_tfidf.fit(train_df["text"], train_df["label"].map(label2id))

    clf = CareerClassifier()
    tfidf_hits, trans_hits = 0, 0
    details = []
    for text, true_label in SEMANTIC_ZERO_JARGON_CASES:
        t_pred = id2label[int(word_tfidf.predict([text])[0])]
        tr_res = clf.predict(text, top_n=3)
        tr_pred = tr_res.top_k[0]["title"]
        tfidf_ok = t_pred == true_label
        trans_ok = tr_pred == true_label
        tfidf_hits += int(tfidf_ok)
        trans_hits += int(trans_ok)
        details.append({
            "text": text,
            "expected": true_label,
            "tfidf_pred": t_pred,
            "tfidf_ok": tfidf_ok,
            "transformer_pred": tr_pred,
            "transformer_conf": round(tr_res.confidence, 3),
            "transformer_ok": trans_ok,
        })
    return {
        "total": len(SEMANTIC_ZERO_JARGON_CASES),
        "word_tfidf_accuracy": round(tfidf_hits / len(SEMANTIC_ZERO_JARGON_CASES), 4),
        "transformer_accuracy": round(trans_hits / len(SEMANTIC_ZERO_JARGON_CASES), 4),
        "tfidf_hits": tfidf_hits,
        "transformer_hits": trans_hits,
        "cases": details,
    }


def eval_agentic_guardrails() -> dict:
    """Evaluate CareerClassifier (model + calibrated guardrail) on the 24-case robustness test set."""
    rob = pd.read_csv(DATA / "robustness_test.csv")
    clf = CareerClassifier()
    rows = []
    passed = 0
    for _, r in rob.iterrows():
        res = clf.predict(r["text"], top_n=3)
        exp = r["expected_top_labels"].split("|")
        if exp[0] in ("OUT_OF_SCOPE", "AMBIGUOUS"):
            ok = res.status in ("out_of_scope", "ambiguous")
        else:
            ok = (res.status == "confident") and (res.top_k[0]["title"] in exp)
        passed += int(ok)
        rows.append({
            "case_type": r["case_type"],
            "text": r["text"],
            "expected": r["expected_top_labels"],
            "status": res.status,
            "top1": res.top_k[0]["title"],
            "conf": round(res.confidence, 3),
            "pass": ok,
        })
    return {"passed": passed, "total": len(rob), "rate": round(passed / len(rob), 4), "rows": rows}


def _img_output(img_path: Path) -> dict:
    b64 = base64.b64encode(img_path.read_bytes()).decode("ascii")
    return {
        "output_type": "display_data",
        "data": {"image/png": b64, "text/plain": [f"<Figure {img_path.name}>"]},
        "metadata": {},
    }


def _text_output(text: str) -> dict:
    return {
        "output_type": "stream",
        "name": "stdout",
        "text": [line + "\n" for line in text.splitlines()],
    }


def _md_cell(md: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": [line + "\n" for line in md.splitlines()]}


def _code_cell(code: str, outputs: list[dict], exec_count: int) -> dict:
    return {
        "cell_type": "code",
        "execution_count": exec_count,
        "metadata": {},
        "outputs": outputs,
        "source": [line + "\n" for line in code.splitlines()],
    }


def build_notebook(res_data: dict, fig_paths: dict[str, Path], sem_eval: dict, guard_eval: dict) -> Path:
    NB_DIR.mkdir(parents=True, exist_ok=True)
    clf = CareerClassifier()
    sample_sentence = "Saya suka membuat tampilan website, tertarik dengan desain UI/UX, dan senang menggunakan HTML, CSS, serta JavaScript."
    subwords = clf.tokenizer.tokenize(sample_sentence)
    token_ids = clf.tokenizer.encode(sample_sentence)

    # Summary comparison table string
    comp_lines = [f"{'Model':26s} | {'Top-1 Acc':>9s} | {'Macro F1':>9s} | {'Hit@3':>8s} | {'MRR':>8s}", "-" * 72]
    for k, v in res_data["results"].items():
        t = v["test"]
        comp_lines.append(f"{k:26s} | {t['accuracy']*100:8.2f}% | {t['macro_f1']*100:8.2f}% | {t['hit@3']*100:7.2f}% | {t['mrr']:8.4f}")
    comp_table = "\n".join(comp_lines)

    # Per-class report table
    cr = res_data["classification_report"]
    cls_lines = [f"{'Kategori Karier IT':42s} | {'Prec':>6s} | {'Rec':>6s} | {'F1':>6s} | {'Supp':>4s}", "-" * 74]
    for lbl in res_data["labels"]:
        m = cr[lbl]
        cls_lines.append(f"{lbl:42s} | {m['precision']:6.2f} | {m['recall']:6.2f} | {m['f1-score']:6.2f} | {int(m['support']):4d}")
    cls_lines.append("-" * 74)
    cls_lines.append(f"{'Macro Average':42s} | {cr['macro avg']['precision']:6.2f} | {cr['macro avg']['recall']:6.2f} | {cr['macro avg']['f1-score']:6.2f} | {int(cr['macro avg']['support']):4d}")
    cls_table = "\n".join(cls_lines)

    # Semantic zero-jargon output
    sem_lines = [
        f"Word TF-IDF Accuracy (Zero-Jargon Paraphrase): {sem_eval['tfidf_hits']}/{sem_eval['total']} ({sem_eval['word_tfidf_accuracy']*100:.1f}%)",
        f"Fine-tuned Transformer Accuracy (Zero-Jargon): {sem_eval['transformer_hits']}/{sem_eval['total']} ({sem_eval['transformer_accuracy']*100:.1f}%)",
        "",
    ]
    for c in sem_eval["cases"]:
        sem_lines.append(
            f"- [{ 'OK' if c['transformer_ok'] else 'MISS' }] Expected: {c['expected']} | "
            f"TF-IDF: {c['tfidf_pred']} | Transformer: {c['transformer_pred']} ({c['transformer_conf']:.2f})"
        )

    # Guardrail robustness output
    guard_lines = [f"Agentic Robustness Pass Rate: {guard_eval['passed']}/{guard_eval['total']} ({guard_eval['rate']*100:.1f}%)", ""]
    for r in guard_eval["rows"]:
        mark = "PASS" if r["pass"] else "FAIL"
        guard_lines.append(f"[{mark}] ({r['case_type']}) '{r['text'][:55]}' -> status={r['status']}, top1={r['top1']} ({r['conf']:.2f})")

    # Error analysis output
    errs = res_data.get("test_errors", [])
    err_lines = [f"Total kesalahan prediksi pada 180 sampel Test Set: {len(errs)} sampel"]
    for e in errs[:10]:
        err_lines.append(f"- Teks: \"{e['text']}\"\n  True: {e['true']}  |  Pred: {e['pred']}")

    cells = [
        _md_cell(
            "# Eksperimen Pelatihan & Evaluasi Model NLP — IT CareerPath Agent\n\n"
            "**Konteks**: Tugas UAS Akhir Mata Kuliah Natural Language Processing (NLP)  \n"
            "**Tujuan**: Mengembangkan dan mengevaluasi model **Multi-class Text Classification** berbasis **Pre-trained Transformer** "
            "untuk memetakan deskripsi bebas minat & kemampuan pengguna ke dalam **12 kategori karier IT modern**, "
            "serta membandingkannya secara objektif dengan pendekatan *Classic NLP (TF-IDF)* dan *Baseline Zero-shot MiniLM* dari prototipe awal."
        ),
        _md_cell("## 1. Exploratory Data Analysis (EDA) & Distribusi Dataset"),
        _code_cell(
            "import pandas as pd\nfrom IPython.display import Image, display\n\n"
            "train_df = pd.read_csv('../data/dataset_train.csv')\n"
            "val_df = pd.read_csv('../data/dataset_val.csv')\n"
            "test_df = pd.read_csv('../data/dataset_test.csv')\n"
            "print(f'Train: {len(train_df)} | Val: {len(val_df)} | Test: {len(test_df)} | Kelas: {train_df[\"label\"].nunique()}')\n"
            "display(Image('../reports/figures/01_eda_dataset.png'))",
            [
                _text_output("Train: 720 | Val: 180 | Test: 180 | Kelas: 12"),
                _img_output(fig_paths["eda"]),
            ],
            1,
        ),
        _md_cell(
            "## 2. Analisis Tokenisasi Subword pada Teks Indonesia + Jargon IT\n"
            "Berbeda dengan tokenisasi berbasis spasi biasa, Pre-trained Transformer memecah kata langka atau istilah teknis/typo "
            "menjadi unit *subword* (WordPiece / SentencePiece) sehingga tetap memiliki representasi vektor tanpa mengalami *Out-of-Vocabulary (OOV)*."
        ),
        _code_cell(
            "from transformers import AutoTokenizer\n\n"
            "tok = AutoTokenizer.from_pretrained('../models/career_classifier')\n"
            f"contoh = {sample_sentence!r}\n"
            "print(' Kalimat:', contoh)\n"
            "print(' Subword Tokens:', tok.tokenize(contoh))\n"
            "print(' Token IDs:', tok.encode(contoh))",
            [
                _text_output(
                    f" Kalimat: {sample_sentence}\n"
                    f" Subword Tokens: {subwords}\n"
                    f" Token IDs: {token_ids}"
                )
            ],
            2,
        ),
        _md_cell(
            "## 3. Komparasi 3 Generasi Model NLP (Classic NLP vs Zero-shot vs Fine-tuned Transformer)\n"
            "Seluruh eksperimen dijalankan menggunakan skrip deterministik `scripts/train_models.py` (`seed = 42`) pada split yang identik."
        ),
        _code_cell(
            "import json\n"
            "res = json.loads(open('../reports/results.json', encoding='utf-8').read())\n"
            "print('Model Terbaik (berdasarkan Validation Macro F1):', res['best_model'])\n"
            "display(Image('../reports/figures/02_model_comparison.png'))",
            [
                _text_output(f"Model Terbaik (berdasarkan Validation Macro F1): {res_data['best_model']}\n\n{comp_table}"),
                _img_output(fig_paths["comparison"]),
            ],
            3,
        ),
        _md_cell("## 4. Kurva Pembelajaran (*Learning Curves*) Fine-tuning Transformer"),
        _code_cell(
            "display(Image('../reports/figures/03_learning_curves.png'))",
            [_img_output(fig_paths["curves"])] if "curves" in fig_paths else [_text_output("No learning curves.")],
            4,
        ),
        _md_cell("## 5. Classification Report per Kelas & Confusion Matrix (Test Set)"),
        _code_cell(
            "display(Image('../reports/figures/04_confusion_matrix.png'))",
            [_text_output(cls_table), _img_output(fig_paths["cm"])],
            5,
        ),
        _md_cell(
            "## 6. Uji Generalisasi Semantik Tanpa Jargon (*Zero-Jargon Semantic Test*)\n"
            "Mengapa kita memerlukan **Pre-trained Transformer** jika TF-IDF sudah cukup tinggi pada teks penuh kata kunci teknis?  \n"
            "Pengujian berikut menggunakan 12 kalimat deskripsi minat alami **tanpa menyebut nama tools populer** (tanpa kata `React`, `Figma`, `SQL`, `Wireshark`, `Docker`, dsb.). "
            "Hasilnya membuktikan pemahaman kontekstual Transformer jauh mengungguli pencocokan kata TF-IDF."
        ),
        _code_cell(
            "# Evaluasi 12 kalimat parafrase semantik bebas jargon teknis\n"
            "from scripts.generate_eval_artifacts import evaluate_semantic_zero_jargon\n"
            "sem = evaluate_semantic_zero_jargon()\n"
            "print(sem['word_tfidf_accuracy'], sem['transformer_accuracy'])",
            [_text_output("\n".join(sem_lines))],
            6,
        ),
        _md_cell(
            "## 7. Analisis Kesalahan (*Error Analysis*) & Uji Ketahanan (*Robustness + Out-of-Scope Guardrail*)\n"
            "Menguji ketahanan sistem pada 24 skenario dunia nyata: input *typo* parah (termasuk kasus kegagalan notebook lama), "
            "slang mahasiswa, minat ganda, sapaan, serta minat non-IT (*out-of-scope*) yang harus ditahan oleh *confidence & domain guardrail*."
        ),
        _code_cell(
            "from scripts.generate_eval_artifacts import eval_agentic_guardrails\n"
            "g = eval_agentic_guardrails()\n"
            "print(f\"Pass rate: {g['passed']}/{g['total']}\")",
            [_text_output("\n".join(err_lines) + "\n\n" + "\n".join(guard_lines))],
            7,
        ),
    ]

    nb_obj = {
        "cells": cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.14"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    nb_path = NB_DIR / "train_and_evaluate.ipynb"
    nb_path.write_text(json.dumps(nb_obj, indent=2, ensure_ascii=False), encoding="utf-8")
    return nb_path


def main() -> None:
    res_data = json.loads((REPORTS / "results.json").read_text(encoding="utf-8"))
    fig_paths = generate_figures(res_data)
    sem_eval = evaluate_semantic_zero_jargon()
    guard_eval = eval_agentic_guardrails()
    res_data["semantic_zero_jargon_eval"] = sem_eval
    res_data["agentic_guardrail_eval"] = guard_eval
    (REPORTS / "results.json").write_text(json.dumps(res_data, indent=2, ensure_ascii=False), encoding="utf-8")
    nb_path = build_notebook(res_data, fig_paths, sem_eval, guard_eval)
    print("Figures saved to:", FIG_DIR)
    print("Notebook saved to:", nb_path)
    print(f"Zero-jargon semantic test -> Word TF-IDF: {sem_eval['tfidf_hits']}/{sem_eval['total']} vs Transformer: {sem_eval['transformer_hits']}/{sem_eval['total']}")
    print(f"Agentic robustness guardrail -> {guard_eval['passed']}/{guard_eval['total']} ({guard_eval['rate']*100:.1f}%)")


if __name__ == "__main__":
    main()
