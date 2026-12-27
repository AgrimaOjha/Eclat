# ÉCLAT — Sound Intelligence 🎧

<p align="center">
  <strong>An AI-powered audio intelligence platform for understanding how recordings sound — acoustically and perceptually.</strong>
</p>

<p align="center">
  <a href="https://eclat-phi-seven.vercel.app">Live Demo</a> •
  <a href="https://github.com/AgrimaOjha/Eclat">GitHub Repository</a>
</p>

---

## Overview

**ÉCLAT** is a full-stack AI-powered sound intelligence platform that compares two audio recordings through two complementary approaches:

- **Acoustic Analysis:** Examines measurable audio characteristics, including frequency patterns, spectral similarity, signal levels and extracted audio features.
- **Perceptual Analysis:** Uses the LAION CLAP model to generate audio embeddings and estimate semantic similarity between recordings using cosine similarity.

By combining traditional digital signal processing with deep-learning-based audio representations, ÉCLAT offers a richer perspective on audio similarity.

## Key Features

### 1. Acoustic Comparison
- Frequency-domain analysis of audio recordings.
- Spectral shape similarity analysis.
- Signal-level comparison.
- Audio feature extraction.
- Visual comparison of acoustic characteristics.

### 2. AI-Powered Perceptual Comparison
- Integration with `laion/clap-htsat-unfused`.
- 512-dimensional audio embeddings.
- Cosine similarity-based comparison.
- Model-powered assessment of perceptual audio similarity.

### 3. Interactive Analysis Dashboard
- Upload and compare two WAV recordings.
- Separate acoustic and perceptual analysis results.
- Dedicated comparison views.
- Clear presentation of analysis metrics.

## How It Works

ÉCLAT uses two independent analysis pipelines.

```mermaid
flowchart TD
    A[Upload Audio A and Audio B] --> B[Next.js Frontend]
    B --> C[Next.js API Routes]
    C --> D[FastAPI Backend]

    D --> E[Acoustic Analysis]
    D --> F[Perceptual Analysis]

    E --> G[Signal Processing Results]
    F --> H[Hugging Face CLAP Inference]
    H --> I[Audio Embeddings]
    I --> J[Cosine Similarity]

    G --> K[Comparison Dashboard]
    J --> K
```

### Acoustic Pipeline

The acoustic pipeline processes the uploaded recordings to extract and compare measurable signal characteristics, including frequency-domain information and spectral features.

### Perceptual Pipeline

The perceptual pipeline uses the **LAION CLAP (Contrastive Language-Audio Pretraining)** model.

1. Audio recordings are submitted to the FastAPI backend.
2. The backend communicates with the deployed Hugging Face inference service.
3. CLAP generates audio embeddings.
4. Cosine similarity is calculated between the embeddings.
5. The resulting perceptual comparison is returned to the frontend.

**Note:** Cosine similarity is a model-based similarity measure, not a percentage of identical audio content.

## Tech Stack

| Layer | Technologies |
|---|---|
| Frontend | Next.js, React, TypeScript |
| Backend | Python, FastAPI |
| Audio Intelligence | Digital Signal Processing, CLAP |
| ML Model | LAION CLAP HTSAT Unfused |
| Model Hosting | Hugging Face Spaces |
| Backend Hosting | Render |
| Frontend Hosting | Vercel |
| Version Control | Git, GitHub |

## 📁 Project Structure

```text
Eclat/
│
├── apps/
│   └── web/
│       └── src/
│           └── app/
│               ├── api/
│               │   ├── compare/
│               │   └── perceptual-compare/
│               ├── AcousticLab.tsx
│               ├── SpectrumComparison.tsx
│               └── lab/
│
├── services/
│   └── api/
│       └── app/
│           ├── main.py
│           └── perceptual.py
│
└── README.md
```

*The structure above highlights the principal application components; additional project files and configuration are omitted.*

## Live Deployment

| Component | Deployment |
|---|---|
| Web Application | [Vercel](https://eclat-phi-seven.vercel.app) |
| FastAPI Backend | [Render](https://eclat-yjh5.onrender.com) |
| CLAP Inference Service | [Hugging Face Space](https://huggingface.co/spaces/Agriiii/eclat-perceptual-engine) |

## ⚙️ Local Setup

### Prerequisites

- Node.js and npm
- Python 3.10+
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/AgrimaOjha/Eclat.git
cd Eclat
```

### 2. Set Up the Frontend

```bash
cd apps/web
npm install
```

Create a `.env.local` file:

```env
ECLAT_API_URL=http://127.0.0.1:8000
```

Start the development server:

```bash
npm run dev
```

Frontend: `http://localhost:3000`

### 3. Set Up the Backend

Open another terminal:

```bash
cd services
python -m venv .venv
```

Activate the virtual environment:

**macOS / Linux**
```bash
source .venv/bin/activate
```

Install the backend package:

```bash
pip install -e .
```

Start FastAPI:

```bash
cd api
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Backend: `http://127.0.0.1:8000`

API health check: `http://127.0.0.1:8000/health`

*The perceptual comparison pipeline also requires a configured Hugging Face inference service and its required server-side credentials. Keep credentials in deployment environment variables; never commit tokens to GitHub.*

## API Endpoints

| Endpoint | Method | Purpose |
|---|---|---|
| `/health` | GET | Backend health check |
| `/compare` | POST | Acoustic audio comparison |
| `/perceptual-compare` | POST | CLAP-based perceptual comparison |

The comparison endpoints accept two WAV audio files using multipart form data:

- `file_a`
- `file_b`

## Technical Highlights

- Combines digital signal processing with deep learning.
- Uses audio embeddings for perceptual comparison.
- Implements independent analysis pipelines.
- Integrates multiple independently deployed services.
- Uses API proxy routes to connect the frontend and backend.
- Separates model inference from the main backend to support lightweight deployment.

## Future Improvements

- Support for additional audio formats.
- More advanced audio similarity metrics.
- Visual embedding-space exploration.
- Detailed waveform and spectrogram comparisons.
- Batch audio comparison.
- Expanded audio classification and retrieval capabilities.

## Author

**Agrima Ojha**

B.Tech — Computer Science & Artificial Intelligence

- GitHub: [@AgrimaOjha](https://github.com/AgrimaOjha)
- Portfolio: [Visit Portfolio](https://agrima-ojha2024.chatgpt.site/)

---

<p align="center">
  <strong>ÉCLAT — Beyond how sound looks. Understanding how sound feels.</strong>
</p>
