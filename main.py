import embedding_search as e
from extract_and_chunk import extract , sliding_window

text = extract("1.pdf")
window_size = 1000
overlap_size = 200
chunks = sliding_window(text, window_size, overlap_size)

print(f"Total Chunks: {len(chunks)}")
print("chunking done")  

vectors = e.embed_chunks(chunks)
index = e.build_faiss_index(vectors)
e.save_faiss_index(index)

query = "What does the contract say about arbitration?"
results = e.search_faiss(query, chunks, index)
print("embedding and searching done!")

print(e.answer_query_with_context(query , chunks , True))