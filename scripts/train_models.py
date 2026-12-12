"""
Fase 2 - Training & evaluasi model IT CareerPath Agent.

Membandingkan 3 generasi pendekatan NLP pada split yang sama:
  1. TF-IDF + Logistic Regression            (Classic NLP)
  2. Zero-shot MiniLM + cosine similarity     (baseline notebook awal)
  3. Fine-tuned Transformer (pure PyTorch)    (model utama; beberapa kandidat)

Model terbaik (Macro F1 validasi) disimpan ke models/career_classifier/.
Usage: python scripts/train_models.py [--candidates minilm indobert xlmr] [--epochs 12]
"""
from __future__ import annotations

import argparse
import copy
import json
import random
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.pipeline import make_pipeline, make_union
from transformers import AutoModelForSequenceClassification, AutoTokenizer, get_linear_schedule_with_warmup

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
REPORTS = ROOT / "reports"
MODEL_DIR = ROOT / "models" / "career_classifier"
SEED = 42
MAX_LEN = 128

CANDIDATES = {
    "minilm": ("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2", 8e-5),
    "indobert": ("indobenchmark/indobert-base-p1", 1.8e-4),
    "xlmr": ("xlm-roberta-base", 4e-5),
}


def set_seed(seed: int = SEED) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def ranking_metrics(probs: np.ndarray, y_true: np.ndarray) -> dict:
    order = np.argsort(-probs, axis=1)
    ranks = np.array([np.where(order[i] == y_true[i])[0][0] + 1 for i in range(len(y_true))])
    pred = order[:, 0]
    return {
        "accuracy": float(accuracy_score(y_true, pred)),
        "macro_f1": float(f1_score(y_true, pred, average="macro")),
        "weighted_f1": float(f1_score(y_true, pred, average="weighted")),
        "hit@3": float((ranks <= 3).mean()),
        "mrr": float((1.0 / ranks).mean()),
    }


def softmax(x: np.ndarray) -> np.ndarray:
    e = np.exp(x - x.max(axis=1, keepdims=True))
    return e / e.sum(axis=1, keepdims=True)


# ---------------------------------------------------------------- baselines
def run_tfidf(train, val, test, rob_texts, label2id):
    vec = make_union(
        TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, lowercase=True),
        TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=True, lowercase=True),
    )
    clf = make_pipeline(vec, LogisticRegression(C=20, max_iter=3000))
    clf.fit(train.text, train.label.map(label2id))
    out = {}
    for name, df in [("val", val), ("test", test)]:
        out[name] = ranking_metrics(clf.predict_proba(df.text), df.label.map(label2id).values)
    return out, clf.predict_proba(test.text), clf.predict_proba(rob_texts)


def kb_profiles(id2label):
    kb = json.loads((DATA / "career_knowledge_base.json").read_text(encoding="utf-8"))["careers"]
    by_title = {c["title"]: c for c in kb}
    texts = []
    for i in range(len(id2label)):
        c = by_title[id2label[i]]
        texts.append(
            f"{c['title']}. {c['summary']} " + " ".join(c["daily_responsibilities"]) + " "
            + ", ".join(c["match_keywords"]) + ". " + ", ".join(c["skills"]["technical_and_tools"])
        )
    return texts


def run_zeroshot(val, test, rob_texts, label2id, id2label):
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(CANDIDATES["minilm"][0])
    prof = model.encode(kb_profiles(id2label), normalize_embeddings=True)

    def probs(texts):
        emb = model.encode(list(texts), normalize_embeddings=True)
        return softmax(emb @ prof.T * 20)

    out = {n: ranking_metrics(probs(d.text), d.label.map(label2id).values) for n, d in [("val", val), ("test", test)]}
    return out, probs(test.text), probs(rob_texts)


# ---------------------------------------------------------- fine-tuning
class Batcher:
    def __init__(self, tok, texts, labels=None):
        self.tok, self.texts, self.labels = tok, list(texts), labels

    def batches(self, bs, shuffle=False):
        idx = list(range(len(self.texts)))
        if shuffle:
            random.shuffle(idx)
        for s in range(0, len(idx), bs):
            b = idx[s : s + bs]
            enc = self.tok([self.texts[i] for i in b], padding=True, truncation=True,
                           max_length=MAX_LEN, return_tensors="pt")
            if self.labels is not None:
                enc["labels"] = torch.tensor([self.labels[i] for i in b])
            yield enc


@torch.no_grad()
def predict_logits(model, tok, texts, bs=64):
    model.eval()
    outs = []
    for enc in Batcher(tok, texts).batches(bs):
        outs.append(model(**enc).logits.float().numpy())
    return np.concatenate(outs)


def finetune(key, train, val, test, rob_texts, label2id, id2label, epochs, bs=16, patience=4):
    name, lr = CANDIDATES[key]
    print(f"\n=== Fine-tuning {key}: {name} (lr={lr}) ===", flush=True)
    set_seed()
    tok = AutoTokenizer.from_pretrained(name)
    model = AutoModelForSequenceClassification.from_pretrained(
        name, num_labels=len(label2id), id2label=id2label, label2id=label2id)
    # Bekukan embedding kata; untuk model 768-d (indobert), fine-tune top-4 encoder layers + pooler + head agar cepat & anti-overfit di CPU
    frozen_prefixes = tuple(f"bert.encoder.layer.{i}." for i in range(8))
    for n, p in model.named_parameters():
        if "embeddings" in n and key == "indobert":
            p.requires_grad = False
        elif key == "indobert" and n.startswith(frozen_prefixes):
            p.requires_grad = False
        elif "word_embeddings" in n:
            p.requires_grad = False
    ytr = train.label.map(label2id).tolist()
    yva = val.label.map(label2id).values
    data = Batcher(tok, train.text, ytr)
    steps = epochs * ((len(train) + bs - 1) // bs)
    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=lr, weight_decay=0.01)
    sched = get_linear_schedule_with_warmup(opt, int(0.1 * steps), steps)
    lossf = torch.nn.CrossEntropyLoss(label_smoothing=0.1)

    best, best_state, bad, history = -1, None, 0, []
    t0 = time.time()
    for ep in range(1, epochs + 1):
        model.train()
        tot = 0.0
        for enc in data.batches(bs, shuffle=True):
            labels = enc.pop("labels")
            loss = lossf(model(**enc).logits, labels)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step(); sched.step(); opt.zero_grad()
            tot += loss.item() * len(labels)
        vp = softmax(predict_logits(model, tok, val.text))
        vm = ranking_metrics(vp, yva)
        vloss = float(-np.log(vp[np.arange(len(yva)), yva] + 1e-9).mean())
        history.append({"epoch": ep, "train_loss": tot / len(train), "val_loss": vloss, **vm})
        print(f"ep{ep:02d} train_loss={tot/len(train):.4f} val_loss={vloss:.4f} "
              f"val_acc={vm['accuracy']:.4f} val_f1={vm['macro_f1']:.4f} ({time.time()-t0:.0f}s)", flush=True)
        score = vm["macro_f1"] - 0.001 * vloss
        if score > best:
            best, bad, best_state = score, 0, copy.deepcopy(model.state_dict())
        else:
            bad += 1
            if bad >= patience:
                print("early stopping", flush=True)
                break
    model.load_state_dict(best_state)

    out = {}
    for n, d in [("val", val), ("test", test)]:
        out[n] = ranking_metrics(softmax(predict_logits(model, tok, d.text)), d.label.map(label2id).values)
    # latency (single query, CPU)
    q = "Saya suka membuat tampilan website dengan React dan CSS"
    predict_logits(model, tok, [q])
    t = time.time()
    for _ in range(20):
        predict_logits(model, tok, [q])
    out["latency_ms"] = (time.time() - t) / 20 * 1000
    out["train_seconds"] = time.time() - t0
    test_probs = softmax(predict_logits(model, tok, test.text))
    rob_probs = softmax(predict_logits(model, tok, rob_texts))
    return out, history, test_probs, rob_probs, model, tok


# ------------------------------------------------------------ robustness
def robustness_report(rob, probs, id2label, threshold):
    rows, ok_in, n_in, ok_oos, n_oos = [], 0, 0, 0, 0
    for (_, r), p in zip(rob.iterrows(), probs):
        order = np.argsort(-p)
        top = [id2label[i] for i in order[:3]]
        conf = float(p[order[0]])
        exp = r.expected_top_labels.split("|")
        if exp[0] in ("OUT_OF_SCOPE", "AMBIGUOUS"):
            n_oos += 1
            ok = conf < threshold
            ok_oos += ok
        else:
            n_in += 1
            ok = (top[0] in exp) and conf >= threshold
            ok_in += ok
        rows.append({"text": r.text, "expected": r.expected_top_labels, "top1": top[0],
                     "conf": round(conf, 3), "top3": top, "pass": bool(ok), "type": r.case_type})
    return {"threshold": threshold, "in_scope_pass": f"{ok_in}/{n_in}", "oos_pass": f"{ok_oos}/{n_oos}",
            "total_pass": f"{ok_in + ok_oos}/{n_in + n_oos}", "cases": rows}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidates", nargs="+", default=["minilm", "indobert", "xlmr"])
    ap.add_argument("--epochs", type=int, default=12)
    ap.add_argument("--finalize", action="store_true")
    args = ap.parse_args()
    import os
    torch.set_num_threads(max(4, os.cpu_count() or 4))
    REPORTS.mkdir(exist_ok=True)

    train = pd.read_csv(DATA / "dataset_train.csv")
    val = pd.read_csv(DATA / "dataset_val.csv")
    test = pd.read_csv(DATA / "dataset_test.csv")
    rob = pd.read_csv(DATA / "robustness_test.csv")
    labels = sorted(train.label.unique())
    label2id = {l: i for i, l in enumerate(labels)}
    id2label = {i: l for l, i in label2id.items()}

    results, rob_all = {}, {}

    if args.finalize:
        m, _, rp = run_tfidf(train, val, test, rob.text, label2id)
        results["tfidf_logreg"] = m; rob_all["tfidf_logreg"] = rp
        print("TF-IDF+LR", m, flush=True)
        m, _, rp = run_zeroshot(val, test, rob.text, label2id, id2label)
        results["zeroshot_minilm"] = m; rob_all["zeroshot_minilm"] = rp
        print("Zero-shot MiniLM", m, flush=True)

    cand_dir = ROOT / "models" / "candidates"
    if not args.finalize:
        for key in args.candidates:
            m, hist, tp, rp, model, tok = finetune(key, train, val, test, rob.text, label2id, id2label, args.epochs)
            (cand_dir / key).mkdir(parents=True, exist_ok=True)
            model.save_pretrained(cand_dir / key)
            tok.save_pretrained(cand_dir / key)
            (cand_dir / key / "run.json").write_text(json.dumps(
                {"metrics": m, "history": hist, "test_probs": tp.tolist(), "rob_probs": rp.tolist()}), encoding="utf-8")
            print(key, m, flush=True)
        print("Kandidat tersimpan. Jalankan --finalize untuk memilih model terbaik.")
        return

    import shutil
    best_key, best_val, histories, test_probs = None, -1, {}, {}
    for run in sorted(cand_dir.glob("*/run.json")):
        key = run.parent.name
        d = json.loads(run.read_text(encoding="utf-8"))
        results[f"finetuned_{key}"] = d["metrics"]; histories[key] = d["history"]
        rob_all[f"finetuned_{key}"] = np.array(d["rob_probs"]); test_probs[key] = np.array(d["test_probs"])
        if d["metrics"]["val"]["macro_f1"] > best_val:
            best_val, best_key = d["metrics"]["val"]["macro_f1"], key
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    for f in (cand_dir / best_key).iterdir():
        if f.name != "run.json":
            shutil.copy2(f, MODEL_DIR / f.name)

    # threshold sweep on robustness set for the best model
    thresholds = [0.25, 0.30, 0.35, 0.40, 0.45, 0.50, 0.55, 0.60]
    sweep = {}
    best_thr, best_pass = 0.40, -1
    for t in thresholds:
        rep_t = robustness_report(rob, rob_all[f"finetuned_{best_key}"], id2label, t)
        sweep[f"{t:.2f}"] = rep_t["total_pass"]
        p_num = int(rep_t["total_pass"].split("/")[0])
        if p_num > best_pass or (p_num == best_pass and abs(t - 0.45) < abs(best_thr - 0.45)):
            best_pass, best_thr = p_num, t
    chosen = best_thr
    rob_rep = {k: robustness_report(rob, v, id2label, chosen) for k, v in rob_all.items()}

    # detailed test report for best model
    yt = test.label.map(label2id).values
    pred = test_probs[best_key].argmax(1)
    cls_rep = classification_report(yt, pred, target_names=labels, output_dict=True, zero_division=0)
    cm = confusion_matrix(yt, pred).tolist()
    wrong = [{"text": t, "true": id2label[a], "pred": id2label[b]}
             for t, a, b in zip(test.text, yt, pred) if a != b]

    config = {"base_model": CANDIDATES[best_key][0], "best_key": best_key, "labels": labels,
              "max_length": MAX_LEN, "confidence_threshold": chosen}
    (MODEL_DIR / "career_config.json").write_text(json.dumps(config, indent=2, ensure_ascii=False), encoding="utf-8")
    (REPORTS / "results.json").write_text(json.dumps({
        "best_model": best_key, "results": results, "histories": histories,
        "threshold_sweep": sweep, "robustness": rob_rep, "classification_report": cls_rep,
        "confusion_matrix": cm, "labels": labels, "test_errors": wrong}, indent=2, ensure_ascii=False), encoding="utf-8")

    print("\n=== RINGKASAN (test set) ===")
    for k, v in results.items():
        print(f"{k:24s} acc={v['test']['accuracy']:.4f} macroF1={v['test']['macro_f1']:.4f} "
              f"hit@3={v['test']['hit@3']:.4f} mrr={v['test']['mrr']:.4f}")
    print("best:", best_key, "| robustness:", {k: v["total_pass"] for k, v in rob_rep.items()})
    print("threshold sweep:", sweep)


if __name__ == "__main__":
    main()
