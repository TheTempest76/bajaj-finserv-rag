from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from embedding_search import embed_chunks, build_faiss_index, save_faiss_index, search_faiss
from extract_and_chunk import extract, sliding_window
from llmthrow import answer_query_with_context
import os

app = FastAPI(title="LLM Query API")

# Bearer token authentication
security = HTTPBearer()
VALID_TOKENS = {"926344ca505910f06ad9291fea904c3e6a5bb13c705b2287b8b8de36e2a870e9"} 

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Verify the bearer token for API authentication"""
    token = credentials.credentials
    if token not in VALID_TOKENS:
        raise HTTPException(status_code=403, detail="Invalid token")

# Request schema for RAG queries
class QueryRequest(BaseModel):
    documents: str  # URL to the PDF document
    questions: list[str]  # List of questions to ask
    window_size: int = 1000   # Default chunk window size
    overlap_size: int = 200    # Default overlap size between chunks

# Global variables to store processed data
index = None
all_chunks = None
processed_pdf = None

def initialize_rag_system(pdf_file: str = "1.pdf", window_size: int = 1000, overlap_size: int = 200):
    """
    Initialize the RAG system by processing PDF and building FAISS index
    
    Args:
        pdf_file: Path to the PDF file to process
        window_size: Size of text chunks
        overlap_size: Overlap between consecutive chunks
    """
    global index, all_chunks, processed_pdf
    
    # Check if we need to reprocess the PDF
    if processed_pdf != pdf_file or index is None or all_chunks is None:
        print(f"Processing PDF: {pdf_file}")
        
        # Extract text from PDF
        text = extract(pdf_file)
        print(f"Text extraction completed for {pdf_file}")
        
        # Create text chunks using sliding window
        all_chunks = sliding_window(text, window_size, overlap_size)
        print(f"Total Chunks created: {len(all_chunks)}")
        
        # Create embeddings for all chunks
        vectors = embed_chunks(all_chunks)
        print("Embeddings created successfully")
        
        # Build FAISS index for similarity search
        index = build_faiss_index(vectors)
        print("FAISS index built successfully")
        
        # Save the index for future use
        save_faiss_index(index)
        print("FAISS index saved")
        
        processed_pdf = pdf_file
        print("RAG system initialization completed!")

@app.post("/hackrx/run")
async def query_endpoint(request: QueryRequest, _: HTTPAuthorizationCredentials = Depends(verify_token)):   
    """
    RAG endpoint that processes multiple questions and returns answers based on document context
    
    Args:
        request: QueryRequest containing the document URL and questions
        _: Bearer token for authentication
    
    Returns:
        JSON response with answers to all questions
    """
    try:
        import requests
        import tempfile
        import os
        
        # Download PDF from URL
        print(f"Downloading PDF from: {request.documents}")
        response = requests.get(request.documents)
        response.raise_for_status()
        
        # Save to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
            tmp_file.write(response.content)
            pdf_path = tmp_file.name
        
        try:
            # Initialize RAG system with downloaded PDF
            initialize_rag_system(
                pdf_file=pdf_path,
                window_size=request.window_size,
                overlap_size=request.overlap_size
            )
            
            # Process each question
            results = []
            for question in request.questions:
                print(f"Processing question: {question}")
                
                # Search for relevant chunks using FAISS
                top_chunks = search_faiss(question, all_chunks, index, top_k=5)
                print(f"Found {len(top_chunks)} relevant chunks for question: {question}")
                
                # Generate answer using LLM with context
                answer = answer_query_with_context(question, top_chunks)
                
                results.append({
                    "question": question,
                    "answer": answer,
                    "chunks_used": len(top_chunks)
                })
            
            # Extract just the answers from the results
            answers = []
            for result in results:
                # Parse the JSON response to extract just the answer
                import json
                try:
                    # Remove the markdown code block formatting
                    answer_text = result["answer"]
                    if answer_text.startswith("```json"):
                        # Extract JSON content
                        json_start = answer_text.find("{")
                        json_end = answer_text.rfind("}") + 1
                        if json_start != -1 and json_end != -1:
                            json_content = answer_text[json_start:json_end]
                            parsed_json = json.loads(json_content)
                            answers.append(parsed_json["answer"])
                        else:
                            answers.append(answer_text)
                    else:
                        answers.append(answer_text)
                except:
                    # If parsing fails, use the raw answer
                    answers.append(result["answer"])
            
            return {
                "answers": answers
            }
            
        finally:
            # Clean up temporary file
            if os.path.exists(pdf_path):
                os.unlink(pdf_path)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")

# Health check endpoint
@app.post("/")
async def root():
    """Health check endpoint to verify API is running"""
    return {"status": "LLM RAG API running", "message": "Use POST /hackrx/run to query the RAG system"}

# Initialize RAG system on startup
@app.on_event("startup")
async def startup_event():
    """Initialize the RAG system when the server starts"""
    print("Initializing RAG system on startup...")
    initialize_rag_system()
    print("RAG system ready!")
