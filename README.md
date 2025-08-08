# RAG API Server

A FastAPI-based RAG (Retrieval-Augmented Generation) system that processes PDF documents and answers queries using document context.

## Features

- PDF text extraction and chunking
- Semantic search using FAISS
- LLM-powered answer generation with context
- RESTful API with authentication
- Automatic document processing and caching

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Environment Setup

Make sure you have:
- Python 3.8+
- A PDF file named `1.pdf` in the project directory (or specify a different file in the API call)
- Google Generative AI API key configured in `llmthrow.py`

## Running the Server

### Option 1: Using the startup script
```bash
python start_server.py
```

### Option 2: Using uvicorn directly
```bash
python -m uvicorn server:app --reload --host 0.0.0.0 --port 8000
```

The server will start on `http://localhost:8000`

## API Testing

### Health Check
```bash
curl -X GET "http://localhost:8000/"
```

### RAG Query with Multiple Questions
```bash
curl -X POST "http://localhost:8000/hackrx/run" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer 926344ca505910f06ad9291fea904c3e6a5bb13c705b2287b8b8de36e2a870e9" \
  -d '{
    "documents": "https://hackrx.blob.core.windows.net/assets/policy.pdf?sv=2023-01-03&st=2025-07-04T09%3A11%3A24Z&se=2027-07-05T09%3A11%3A00Z&sr=b&sp=r&sig=N4a9OU0w0QXO6AOIBiu4bpl7AXvEZogeT%2FjUHNO7HzQ%3D",
    "questions": [
      "What is the grace period for premium payment under the National Parivar Mediclaim Plus Policy?",
      "What is the waiting period for pre-existing diseases (PED) to be covered?",
      "Does this policy cover maternity expenses, and what are the conditions?"
    ],
    "window_size": 1000,
    "overlap_size": 200
  }'
```

### Full Question Set
```bash
curl -X POST "http://localhost:8000/hackrx/run" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer 926344ca505910f06ad9291fea904c3e6a5bb13c705b2287b8b8de36e2a870e9" \
  -d '{
    "documents": "https://hackrx.blob.core.windows.net/assets/policy.pdf?sv=2023-01-03&st=2025-07-04T09%3A11%3A24Z&se=2027-07-05T09%3A11%3A00Z&sr=b&sp=r&sig=N4a9OU0w0QXO6AOIBiu4bpl7AXvEZogeT%2FjUHNO7HzQ%3D",
    "questions": [
      "What is the grace period for premium payment under the National Parivar Mediclaim Plus Policy?",
      "What is the waiting period for pre-existing diseases (PED) to be covered?",
      "Does this policy cover maternity expenses, and what are the conditions?",
      "What is the waiting period for cataract surgery?",
      "Are the medical expenses for an organ donor covered under this policy?",
      "What is the No Claim Discount (NCD) offered in this policy?",
      "Is there a benefit for preventive health check-ups?",
      "How does the policy define a 'Hospital'?",
      "What is the extent of coverage for AYUSH treatments?",
      "Are there any sub-limits on room rent and ICU charges for Plan A?"
    ]
  }'
```

## API Documentation

Once the server is running, visit:
- **Interactive API Docs**: http://localhost:8000/docs
- **ReDoc Documentation**: http://localhost:8000/redoc

## Deployment

### Local Development
```bash
python start_server.py
```

### Production Deployment

#### Using Docker (Recommended)

1. Create a Dockerfile:
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8000
CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "8000"]
```

2. Build and run:
```bash
docker build -t rag-api .
docker run -p 8000:8000 rag-api
```

#### Using Gunicorn (Production)
```bash
pip install gunicorn
gunicorn server:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

#### Cloud Deployment

**Heroku:**
```bash
# Create Procfile
echo "web: uvicorn server:app --host 0.0.0.0 --port \$PORT" > Procfile

# Deploy
heroku create your-app-name
git push heroku main
```

**Railway:**
```bash
railway login
railway init
railway up
```

**AWS/GCP/Azure:**
- Use the Dockerfile approach
- Deploy to container services (ECS, GKE, AKS)

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/` | Health check |
| POST | `/hackrx/run` | RAG query endpoint for multiple questions |

## Request Format

```json
{
  "documents": "https://example.com/document.pdf",
  "questions": [
    "Question 1?",
    "Question 2?",
    "Question 3?"
  ],
  "window_size": 1000,
  "overlap_size": 200
}
```

## Response Format

```json
{
  "answers": [
    "A grace period of thirty days is provided for premium payment after the due date to renew or continue the policy without losing continuity benefits.",
    "There is a waiting period of thirty-six (36) months of continuous coverage from the first policy inception for pre-existing diseases and their direct complications to be covered.",
    "Yes, the policy covers maternity expenses, including childbirth and lawful medical termination of pregnancy. To be eligible, the female insured person must have been continuously covered for at least 24 months. The benefit is limited to two deliveries or terminations during the policy period."
  ]
}
```

## Authentication

The API uses Bearer token authentication. Include the token in the Authorization header:
```
Authorization: Bearer 926344ca505910f06ad9291fea904c3e6a5bb13c705b2287b8b8de36e2a870e9
```

## Troubleshooting

1. **Import Error**: Make sure all dependencies are installed with `pip install -r requirements.txt`
2. **PDF Not Found**: Ensure the PDF file exists in the project directory
3. **API Key Error**: Configure your Google Generative AI API key in `llmthrow.py`
4. **Port Already in Use**: Change the port in the startup command or kill the existing process

## Project Structure

```
├── server.py              # Main FastAPI application
├── embedding_search.py    # FAISS and embedding functions
├── extract_and_chunk.py  # PDF extraction and chunking
├── llmthrow.py          # LLM integration
├── main.py              # Original RAG implementation
├── requirements.txt      # Python dependencies
├── start_server.py      # Server startup script
└── 1.pdf               # Sample PDF document
``` 