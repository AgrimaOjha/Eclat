# ÉCLAT — System Architecture

**Sound Intelligence Platform**

| Property | Details |
|---|---|
| Project | ÉCLAT — Sound Intelligence |
| Architecture | Full-stack, service-oriented application |
| Frontend | Next.js, React, TypeScript |
| Backend | Python, FastAPI |
| Perceptual Model | LAION CLAP — HTSAT Unfused |
| Model Hosting | Hugging Face Spaces |
| Frontend Hosting | Vercel |
| Backend Hosting | Render |

---

## 1. System Overview

ÉCLAT is an AI-powered audio intelligence platform designed to compare two audio recordings through complementary acoustic and perceptual analysis pipelines.

The system combines traditional digital signal processing (DSP) with deep-learning-based audio representations to provide different perspectives on audio similarity.

The architecture consists of three primary layers:

1. **Presentation Layer:** Handles audio uploads, user interactions and visualization of comparison results.
2. **Application Layer:** Validates audio inputs, coordinates analysis requests and manages communication between services.
3. **Intelligence Layer:** Performs acoustic analysis and CLAP-based perceptual comparison.

The frontend and backend are deployed independently, while perceptual inference is handled by a separately hosted Hugging Face service.

## 2. High-Level Architecture

```mermaid
flowchart TB
    U[User]
    FE[Next.js Frontend<br/>Vercel]
    API[Next.js API Proxy Routes]
    BE[FastAPI Backend<br/>Render]

    A[Acoustic Analysis Pipeline]
    P[Perceptual Analysis Pipeline]

    HF[Hugging Face Space]
    CLAP[LAION CLAP Model]

    U --> FE
    FE --> API
    API --> BE

    BE --> A
    BE --> P

    P --> HF
    HF --> CLAP

    A --> BE
    CLAP --> HF
    HF --> BE

    BE --> API
    API --> FE
    FE --> U
```

### Architecture Explanation

The user uploads two WAV recordings through the Next.js interface.

The frontend submits independent requests through its API proxy routes. These requests are forwarded to the FastAPI backend, which coordinates the corresponding analysis pipeline.

- Acoustic requests are processed by the backend's acoustic comparison implementation.
- Perceptual requests are forwarded to the Hugging Face inference service, where the CLAP model generates audio embeddings and supports similarity calculation.

The backend returns structured results to the frontend, where they are presented through dedicated analysis views.

## 3. Technology Stack

### Frontend

**Next.js + React + TypeScript**

Responsibilities:

- Audio file selection and upload.
- Input validation and user feedback.
- Communication with backend API routes.
- Display of acoustic comparison results.
- Display of perceptual similarity results.
- Interactive analysis dashboard.

### Backend

**Python + FastAPI**

Responsibilities:

- Exposing REST API endpoints.
- Receiving and validating uploaded WAV files.
- Coordinating acoustic analysis.
- Communicating with the remote perceptual inference service.
- Returning structured JSON responses.
- Handling backend errors and invalid requests.

### Perceptual Intelligence

**LAION CLAP — `laion/clap-htsat-unfused`**

CLAP (Contrastive Language-Audio Pretraining) provides learned audio representations.

The perceptual pipeline:

1. Receives two audio recordings.
2. Sends them to the deployed inference service.
3. Obtains audio embeddings.
4. Compares the embeddings using cosine similarity.
5. Returns the perceptual comparison result.

The configured embedding representation has 512 dimensions.

The cosine similarity score is a mathematical similarity measure, not a calibrated percentage of human-perceived similarity.

## 4. Application Components

### 4.1 Frontend Components

| Component | Responsibility |
|---|---|
| `AcousticLab.tsx` | Manages audio uploads and comparison requests |
| `SpectrumComparison.tsx` | Presents acoustic and perceptual comparison results |
| `/api/compare` | Proxies acoustic comparison requests |
| `/api/perceptual-compare` | Proxies perceptual comparison requests |

The frontend maintains separate states for acoustic and perceptual results, allowing the two analysis pipelines to report their outcomes independently.

### 4.2 Backend Components

| Component | Responsibility |
|---|---|
| `services/api/app/main.py` | FastAPI application and API endpoints |
| `services/api/app/perceptual.py` | Perceptual comparison integration and inference communication |

The backend exposes separate endpoints for acoustic and perceptual analysis.

### 4.3 External Inference Service

The Hugging Face Space hosts the perceptual inference service.

It allows the main FastAPI backend to communicate with the CLAP model without requiring the model to be loaded into the Render backend process.

This separation helps keep the primary backend lightweight.

## 5. API Architecture

ÉCLAT uses REST endpoints and multipart form-data requests to transfer audio recordings.

### Backend Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `/health` | GET | Checks backend service health |
| `/compare` | POST | Performs acoustic comparison |
| `/perceptual-compare` | POST | Performs CLAP-based perceptual comparison |

### Audio Input Contract

Both comparison endpoints accept two uploaded WAV files:

```text
file_a: Audio recording A
file_b: Audio recording B
```

### Response Structure

The comparison services return structured JSON responses.

A simplified response envelope is:

```json
{
  "status": "success",
  "filenames": {
    "track_a": "recording_a.wav",
    "track_b": "recording_b.wav"
  },
  "result": {
    "model": "laion/clap-htsat-unfused",
    "metric": "cosine_similarity",
    "similarity": 0.929545,
    "embedding_dimensions": 512
  }
}
```

The example above illustrates the perceptual result structure; actual result values depend on the uploaded recordings.

## 6. Data Flow

### 6.1 Audio Upload

1. The user selects two WAV recordings.
2. The frontend validates the selected files.
3. The recordings are prepared using multipart form data.
4. The frontend sends requests to the relevant Next.js API routes.

### 6.2 Acoustic Analysis

1. The `/api/compare` route receives both recordings.
2. The request is forwarded to the FastAPI `/compare` endpoint.
3. The backend performs acoustic comparison.
4. The resulting metrics are returned as JSON.
5. The frontend displays the acoustic analysis.

### 6.3 Perceptual Analysis

1. The `/api/perceptual-compare` route receives both recordings.
2. The request is forwarded to the FastAPI `/perceptual-compare` endpoint.
3. The backend invokes the perceptual comparison integration.
4. The Hugging Face Space performs CLAP-based inference.
5. Audio embeddings are compared using cosine similarity.
6. The result is returned to FastAPI.
7. The frontend displays the perceptual comparison.

### 6.4 Independent Result Handling

The frontend handles the two analysis requests independently.

This prevents a failure in one pipeline from automatically discarding a successful result from the other.

## 7. Deployment Architecture

ÉCLAT uses separate deployment services for its frontend, backend and perceptual inference.

| Service | Platform | Purpose |
|---|---|---|
| Web application | Vercel | Hosts Next.js frontend and API routes |
| Backend API | Render | Hosts FastAPI application |
| Perceptual inference | Hugging Face Spaces | Hosts CLAP inference service |

### Deployment URLs

- **Frontend:** https://eclat-phi-seven.vercel.app
- **Backend:** https://eclat-yjh5.onrender.com
- **Inference service:** https://agriiii-eclat-perceptual-engine.hf.space

### Environment Configuration

The frontend uses:

```env
ECLAT_API_URL=https://your-backend-url
```

The backend requires its inference service configuration and appropriate server-side credentials.

Sensitive credentials must be stored in deployment environment variables and must never be committed to version control.

## 8. Error Handling and Reliability

The application incorporates validation and error-handling mechanisms across its request pipeline.

Important considerations include:

- Rejecting invalid or unsupported audio inputs.
- Handling empty file uploads.
- Enforcing file-size restrictions at the frontend API proxy.
- Returning meaningful API error responses.
- Handling inference-service communication failures.
- Maintaining independent acoustic and perceptual result states.
- Avoiding unnecessary caching of comparison responses.

The Next.js API routes also apply request timeouts to prevent indefinitely pending requests.

## 9. Design Decisions

### Independent Analysis Pipelines

Acoustic and perceptual similarity measure different properties of sound.

Keeping them independent allows users to interpret both results without treating one metric as a replacement for the other.

### Separate Model Inference

Hosting CLAP inference separately avoids loading the model into the main FastAPI backend process.

This supports a more modular deployment architecture.

### API Proxy Layer

Next.js API routes provide a controlled interface between the frontend and backend.

They also centralize request forwarding and input validation.

### Modular Architecture

The frontend, backend and inference service can be developed and deployed independently, making the application easier to extend.

## 10. Future Architecture Improvements

Potential improvements include:

- Audio waveform and spectrogram visualization.
- MFCC-based comparison.
- Dynamic Time Warping for time-aligned audio comparison.
- Batch audio comparison.
- Persistent comparison history.
- Exportable analysis reports.
- Automated API and integration testing.
- Model benchmarking against human similarity judgements.
- Asynchronous job processing for longer inference requests.
- Monitoring, structured logging and performance metrics.

## 11. Conclusion

ÉCLAT demonstrates how traditional signal processing and modern deep-learning techniques can be integrated into a single audio intelligence application.

By separating acoustic analysis, perceptual inference and user-facing visualization, the platform establishes a modular foundation for more advanced audio comparison, analysis and retrieval capabilities.

---

**ÉCLAT — Beyond how sound looks. Understanding how sound feels.**
