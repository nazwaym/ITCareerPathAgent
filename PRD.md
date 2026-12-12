# Product Requirements Document (PRD)

## 1. Metadata Dokumen
| Atribut | Detail |
| :--- | :--- |
| **Nama Produk** | **IT CareerPath Agent** — Agen AI Rekomendasi Karier dan Roadmap Belajar di Bidang IT |
| **Versi Dokumen** | 1.1 (Final / Terkunci — Tugas UAS Akhir NLP) |
| **Tanggal** | 12 Desember 2026 |
| **Referensi Baseline** | `IT_CareerPath_Agent (3).ipynb` |
| **Target Platform** | Aplikasi Web Chatbot Interaktif berbasis **Streamlit** |
| **Mode Operasional** | Hybrid (Fine-tuned Pre-trained Transformer + Knowledge Base JSON + Gemini LLM API & Fallback Lokal) |
| **Teknologi Inti** | Pre-trained Transformer (*Multi-class Text Classification*) + Knowledge Base + Agentic Chatbot |

---

## 2. Ringkasan Eksekutif & Latar Belakang Masalah

### 2.1 Latar Belakang Masalah
Mahasiswa bidang IT (Informatika, Sistem Informasi, Ilmu Komputer) maupun pemula/*career switcher* sering menghadapi kebingungan dalam menentukan spesialisasi karier yang tepat. Bidang IT sangat luas—mulai dari pengembangan antarmuka web, rekayasa backend, analisis data, kecerdasan buatan, keamanan siber, hingga infrastruktur cloud. Tanpa pemahaman yang jelas mengenai tugas harian, kebutuhan keterampilan, serta urutan belajar yang terstruktur, pemula kesulitan memetakan minat pribadi mereka ke jalur karier yang konkret dan siap kerja.

### 2.2 Evaluasi & Celah Prototipe Saat Ini (`IT_CareerPath_Agent (3).ipynb`)
Prototipe awal di notebook baru menyelesaikan sekitar 30–35% dari visi produk akhir dan memiliki beberapa keterbatasan mendasar yang harus diperbaiki pada versi Streamlit:
1. **Metode masih *Zero-shot Semantic Similarity*, belum *Multi-class Text Classification***: Notebook saat ini menggunakan `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` + *Cosine Similarity* terhadap teks O\*NET tanpa proses *fine-tuning* atau *classification head*.
2. **Pemotongan teks diam-diam (*silent truncation*) pada 128 token**: Gabungan `Title + Description + All_Tasks` dari O\*NET jauh melebihi batas `max_seq_length = 128` milik model MiniLM sehingga sebagian besar informasi tugas kerja tidak terbaca.
3. **Sensitif terhadap input singkat, jargon teknologi, dan typo**: Pada uji interaktif (mis. `"frontend, mendesaign web. frontend. react. maslaah website"`), skor kemiripan rendah (`0.3134`) dan rekomendasi ke-3 meleset ke `Database Architects`.
4. **Cakupan 11 pekerjaan O\*NET terbatas & tumpang tindih**: Belum mencakup peran industri populer seperti Cybersecurity, DevOps/Cloud Engineer, Mobile Developer, dan pemisahan Frontend vs Backend; sementara `Computer Programmers` dan `Software Developers` sangat tumpang tindih.
5. **Output & interaksi belum agentic**: Belum ada penjelasan alasan rekomendasi personal, daftar keterampilan & teknologi, roadmap belajar bertahap, rekomendasi proyek portfolio, percakapan multi-turn, maupun antarmuka chatbot berbasis Streamlit.

### 2.3 Visi Produk Akhir
Menghadirkan **IT CareerPath Agent** sebagai chatbot web berbasis **Streamlit** yang mampu memahami deskripsi bebas minat, ketertarikan, dan kemampuan pengguna menggunakan **Pre-trained Transformer (Multi-class Text Classification)** yang akurat, mengambil fakta terstruktur dari **Basis Pengetahuan (*Knowledge Base*)**, serta bertindak secara **agentic** untuk mengklarifikasi input ambigu, menjelaskan alasan rekomendasi secara personal, menyajikan roadmap belajar + rekomendasi portfolio, dan melayani tanya jawab lanjutan dalam satu alur percakapan yang utuh.

---

## 3. Tujuan Produk & Kriteria Keberhasilan (Success Metrics)

### 3.1 Metrik Kualitas Model NLP (Test Set & Uji Ketahanan)
| Metrik | Target Minimum | Keterangan |
| :--- | :---: | :--- |
| **Top-1 Accuracy** | **≥ 85%** | Akurasi prediksi kelas utama pada *test set* independen. |
| **Macro F1-Score** | **≥ 85%** | Memastikan performa merata di seluruh 12 kategori karier. |
| **Top-3 Accuracy (Hit@3)** | **≥ 96%** | Karier relevan muncul dalam 3 rekomendasi teratas. |
| **Mean Reciprocal Rank (MRR)** | **≥ 0.90** | Karier paling tepat konsisten berada di peringkat 1 atau 2. |
| **Perbandingan Baseline** | **Mengungguli Baseline** | Terukur lebih tinggi dibanding model zero-shot `MiniLM` lama pada set uji yang sama. |
| **Uji *Robustness*** | **Lulus ≥ 20 kasus uji** | Mencakup typo, bahasa santai/slang, input sangat pendek, minat ganda, dan input non-IT (*out-of-scope*). |

### 3.2 Metrik Sistem & Pengalaman Pengguna (Streamlit)
| Metrik | Target | Keterangan |
| :--- | :---: | :--- |
| **Latensi Inferensi Model** | **< 1.5 detik** | Model di-*cache* di memori menggunakan `@st.cache_resource`. |
| **Kelengkapan Elemen Output** | **100% (6/6 elemen)** | Rekomendasi, alasan personal, skill/teknologi, roadmap bertahap, proyek portfolio, dan tanya jawab lanjutan selalu tersedia. |
| **Stabilitas Konteks Multi-turn** | **Konsisten per sesi** | Chatbot mengingat profil minat, hasil Top-3, dan karier aktif yang sedang dibahas selama sesi berlangsung. |

---

## 4. Target Pengguna & User Personas

1. **Persona A — Mahasiswa IT (Semester Awal–Akhir)**
   - **Profil**: Kuliah di Informatika/Sistem Informasi/Teknik Komputer, mengenal dasar pemrograman, namun masih bingung menentukan spesialisasi tugas akhir atau jalur magang.
   - **Kebutuhan**: Rekomendasi objektif berdasarkan hal yang mereka sukai + roadmap belajar yang jelas hingga level siap magang/kerja.
2. **Persona B — Pemula / *Career Switcher***
   - **Profil**: Belajar otodidak (HTML/CSS/Python/Desain/SQL dasar), mengetahui beberapa tools secara terpisah, namun belum tahu peran pekerjaan apa yang cocok dan proyek portfolio apa yang harus dibuat.
   - **Kebutuhan**: Penjelasan mengapa minat mereka cocok dengan profesi tertentu, daftar teknologi prioritas, dan ide proyek bertahap untuk mengisi portfolio.

---

## 5. Ruang Lingkup (In-Scope & Out-of-Scope)

### 5.1 In-Scope (MVP v1.0)
- **Taksonomi 12 kategori karier IT modern** yang terdefinisi jelas, saling terpisah, dan dipetakan ke referensi O\*NET bila relevan.
- **Dataset latih, validasi, dan uji berlabel** dalam Bahasa Indonesia + istilah teknis IT untuk melatih dan mengevaluasi model klasifikasi.
- **Model Pre-trained Transformer ter-*fine-tune*** untuk *Multi-class Text Classification* dengan probabilitas Top-3 dan *confidence threshold*.
- **Basis Pengetahuan (*Knowledge Base*) terstruktur** dalam format JSON berbahasa Indonesia (deskripsi peran, daftar skill & teknologi, roadmap belajar 4 tahap, 3 level proyek portfolio, sumber belajar, serta FAQ).
- **Layer Agentic Chatbot** untuk menangani input ambigu (klarifikasi), menyusun alasan rekomendasi personal, menyajikan roadmap, dan menjawab pertanyaan lanjutan multi-turn.
- **Antarmuka Web Streamlit** dengan UI chat interaktif, kartu hasil bertab terstruktur, sidebar ringkasan profil & pemilih karier aktif, fitur unduh roadmap (`.md`), serta reset sesi.

### 5.2 Out-of-Scope (v1.0 — Agar Tidak Keluar Konteks)
- Sistem autentikasi/login pengguna dan penyimpanan akun di database eksternal.
- *Scraping* lowongan kerja *real-time* atau integrasi langsung dengan portal pencari kerja.
- Pembuatan CV otomatis atau *parsing* dokumen PDF resume/transkrip nilai.
- Infrastruktur *deployment* skala produksi *multi-tenant* (cukup siap dijalankan secara lokal maupun di Streamlit Community Cloud).

---

## 6. Taksonomi 12 Kategori Karier IT

Untuk mengatasi keterbatasan dan tumpang tindih 11 label O\*NET sebelumnya, sistem menggunakan **12 kategori karier IT** berikut:

| No | Label Kategori Karier | Fokus Utama & Ruang Lingkup | Referensi / Pemetaan O\*NET |
| :---: | :--- | :--- | :--- |
| 1 | `Frontend Developer` | Membangun antarmuka web interaktif di sisi klien (HTML, CSS, JS, React/Vue), responsivitas, dan integrasi API. | `Web Developers` (spesialisasi klien) |
| 2 | `Backend Developer` | Merancang logika server, REST/GraphQL API, autentikasi, arsitektur layanan, dan integrasi database. | `Software Developers` / `Computer Programmers` (sisi server) |
| 3 | `Full-Stack Web Developer` | Mengembangkan aplikasi web menyeluruh dari frontend, backend, hingga manajemen database dan deployment dasar. | `Web Developers` + `Software Developers` |
| 4 | `UI/UX Designer` | Riset pengguna, *wireframing*, *prototyping* (Figma), desain sistem antarmuka, dan pengujian kegunaan (*usability*). | `Web and Digital Interface Designers` |
| 5 | `Mobile App Developer` | Membangun aplikasi Android/iOS (*native* Kotlin/Swift atau *cross-platform* Flutter/React Native). | `Software Developers` (spesialisasi mobile) |
| 6 | `Data Analyst / Business Intelligence` | Mengolah data bisnis, kueri SQL, membuat dashboard visualisasi (Tableau/Power BI), dan menyusun insight keputusan bisnis. | `Business Intelligence Analysts` |
| 7 | `Data Scientist` | Eksplorasi data kompleks, pemodelan statistik, eksperimen machine learning, dan pemecahan masalah prediktif. | `Data Scientists` |
| 8 | `AI / Machine Learning Engineer` | Membangun, mengoptimalkan, dan men-*deploy* model AI/Deep Learning/NLP/LLM ke sistem produksi (*MLOps*). | `Computer and Information Research Scientists` / `Data Scientists` |
| 9 | `Database / Data Engineer` | Merancang arsitektur database, administrasi basis data, ETL/ELT *data pipeline*, dan keandalan penyimpanan data skala besar. | `Database Administrators` & `Database Architects` |
| 10 | `Software Quality Assurance (QA) & Tester` | Menyusun *test plan*, pengujian manual & otomatis (Selenium/Playwright/Cypress), pelacakan bug, dan jaminan mutu perangkat lunak. | `Software Quality Assurance Analysts and Testers` |
| 11 | `Cybersecurity Analyst` | Pemantauan keamanan jaringan/aplikasi, analisis kerentanan (*pentesting*/SOC), manajemen insiden, dan kepatuhan keamanan. | `Information Security Analysts` (O\*NET 15-1212.00) |
| 12 | `DevOps / Cloud Engineer` | Otomatisasi CI/CD, containerization (Docker/Kubernetes), manajemen infrastruktur cloud (AWS/GCP/Azure), dan *monitoring* sistem. | `Computer Systems Analysts` / `Network & Cloud Systems` |

---

## 7. Kebutuhan Fungsional (Functional Requirements)

| ID | Kebutuhan Fungsional | Deskripsi & Perilaku Sistem |
| :--- | :--- | :--- |
| **FR-01** | **Input Bebas Minat, Ketertarikan & Kemampuan** | Pengguna dapat menuliskan deskripsi bebas di kotak chat Streamlit (mis. *"Saya suka membuat tampilan website, tertarik dengan desain UI/UX, dan senang menggunakan HTML, CSS, serta JavaScript."*). Tersedia juga tombol *starter prompt* untuk memudahkan pengujian cepat. |
| **FR-02** | **Validasi Input & Klarifikasi Agentic** | Jika input terlalu pendek (< 5 kata bermakna), ambigu, atau memiliki probabilitas prediksi tertinggi di bawah *confidence threshold* (`< 0.40`), atau terdeteksi di luar topik IT (*out-of-scope*), agen tidak langsung menebak secara paksa, melainkan memberikan respons sopan atau mengajukan **1–2 pertanyaan klarifikasi terarah** lalu menggabungkan jawabannya ke konteks profil sebelum mengklasifikasikan ulang. |
| **FR-03** | **Rekomendasi Karier IT Top-3** | Sistem menjalankan model *Multi-class Text Classification* untuk menghasilkan **Top-3 kategori karier** beserta persentase/skor keyakinan (*confidence score*), dengan Top-1 ditetapkan sebagai karier utama yang sedang aktif. |
| **FR-04** | **Penjelasan Alasan Rekomendasi Personal** | Agen menjelaskan secara spesifik mengapa Top-1 (dan alternatif Top-2/Top-3) relevan dengan kata kunci, aktivitas, ketertarikan, atau teknologi yang ditulis oleh pengguna—bukan sekadar menyalin deskripsi kamus umum. |
| **FR-05** | **Daftar Keterampilan & Teknologi** | Untuk karier yang dipilih, sistem menampilkan daftar terstruktur: **Fundamental**, **Keterampilan Teknis & Tools/Tech Stack**, serta **Soft Skills** yang diambil dari Basis Pengetahuan. |
| **FR-06** | **Roadmap Belajar Bertahap** | Sistem menyajikan jalur belajar berurutan dalam **4 tahap**: (1) Fundamental, (2) Menengah / *Core Stack*, (3) Lanjutan & *Best Practices*, hingga (4) Persiapan Karier / Siap Melamar Pekerjaan (mencakup estimasi fokus materi dan sumber belajar). |
| **FR-07** | **Rekomendasi Proyek / Portfolio** | Sistem memberikan **3 tingkat rekomendasi proyek** (Pemula, Menengah, dan Capstone / *Job-Ready*) lengkap dengan deskripsi singkat, fitur utama, dan teknologi yang digunakan. |
| **FR-08** | **Tanya Jawab Lanjutan Multi-turn & Pergantian Fokus** | Pengguna dapat bertanya bebas mengenai karier yang direkomendasikan (mis. perbedaan Top-1 vs Top-2, urutan belajar untuk pemula total, atau tips proyek), mengganti karier aktif ke peringkat ke-2/ke-3 dari sidebar atau chat, mengunduh roadmap dalam format Markdown (`.md`), serta mereset percakapan. |

---

## 8. Arsitektur Teknis & Desain Model NLP

### 8.1 Diagram Alur Sistem
```mermaid
flowchart TD
    U[Pengguna di Streamlit UI] --> I[Input Chat + Riwayat Percakapan]
    I --> A[Agent Orchestrator]
    A --> D{Fase Percakapan?}
    D -- "Profiling / Analisis Minat" --> C[Tool 1: Transformer Multi-class Classifier]
    C --> T{Confidence >= Threshold?}
    T -- "Ya (>= 0.40)" --> KB[Tool 2: Knowledge Base Retriever]
    T -- "Tidak (< 0.40)" --> Q[Agen Ajukan 1-2 Pertanyaan Klarifikasi]
    Q --> U
    KB --> G[Response Generator: LLM Hybrid / Fallback Lokal]
    D -- "Tanya Jawab Lanjutan / Ganti Fokus" --> KB
    G --> O[Output Terstruktur + Chat Response ke Streamlit]
```

### 8.2 Strategi Model NLP agar Akurat & Bagus
1. **Desain Eksperimen Komparasi 3 Generasi Model NLP (Pertanggungjawaban Akademik UAS)**:
   Untuk membuktikan pemilihan model secara ilmiah dan dapat dipertanggungjawabkan pada UAS Akhir NLP, dilakukan komparasi *head-to-head* pada set uji yang sama antara tiga generasi pendekatan:
   - **Baseline 1 (Classic NLP)**: `TF-IDF + Logistic Regression` (representasi *bag-of-words* berbobot untuk mengukur batas bawah klasifikasi leksikal).
   - **Baseline 2 (Baseline Notebook Awal)**: `Zero-shot paraphrase-multilingual-MiniLM-L12-v2 + Cosine Similarity` (pendekatan dari notebook prototipe awal).
   - **Model Utama (Deep Learning / Fine-tuned Pre-trained Transformer)**: `AutoModelForSequenceClassification` untuk 12 kelas karier menggunakan *pure PyTorch training loop* (ringan tanpa dependensi `accelerate`, `max_length = 256` untuk mengatasi pemotongan 128 token pada baseline lama). Kandidat yang dibandingkan mencakup **`indobenchmark/indobert-base-p1`**, **`sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (fine-tuned)**, dan/atau **`xlm-roberta-base`**, lalu dipilih berdasarkan **Macro F1-Score**, **Top-1 Accuracy**, dan **latensi CPU** di Streamlit.
   - Model terbaik akan disimpan ke direktori `models/career_classifier/` untuk dipakai langsung oleh aplikasi Streamlit.
2. **Strategi Dataset Latih & Uji**:
   - Menyusun dataset berlabel seimbang berisi **1.080 sampel utama** (**720 Train / 180 Validation / 180 Test**, rasio seimbang 60/15/15 per kelas × 12 kelas) tanpa kebocoran template antar-split.
   - Variasi wajib dalam dataset:
     - Kalimat formal dan santai/percakapan mahasiswa,
     - Input sangat singkat (kata kunci/frasa pendek seperti *"react, css, desain web"*) hingga paragraf lengkap,
     - Bahasa campuran Indonesia–Inggris (*code-mixing*),
     - Augmentasi *typo* ringan pada data latih (mis. *"mendesaign"*, *"maslaah"*, *"pyton"*),
     - Sampel kategori ambigu / lintas peran dan sampel *out-of-scope* dalam **set uji ketahanan (*robustness test set*)** independen (24 kasus uji) untuk kalibrasi *confidence threshold*.
3. **Benchmarking & Analisis Kesalahan**:
   - Seluruh generasi model dibandingkan menggunakan **Top-1 Accuracy**, **Macro F1-Score**, **Weighted F1-Score**, **Hit@3**, **MRR**, *Confusion Matrix*, *Classification Report* per kelas, serta *Error Analysis* kualitatif.

### 8.3 Skema Basis Pengetahuan (`data/career_knowledge_base.json`)
Setiap dari 12 karier disimpan dalam objek JSON dengan struktur baku agar mudah dibaca oleh sistem maupun di-render di Streamlit:

```json
{
  "id": "frontend_developer",
  "title": "Frontend Developer",
  "onet_reference": "Web Developers (15-1254.00)",
  "summary": "Ringkasan peran dan tanggung jawab harian dalam Bahasa Indonesia.",
  "match_keywords": ["html", "css", "javascript", "react", "ui", "tampilan website"],
  "skills": {
    "fundamental": ["Cara kerja web & HTTP", "HTML5 Semantik", "CSS Layout (Flexbox & Grid)"],
    "technical_and_tools": ["JavaScript (ES6+)", "TypeScript", "React / Vue", "Tailwind CSS", "Git & GitHub", "REST API Integration"],
    "soft_skills": ["Perhatian terhadap detail visual", "Kolaborasi dengan UI/UX & Backend", "Pemecahan masalah"]
  },
  "roadmap": [
    {
      "stage": 1,
      "title": "Fundamental Web & Pemrograman Klien",
      "topics": ["HTML5", "CSS3 & Responsive Design", "Dasar JavaScript & DOM"],
      "outcome": "Mampu membuat halaman web statis responsif dari nol."
    },
    {
      "stage": 2,
      "title": "Menengah / Core Stack Modern",
      "topics": ["Framework React/Vue", "State Management", "Consuming REST API", "Git Workflow"],
      "outcome": "Mampu membangun Single Page Application yang terhubung ke API."
    },
    {
      "stage": 3,
      "title": "Lanjutan & Best Practices",
      "topics": ["TypeScript", "Testing (Vitest/Playwright)", "Web Performance & Accessibility"],
      "outcome": "Kode terstruktur, aman dari regresi, dan cepat diakses."
    },
    {
      "stage": 4,
      "title": "Persiapan Karier & Siap Melamar Kerja",
      "topics": ["Deployment (Vercel/Netlify)", "Optimasi Portfolio GitHub", "Latihan Technical Interview"],
      "outcome": "Memiliki portfolio terdeploy dan siap melamar posisi Junior Frontend."
    }
  ],
  "portfolio_projects": [
    {
      "level": "Pemula",
      "name": "Landing Page Produk Interaktif",
      "description": "Halaman promosi responsif dengan dark mode dan validasi form.",
      "tech_stack": ["HTML", "CSS", "JavaScript"]
    },
    {
      "level": "Menengah",
      "name": "Dashboard Aplikasi Cuaca / Film Berbasis API",
      "description": "Aplikasi pencari dan penyimpan favorit menggunakan public REST API.",
      "tech_stack": ["React", "Tailwind CSS", "REST API"]
    },
    {
      "level": "Capstone (Siap Kerja)",
      "name": "Platform E-Commerce / Task Manager Full-Feature",
      "description": "Aplikasi dengan routing, filter kompleks, keranjang/state, dan unit test.",
      "tech_stack": ["React", "TypeScript", "State Management", "Testing"]
    }
  ],
  "learning_resources": [
    {"name": "MDN Web Docs", "type": "Dokumentasi", "url": "https://developer.mozilla.org"},
    {"name": "Roadmap.sh Frontend", "type": "Panduan Visual", "url": "https://roadmap.sh/frontend"}
  ],
  "faq": [
    {
      "question": "Apakah Frontend Developer harus jago menggambar atau desain dari nol?",
      "answer": "Tidak wajib membuat desain dari nol karena biasanya sudah ada UI/UX Designer, namun kepekaan visual dan pemahaman CSS yang baik sangat membantu."
    }
  ]
}
```

### 8.4 Strategi Layer Agentic & Mode Operasional
Agar sifat **Agent dan Agentic AI** berjalan andal namun tetap terkendali (*grounded* pada model dan basis pengetahuan):
1. **Mode Hybrid (Terpilih — Aktif)**:
   - **Pre-trained Transformer** bertindak sebagai *intent/career classifier* utama (bukan diserahkan penuh ke LLM agar klasifikasi tetap berbasis model NLP yang terukur).
   - **Knowledge Base JSON** menjadi satu-satunya sumber kebenaran (*grounding*) untuk skill, roadmap, proyek, dan sumber belajar agar agen tidak berhalusinasi.
   - **Gemini LLM API** (diintegrasikan melalui REST API standar `requests` menggunakan `GEMINI_API_KEY` dari file `.env` atau input *sidebar* Streamlit) bertindak sebagai *conversational orchestrator* untuk menyusun penjelasan personal yang natural, mengajukan pertanyaan klarifikasi saat skor rendah, dan menjawab pertanyaan lanjutan multi-turn.
2. **Mode Offline / Fallback Lokal (Otomatis)**:
   - Apabila `GEMINI_API_KEY` belum diisi atau terjadi kendala koneksi, sistem otomatis beralih tanpa error ke mode lokal 100% menggunakan template penjelasan berbasis *matched signals* serta pencarian FAQ/topik dari Knowledge Base.

---

## 9. Desain Antarmuka Streamlit (UI/UX Specification)

### 9.1 Tata Letak Utama (*Main Area*)
1. **Header Ringkas**: Judul **IT CareerPath Agent**, subjudul singkat fungsi asisten, dan indikator status karier aktif.
2. **Starter Prompts (Saat Chat Kosong)**: 3–4 tombol contoh cepat (termasuk skenario UI/UX + HTML/CSS/JS, Data/SQL/Python, serta Keamanan/Cloud) agar pengguna langsung bisa mencoba dengan 1 klik.
3. **Alur Percakapan (`st.chat_message`)**:
   - Menampilkan pesan pengguna dan balasan agen secara kronologis.
   - Saat rekomendasi utama muncul, tampilkan **Kartu Hasil Terstruktur (`st.tabs`)** di dalam atau tepat di bawah respons agen:
     - **Tab 1 — Ringkasan & Alasan**: Top-3 rekomendasi, skor kecocokan, dan alasan personal.
     - **Tab 2 — Skill & Tech Stack**: Pengelompokan Fundamental, Teknis/Tools, dan Soft Skills.
     - **Tab 3 — Roadmap Belajar**: Tampilan 4 tahap bertahap (*step-by-step* expander/timeline) beserta sumber belajar.
     - **Tab 4 — Proyek Portfolio**: Kartu proyek Pemula, Menengah, dan Capstone.
4. **Input Chat (`st.chat_input`)**: Selalu aktif untuk memasukkan minat awal, menjawab pertanyaan klarifikasi agen, maupun mengajukan pertanyaan lanjutan.

### 9.2 Panel Samping (*Sidebar*)
- **Ringkasan Profil & Top-3 Rekomendasi**: Progress bar probabilitas Top-3 karier hasil klasifikasi.
- **Pemilih Karier Aktif (`st.selectbox` / `st.radio`)**: Memungkinkan pengguna beralih melihat detail/roadmap untuk rekomendasi peringkat 2 atau 3, sekaligus mengupdate konteks diskusi chatbot.
- **Ekspor Roadmap (`st.download_button`)**: Mengunduh rangkuman rekomendasi, skill, roadmap, dan ide proyek karier aktif dalam format `.md`.
- **Kontrol Sesi & Mode**: Tombol **Mulai Ulang Percakapan** dan indikator mode agen aktif (*Hybrid LLM* vs *Offline Lokal*).

---

## 10. Struktur Direktori Proyek Target

```text
chatbot-nlp/
├── app.py                          # Entry point antarmuka chatbot Streamlit
├── PRD.md                          # Dokumen Product Requirements Document ini
├── requirements.txt                # Daftar dependensi Python (streamlit, transformers, torch, dll.)
├── .env.example                    # Contoh konfigurasi opsional API key (untuk mode Hybrid)
├── IT_CareerPath_Agent (3).ipynb   # Notebook baseline awal (arsip/referensi pembanding)
├── data/
│   ├── career_knowledge_base.json  # Basis pengetahuan 12 karier IT berbahasa Indonesia
│   ├── dataset_train.csv           # Dataset latih berlabel untuk fine-tuning
│   └── dataset_eval.csv            # Dataset validasi & uji (termasuk kasus robustness)
├── models/
│   └── career_classifier/          # Model Pre-trained Transformer hasil fine-tuning + tokenizer
├── notebooks/
│   └── train_and_evaluate.ipynb    # Eksperimen fine-tuning, komparasi baseline & error analysis
└── src/
    ├── __init__.py
    ├── classifier.py               # Wrapper inferensi model Transformer, Top-K & confidence threshold
    ├── knowledge_base.py           # Loader, formatter, dan retriever data career_knowledge_base.json
    └── agent.py                    # State machine agentic, klarifikasi, alasan personal & multi-turn Q&A
```

---

## 11. Tahapan Pengembangan (Milestones / Delivery Roadmap)

| Fase | Nama Fase | Aktivitas Utama | Output / Kriteria Selesai |
| :---: | :--- | :--- | :--- |
| **Fase 1** | **Data & Knowledge Base** | Finalisasi 12 kelas karier; menyusun dataset latih & uji berlabel (variasi gaya bahasa + typo + *out-of-scope*); menyusun `career_knowledge_base.json`. | `dataset_train.csv`, `dataset_eval.csv`, dan `career_knowledge_base.json` lengkap untuk 12 kelas. |
| **Fase 2** | **Training & Evaluasi Model NLP** | *Fine-tuning* Pre-trained Transformer (`indobert` / `xlm-roberta` / `e5` benchmark); evaluasi vs baseline `MiniLM` lama; *error analysis* & penyetelan *threshold*. | Notebook `train_and_evaluate.ipynb`, model tersimpan di `models/career_classifier/`, target F1 ≥ 85% & Hit@3 ≥ 96% tercapai. |
| **Fase 3** | **Core Agent & Integrasi KB** | Implementasi `src/classifier.py`, `src/knowledge_base.py`, dan `src/agent.py` (alur klarifikasi, alasan personal, roadmap, portfolio, dan tanya jawab lanjutan + mode fallback). | Unit/integration test modul inti berjalan tanpa error dan semua skenario alur agen teruji. |
| **Fase 4** | **Streamlit UI & Uji End-to-End** | Membangun `app.py` (chat UI, tabs hasil, sidebar, export `.md`, `@st.cache_resource`), uji fungsional skenario lengkap, dan dokumentasi `README.md`. | Aplikasi Streamlit berjalan lancar (`streamlit run app.py`) dan seluruh kebutuhan `FR-01` s.d. `FR-08` terpenuhi. |

---

## 12. Keputusan Desain Final (Terkunci) & Checklist UAS NLP

### 12.1 Keputusan Desain Final
1. **Mode Operasional — Mode Hybrid**: Menggabungkan **Fine-tuned Pre-trained Transformer** sebagai mesin klasifikasi utama, **Knowledge Base JSON** sebagai sumber fakta terstruktur, dan **Gemini LLM API** (via REST `requests`) untuk percakapan personal/multi-turn dengan *fallback* lokal otomatis.
2. **Taksonomi Karier — 12 Kategori Karier IT Modern**: Menggunakan seluruh 12 kelas karier terstruktur pada Bagian 6 (mencakup pemisahan Frontend/Backend/Full-Stack/UI-UX/Mobile, jalur Data & AI, QA, Cybersecurity, serta DevOps/Cloud).
3. **Konteks Proyek — Tugas UAS Akhir NLP**: Menekankan ketepatan metodologi NLP, eksperimen komparasi model yang terukur, analisis tokenisasi dan kesalahan, serta implementasi aplikasi chatbot **Streamlit** yang dapat dijalankan dan dipertanggungjawabkan secara akademik.

### 12.2 Checklist Pertanggungjawaban Akademik UAS NLP
1. **Exploratory Data Analysis (EDA) & Preprocessing**: Distribusi kelas, distribusi panjang kata/token, dan normalisasi teks yang tepat untuk Transformer.
2. **Analisis Tokenisasi Subword**: Inspeksi *WordPiece / SentencePiece* pada kalimat Bahasa Indonesia yang bercampur istilah teknis IT.
3. **Komparasi 3 Generasi Model NLP**: Eksperimen kuantitatif membandingkan `TF-IDF + Logistic Regression` vs `Zero-shot MiniLM` vs `Fine-tuned Pre-trained Transformer`.
4. **Evaluasi Kuantitatif & Error Analysis**: Top-1 Accuracy, Macro/Weighted F1-Score, Hit@3, MRR, Confusion Matrix, kurva training/validasi, serta bedah kasus kesalahan prediksi.
5. **Uji Ketahanan (*Robustness Testing*)**: Pengujian pada input *typo*, bahasa santai mahasiswa, kata kunci sangat singkat, minat ganda, dan deteksi *out-of-scope* melalui *confidence threshold*.
6. **Implementasi End-to-End di Streamlit**: Model terbaik di-load langsung pada antarmuka chatbot interaktif untuk mendemonstrasikan seluruh 6 output utama secara nyata.
