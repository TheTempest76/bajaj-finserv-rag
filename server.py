from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
import embedding_search as e
from extract_and_chunk import extract , sliding_window

app = FastAPI(title="LLM Query API")

# Bearer token auth
security = HTTPBearer()
VALID_TOKENS = {"926344ca505910f06ad9291fea904c3e6a5bb13c705b2287b8b8de36e2a870e9"}  # Replace with real token(s) or env var

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    if token not in VALID_TOKENS:
        raise HTTPException(status_code=403, detail="Invalid token")

# Request schema
class QueryRequest(BaseModel):
    query: str

# Load FAISS & chunks once
index, all_chunks = e.load_faiss_index("index.faiss", "chunks.pkl")

@app.post("/run")
async def query_endpoint(request: QueryRequest, _: HTTPAuthorizationCredentials = Depends(verify_token)):
    top_chunks = e.search_faiss(request.query, all_chunks, index, top_k=5)
    response = e.answer_query_with_context(request.query, top_chunks)
    return {"response": response}

# Health check
@app.get("/")
async def root():
    return {"status": "LLM API running"}
