# IT CareerPath Agent

Aplikasi chatbot berbasis Natural Language Processing (NLP) untuk memetakan deskripsi bebas minat dan kemampuan pengguna ke 12 kategori karier IT, lengkap dengan alasan rekomendasi, daftar keterampilan, roadmap belajar 4 tahap, ide proyek portfolio, serta persiapan masuk perusahaan berbasis riset industri.

Proyek ini merupakan sistem *Multi-class Text Classification* berbasis **Pre-trained Transformer** yang terintegrasi dengan *Knowledge Base* terstruktur dan antarmuka **Streamlit**.

## Fitur Utama

1. **Klasifikasi Minat Berbasis Pre-trained Transformer**: Memetakan teks deskripsi bebas (Bahasa Indonesia, campuran Inggris, maupun istilah teknis dan *typo* ringan) ke 12 kategori karier IT dengan *confidence guardrail* (`threshold = 0.42`).
2. **Klarifikasi Proaktif (*Agentic Clarification*)**: Jika input masih terlalu singkat, ambigu, atau di luar topik IT, agen menunda rekomendasi dan mengajukan 1-2 pertanyaan pendalaman terlebih dahulu.
3. **Kartu Hasil Interaktif 5 Tab**:
   - **Ringkasan & Alasan**: Rekomendasi Top-3 yang bisa langsung diklik untuk berpindah fokus karier, beserta sinyal kata kunci yang terdeteksi dari cerita pengguna.
   - **Skill & Tech Stack**: Pengelompokan *Fundamental*, *Teknis & Tools*, serta *Soft Skills*.
   - **Quest Roadmap (4 Tahap)**: Urutan belajar dari fundamental hingga siap melamar kerja, tautan peta roadmap resmi (`roadmap.sh`), daftar bootcamp (Hacktiv8, Binar Academy, Purwadhika, Dicoding, DTS Komdigi, freeCodeCamp), serta akademi resmi (IBM SkillsBuild, AWS Skill Builder, Google Career Certificates, Microsoft Learn, Cisco NetAcad).
   - **Proyek Portfolio**: 3 level proyek (Pemula, Menengah, Capstone).
   - **Persiapan Perusahaan**: Budaya kerja tim, fokus tes rekrutmen, *checklist* siap melamar, dan rujukan riset resmi (WEF Future of Jobs 2025, Stack Overflow Developer Survey 2025, GitHub Octoverse 2025, O*NET, OWASP, ISTQB).
4. **Mode Hybrid + Fallback Lokal**: Mendukung percakapan *multi-turn* melalui Gemini REST API (opsional via `.env` atau sidebar) dan tetap berjalan penuh 100% lokal tanpa API key.
5. **Ekspor Roadmap & Inspeksi Model**: Pengguna dapat mengunduh panduan belajar karier aktif dalam format `.md`, sementara penilai/QA dapat memeriksa probabilitas *softmax*, *entropy*, dan latensi inferensi pada panel *Inspeksi Model NLP (Mode QA / UAS)*.

## Arsitektur Sistem

- **Antarmuka Web (`app.py`)**: Antarmuka chat kanan-kiri berbasis Streamlit dengan tata letak responsif (desktop, tablet, dan ponsel), *lazy loading*, serta *background pre-warming* model Transformer.
- **Classifier (`src/classifier.py`)**: Inferensi PyTorch `AutoModelForSequenceClassification` (`max_length = 128`) dengan pengecekan ambang keyakinan, entropi Shannon ternormalisasi, filter *out-of-scope*, serta fallback otomatis ke Hugging Face Hub (`HF_MODEL_REPO`).
- **Knowledge Base (`src/knowledge_base.py`, `data/career_knowledge_base.json`)**: Penyimpanan terstruktur 12 karier IT berbahasa Indonesia, pencocokan sinyal kata kunci, *retriever* FAQ/topik, serta generator dokumen Markdown.
- **Agent Orchestrator (`src/agent.py`)**: Mengelola *state* percakapan (`onboarding`, `awaiting_clarification`, `recommended`), perutean perbandingan karier, pergantian fokus, dan tanya jawab lanjutan yang terikat pada data Knowledge Base.

## Evaluasi & Perbandingan Model NLP

Seluruh eksperimen dijalankan dengan `seed = 42` pada dataset bebas kebocoran (*leak-free*) sebanyak 1.080 sampel (`720 Train` / `180 Validation` / `180 Test`, seimbang 12 kelas) dan 24 skenario uji ketahanan (`robustness_test.csv`). Laporan lengkap beserta *Confusion Matrix* dan *Error Analysis* tersedia di `notebooks/train_and_evaluate.ipynb`.

| Model | Top-1 Accuracy | Macro F1 | Hit@3 | MRR | Robustness (24 Kasus) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Zero-shot `MiniLM-L12-v2` (Baseline Lama) | 75.00% | 75.20% | 90.56% | 0.8385 | 11/24 (45.8%) |
| `TF-IDF + Logistic Regression` (Classic NLP) | 97.78% | 97.77% | 99.44% | 0.9866 | 23/24 (95.8%) |
| Fine-tuned `MiniLM-L12-v2` (Model Aktif) | 92.78% | 92.72% | 97.78% | 0.9569 | 23/24 (95.8%) |
| Fine-tuned `IndoBERT Base (p1)` | 93.89% | 93.89% | 99.44% | 0.9654 | 23/24 (95.8%) |

Pada uji parafrase semantik bebas jargon teknis (12 kalimat tanpa menyebut nama *tools* seperti React, Figma, SQL, atau Docker), model Transformer terlatih mencapai **10/12** dibandingkan *Word-level TF-IDF* (**9/12**). `paraphrase-multilingual-MiniLM-L12-v2` dipilih sebagai model produksi aplikasi karena unggul di Validation Macro F1 (`94.91%`) dengan latensi inferensi CPU sekitar 36-63 ms.

## Struktur Direktori

```text
chatbot-nlp/
├── .streamlit/config.toml              # Konfigurasi tema terang Streamlit
├── app.py                              # Aplikasi chatbot Streamlit
├── requirements.txt                    # Dependensi runtime aplikasi
├── requirements-dev.txt                # Dependensi training, evaluasi & plotting
├── .env.example                        # Template konfigurasi opsional GEMINI_API_KEY
├── data/
│   ├── career_knowledge_base.json      # Basis pengetahuan 12 karier IT
│   ├── dataset_train.csv               # Data latih (720 sampel)
│   ├── dataset_val.csv                 # Data validasi (180 sampel)
│   ├── dataset_test.csv                # Data uji (180 sampel)
│   └── robustness_test.csv             # 24 skenario uji ketahanan & out-of-scope
├── models/
│   └── career_classifier/              # Konfigurasi & tokenizer model terpilih
├── notebooks/
│   └── train_and_evaluate.ipynb        # Notebook eksperimen & evaluasi UAS NLP
├── reports/
│   ├── results.json                    # Metrik evaluasi seluruh model
│   └── figures/                        # Grafik EDA, komparasi, kurva belajar, CM
├── scripts/
│   ├── build_dataset.py                # Generator dataset deterministik
│   ├── train_models.py                 # Skrip training & komparasi 3 generasi model
│   ├── generate_eval_artifacts.py      # Pembuat grafik & notebook laporan
│   └── test_end_to_end.py              # Pengujian integrasi alur agen
└── src/
    ├── __init__.py
    ├── agent.py                        # Hybrid Agentic Orchestrator
    ├── classifier.py                   # Transformer classifier & guardrail
    └── knowledge_base.py               # Retriever Knowledge Base & ekspor Markdown
```

## Cara Menjalankan Aplikasi

1. Pasang dependensi runtime (atau `requirements-dev.txt` jika ingin melatih ulang model):
   ```bash
   pip install -r requirements.txt
   ```
2. Bobot model (`model.safetensors`, ~449 MB, dikecualikan di `.gitignore`) otomatis diunduh dari Hugging Face (`Nazwaym/it-careerpath`) jika belum ada di `models/career_classifier/`, atau Anda dapat melatih ulang secara lokal:
   ```bash
   pip install -r requirements-dev.txt
   python scripts/build_dataset.py
   python scripts/train_models.py --candidates minilm indobert --epochs 10
   python scripts/train_models.py --finalize
   ```
3. *(Opsional)* Untuk mengaktifkan Mode Hybrid Gemini LLM, salin `.env.example` menjadi `.env` lalu isi `GEMINI_API_KEY`, atau masukkan langsung pada menu sidebar di aplikasi.
4. Jalankan aplikasi Streamlit:
   ```bash
   streamlit run app.py
   ```

## Pengujian & Reproduksi Eksperimen

```bash
# Menghasilkan grafik evaluasi dan notebook laporan
python scripts/generate_eval_artifacts.py

# Menjalankan pengujian end-to-end agen & guardrail
python scripts/test_end_to_end.py
```
