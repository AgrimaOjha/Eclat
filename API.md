# ÉCLAT — API Documentation

**Sound Intelligence Platform**

ÉCLAT exposes REST API endpoints for audio validation, acoustic comparison and AI-powered perceptual comparison.

## 1. Base URL

**Production Backend**

```text
https://eclat-yjh5.onrender.com
```

**Local Development**

```text
http://127.0.0.1:8000
```

## 2. Available Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `/health` | GET | Checks backend health |
| `/compare` | POST | Performs acoustic comparison |
| `/perceptual-compare` | POST | Performs CLAP-based perceptual comparison |

---

## 3. Health Check

Checks whether the FastAPI backend is operational.

**Request**

```http
GET /health
```

**Example Response**

```json
{
  "status": "healthy",
  "service": "eclat-api"
}
```

---

## 4. Acoustic Comparison

Compares two audio recordings using the acoustic analysis pipeline.

**Endpoint**

```http
POST /compare
```

**Content-Type**

```text
multipart/form-data
```

### Request Parameters

| Parameter | Type | Description |
|---|---|---|
| `file_a` | File | First WAV recording |
| `file_b` | File | Second WAV recording |

### Example Request

```bash
curl -X POST \
  https://eclat-yjh5.onrender.com/compare \
  -F "file_a=@recording_a.wav" \
  -F "file_b=@recording_b.wav"
```

### Response

Returns a structured JSON response containing the uploaded filenames and acoustic analysis results.

```json
{
  "status": "success",
  "filenames": {
    "track_a": "recording_a.wav",
    "track_b": "recording_b.wav"
  },
  "result": {}
}
```

The contents of `result` depend on the acoustic analysis implementation.

---

## 5. Perceptual Audio Comparison

Uses the LAION CLAP model to compare learned audio representations.

**Endpoint**

```http
POST /perceptual-compare
```

**Content-Type**

```text
multipart/form-data
```

### Request Parameters

| Parameter | Type | Description |
|---|---|---|
| `file_a` | File | First WAV recording |
| `file_b` | File | Second WAV recording |

### Example Request

```bash
curl -X POST \
  https://eclat-yjh5.onrender.com/perceptual-compare \
  -F "file_a=@recording_a.wav" \
  -F "file_b=@recording_b.wav"
```

### Example Response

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

*The similarity value above is illustrative. Actual results depend on the uploaded recordings.*

### Understanding the Similarity Score

The perceptual comparison uses cosine similarity between audio embeddings.

- The model produces a 512-dimensional embedding representation.
- Cosine similarity measures the alignment between the two embedding vectors.
- A higher score indicates greater similarity in the learned representation.

**Important:** This score is not a percentage of identical audio content or a calibrated measure of human perception.

---

## 6. Frontend API Routes

The Next.js application uses API proxy routes to communicate with the FastAPI backend.

| Frontend Route | Backend Route |
|---|---|
| `/api/compare` | `/compare` |
| `/api/perceptual-compare` | `/perceptual-compare` |

These routes handle request forwarding, file validation and response delivery.

The frontend configures the backend URL through:

```env
ECLAT_API_URL=https://your-backend-url
```

For local development:

```env
ECLAT_API_URL=http://127.0.0.1:8000
```

---

## 7. Validation and Error Handling

The Next.js API proxy routes enforce:

- WAV file validation.
- Non-empty file uploads.
- A maximum upload size of 10 MB per file.
- Backend request timeouts.
- Error handling for unsuccessful backend responses.

The perceptual comparison route uses a longer timeout to accommodate remote model inference.

Possible failure conditions include:

| Condition | Description |
|---|---|
| Invalid file | Uploaded audio is not accepted |
| Empty upload | One or both recordings contain no data |
| File too large | Upload exceeds the configured limit |
| Backend unavailable | FastAPI cannot be reached |
| Inference failure | Remote CLAP service fails |
| Timeout | Analysis does not complete within the configured request limit |

---

## 8. Architecture and Integration

The request lifecycle is:

```text
Client
  |
  v
Next.js API Proxy
  |
  v
FastAPI Backend
  |
  +---- Acoustic Analysis
  |
  +---- Perceptual Analysis
              |
              v
       Hugging Face Space
              |
              v
          CLAP Model
```

The acoustic and perceptual pipelines are independent, allowing their results to be handled separately by the frontend.

---

## 9. Security Considerations

- Keep Hugging Face credentials on the server side.
- Never expose API tokens in frontend code.
- Store deployment credentials in environment variables.
- Validate uploaded files before processing.
- Avoid logging sensitive credentials or unnecessary user data.

---

## 10. Future API Improvements

Potential extensions include:

- Batch audio comparison endpoints.
- Asynchronous analysis jobs.
- Comparison history endpoints.
- Additional audio format support.
- Model evaluation and benchmarking endpoints.
- API authentication and rate limiting.

---

**ÉCLAT — Sound Intelligence**

*Beyond how sound looks. Understanding how sound feels.*
