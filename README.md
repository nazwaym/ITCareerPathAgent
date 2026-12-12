# 🧭 IT CareerPath Agent

**Agen AI Rekomendasi Karier dan Roadmap Belajar di Bidang IT**  
*Implementasi Multi-class Text Classification berbasis Pre-trained Transformer + Structured Knowledge Base + Hybrid Agentic Chatbot (Streamlit).*

---

## 1. Gambaran Umum Proyek

**IT CareerPath Agent** adalah sistem chatbot berbasis Natural Language Processing (NLP) yang membantu mahasiswa maupun pemula memetakan deskripsi bebas mengenai minat, ketertarikan, dan kemampuan teknis mereka ke dalam **12 kategori karier IT modern**, lengkap dengan:

1. **Rekomendasi Top-3 Bidang Pekerjaan IT** beserta persentase keyakinan model (*confidence score*).
2. **Penjelasan Alasan Rekomendasi Personal** berdasarkan sinyal minat dan teknologi yang disebutkan pengguna.
3. **Daftar Keterampilan & Teknologi** (*Fundamental*, *Teknis & Tools*, serta *Soft Skills*).
4. **Roadmap Belajar Bertahap (4 Tahap)** mulai dari fundamental hingga siap melamar kerja/magang.
5. **Rekomendasi Proyek & Portfolio (3 Level)**: Pemula, Menengah, dan Capstone (*Siap Kerja*).
6. **Tanya Jawab Lanjutan Multi-turn (Agentic AI)**: klarifikasi otomatis saat input ambigu, perbandingan antar-karier, pergantian fokus karier, serta fitur unduh roadmap (`.md`).

---

## 2. Metodologi NLP & Pertanggungjawaban Akademik

Proyek ini mengimplementasikan tahapan rekayasa NLP secara menyeluruh (terdokumentasi lengkap pada `notebooks/train_and_evaluate.ipynb`):

- **Dataset Bebas Kebocoran (*Leak-Free*)**: 1.080 sampel utama terkurasi dalam 8 gaya bahasa (`720 Train` / `180 Validation` / `180 Test`, seimbang 12 kelas) + `24 sampel Robustness & Out-of-Scope`.
- **Komparasi 3 Generasi Model NLP**:
  1. *Classic NLP*: `TF-IDF + Logistic Regression`
  2. *Baseline Notebook Awal*: `Zero-shot paraphrase-multilingual-MiniLM-L12-v2 + Cosine Similarity`
  3. *Model Utama (Deep Learning)*: **Fine-tuned Pre-trained Transformer** (`paraphrase-multilingual-MiniLM-L12-v2` & `indobenchmark/indobert-base-p1` menggunakan PyTorch `AutoModelForSequenceClassification`).
- **Uji Generalisasi Semantik Tanpa Jargon & Guardrail Agentic**: Membuktikan keunggulan pemahaman kontekstual Transformer dibanding pencocokan kata leksikal serta penanganan input *typo*, terlalu singkat, maupun di luar topik IT (*out-of-scope*).

---

## 3. Struktur Direktori

```text
chatbot-nlp/
├── app.py                              # Aplikasi Web Chatbot Streamlit
├── PRD.md                              # Product Requirements Document (v1.1 Final)
├── requirements.txt                    # Dependensi Python
├── .env.example                        # Contoh konfigurasi opsional GEMINI_API_KEY
├── data/
│   ├── career_knowledge_base.json      # Basis pengetahuan 12 karier IT berbahasa Indonesia
│   ├── dataset_train.csv               # Data latih (720 sampel)
│   ├── dataset_val.csv                 # Data validasi (180 sampel)
│   ├── dataset_test.csv                # Data uji independen (180 sampel)
│   └── robustness_test.csv             # 24 skenario uji ketahanan & out-of-scope
├── models/
│   └── career_classifier/              # Model Transformer terbaik hasil fine-tuning
├── notebooks/
│   └── train_and_evaluate.ipynb        # Notebook laporan eksperimen & evaluasi UAS NLP
├── reports/
│   ├── results.json                    # Ringkasan metrik eksperimen seluruh model
│   └── figures/                        # Grafik EDA, komparasi model, learning curve, confusion matrix
├── scripts/
│   ├── build_dataset.py                # Generator dataset deterministik (seed=42)
│   ├── train_models.py                 # Pipeline fine-tuning & evaluasi komparasi model
│   ├── generate_eval_artifacts.py      # Generator grafik evaluasi & notebook laporan
│   └── test_end_to_end.py              # Pengujian otomatis end-to-end seluruh fitur agen
└── src/
    ├── classifier.py                   # Wrapper inferensi Transformer & confidence guardrail
    ├── knowledge_base.py               # Retriever Knowledge Base & Markdown exporter
    └── agent.py                        # Hybrid Agentic Orchestrator (Gemini API + Fallback Lokal)
```

---

## 4. Cara Menjalankan Aplikasi Chatbot (Streamlit)

1. **Instal dependensi** (jika belum terpasang):
   ```bash
   pip install -r requirements.txt
   ```
2. **(Opsional) Aktifkan Mode Hybrid Gemini LLM**:
   Salin `.env.example` menjadi `.env` lalu isi `GEMINI_API_KEY=...`, **atau** tempelkan langsung API Key pada menu *Sidebar → Konfigurasi Gemini API* di dalam aplikasi.  
   *(Tanpa API Key, aplikasi otomatis berjalan 100% dalam **Mode Offline Lokal** menggunakan model Transformer + Knowledge Base).*
3. **Jalankan Streamlit**:
   ```bash
   streamlit run app.py
   ```

---

## 5. Cara Menjalankan Ulang Pelatihan & Evaluasi

```bash
# 1. Bangun ulang dataset CSV
python scripts/build_dataset.py

# 2. Latih kandidat model Transformer & pilih model terbaik
python scripts/train_models.py --candidates minilm indobert --epochs 10
python scripts/train_models.py --finalize

# 3. Hasilkan grafik evaluasi & notebook laporan UAS
python scripts/generate_eval_artifacts.py

# 4. Jalankan pengujian integrasi end-to-end
python scripts/test_end_to_end.py
```
