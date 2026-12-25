"""
Pre-trained Transformer Multi-class Text Classifier wrapper with calibrated
confidence thresholding, entropy check, and out-of-scope / ambiguity guardrails.
"""

from __future__ import annotations

import json
import math
import os
import re
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np
import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

from src.knowledge_base import CareerKnowledgeBase, normalize_user_text

ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_MODEL_DIR = ROOT_DIR / "models" / "career_classifier"
DEFAULT_HF_MODEL_REPO = "Nazwaym/it-careerpath"

GREETING_PATTERNS = re.compile(
    r"^\s*(halo+|hai+|hi+|hello+|selamat\s+(pagi|siang|sore|malam)|assalamualaikum|permisi|tes|test|ping)\b",
    re.IGNORECASE,
)

NON_IT_KEYWORDS = {
    "memasak", "masak", "kue", "resep", "kuliner", "kedai kopi", "barista",
    "dokter", "bedah", "perawat", "rumah sakit", "apoteker",
    "pengacara", "hukum pidana", "hakim", "notaris",
    "pertanian", "berkebun", "ternak", "memancing",
    "menyanyi", "musik", "gitar", "melukis kanvas", "menjahit", "fashion",
    "sepak bola", "futsal", "olahraga",
}

UNDECIDED_PATTERNS = [
    "bingung mau",
    "belum tahu suka",
    "belum tau suka",
    "masih bingung",
    "belum punya minat",
    "apa aja yang penting",
    "terserah",
]


@dataclass
class PredictionResult:
    status: str  # "confident" | "ambiguous" | "out_of_scope"
    top_k: list[dict[str, Any]]
    all_probabilities: dict[str, float]
    confidence: float
    entropy: float
    it_signal_count: int
    latency_ms: float
    model_name: str
    status_reason: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class CareerClassifier:
    """Inference wrapper for the fine-tuned Multi-class Transformer model."""

    def __init__(
        self,
        model_dir: Path | str = DEFAULT_MODEL_DIR,
        kb: CareerKnowledgeBase | None = None,
        confidence_threshold: float | None = None,
    ) -> None:
        self.model_dir = Path(model_dir)
        self.kb = kb or CareerKnowledgeBase()

        config_path = self.model_dir / "career_config.json"
        if not config_path.exists():
            raise FileNotFoundError(
                f"Model belum ditemukan di {self.model_dir}. Jalankan scripts/train_models.py terlebih dahulu."
            )
        self.config = json.loads(config_path.read_text(encoding="utf-8"))
        self.labels: list[str] = self.config["labels"]
        self.max_length: int = int(self.config.get("max_length", 128))
        self.threshold: float = (
            float(confidence_threshold)
            if confidence_threshold is not None
            else float(self.config.get("confidence_threshold", 0.40))
        )
        self.model_name: str = self.config.get("base_model", self.model_dir.name)

        has_local_weights = (self.model_dir / "model.safetensors").exists() or (
            self.model_dir / "pytorch_model.bin"
        ).exists()
        hf_repo = os.getenv("HF_MODEL_REPO", "").strip() or DEFAULT_HF_MODEL_REPO

        if has_local_weights:
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_dir, local_files_only=True)
            self.model = AutoModelForSequenceClassification.from_pretrained(
                self.model_dir, local_files_only=True
            )
        elif hf_repo:
            self.tokenizer = AutoTokenizer.from_pretrained(hf_repo)
            self.model = AutoModelForSequenceClassification.from_pretrained(hf_repo)
        else:
            raise FileNotFoundError(
                "Bobot model (model.safetensors) tidak ditemukan secara lokal dan HF_MODEL_REPO belum disetel."
            )
        torch.set_num_threads(min(4, os.cpu_count() or 2))
        self.model.eval()

    @torch.inference_mode()
    def predict(self, user_text: str, top_n: int = 3) -> PredictionResult:
        t0 = time.perf_counter()
        cleaned = " ".join(user_text.strip().split())
        norm = normalize_user_text(cleaned)
        words = re.findall(r"[a-zA-Z0-9+#./-]+", cleaned)
        it_signals = self.kb.count_it_domain_signals(cleaned)

        enc = self.tokenizer(
            [cleaned if cleaned else " "],
            padding=True,
            truncation=True,
            max_length=self.max_length,
            return_tensors="pt",
        )
        logits = self.model(**enc).logits[0].float().numpy()
        exp_l = np.exp(logits - np.max(logits))
        probs = exp_l / exp_l.sum()

        # Normalized Shannon entropy in [0, 1]
        raw_entropy = -float(np.sum(probs * np.log(probs + 1e-12)))
        norm_entropy = raw_entropy / math.log(len(self.labels))

        order = np.argsort(-probs)
        top_k = [
            {
                "rank": rank,
                "title": self.labels[idx],
                "probability": float(probs[idx]),
                "percentage": round(float(probs[idx]) * 100, 2),
            }
            for rank, idx in enumerate(order[:top_n], start=1)
        ]
        all_probs = {self.labels[i]: float(probs[i]) for i in order}
        top1_conf = float(probs[order[0]])
        top2_sum = float(probs[order[0]] + probs[order[1]])

        # Guardrail & agentic status classification (FR-02)
        has_non_it = any(kw in norm for kw in NON_IT_KEYWORDS)
        is_greeting_only = bool(GREETING_PATTERNS.search(cleaned)) and it_signals == 0 and len(words) <= 14
        is_explicit_undecided = any(pat in norm for pat in UNDECIDED_PATTERNS)

        status = "confident"
        reason = "Prediksi melampaui ambang keyakinan model."

        if not cleaned or is_greeting_only:
            status = "out_of_scope"
            reason = "Input berupa sapaan atau pertanyaan umum tanpa deskripsi minat IT."
        elif it_signals == 0 and (has_non_it or top1_conf < max(self.threshold + 0.25, 0.65) or norm_entropy > 0.55):
            if len(words) <= 4 and not has_non_it:
                status = "ambiguous"
                reason = "Deskripsi terlalu singkat dan belum memuat sinyal minat/keterampilan spesifik."
            elif has_non_it:
                status = "out_of_scope"
                reason = "Minat yang disebutkan berada di luar bidang Teknologi Informasi (IT)."
            else:
                status = "ambiguous"
                reason = "Belum ditemukan indikasi aktivitas atau minat teknis yang cukup jelas."
        elif is_explicit_undecided and it_signals <= 2:
            status = "ambiguous"
            reason = "Pengguna menyatakan masih bingung menentukan fokus bidang IT."
        elif len(words) <= 2 and it_signals <= 1:
            status = "ambiguous"
            reason = "Input terlalu singkat (<= 2 kata) untuk menyimpulkan spesialisasi karier."
        elif top1_conf < self.threshold and not (it_signals >= 2 and top2_sum >= 0.60):
            status = "ambiguous"
            reason = f"Skor keyakinan tertinggi ({top1_conf:.2f}) di bawah ambang batas ({self.threshold:.2f})."

        latency_ms = (time.perf_counter() - t0) * 1000.0
        return PredictionResult(
            status=status,
            top_k=top_k,
            all_probabilities=all_probs,
            confidence=top1_conf,
            entropy=round(norm_entropy, 4),
            it_signal_count=it_signals,
            latency_ms=round(latency_ms, 2),
            model_name=self.model_name,
            status_reason=reason,
        )
