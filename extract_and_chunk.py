import pymupdf

def extract(pdf):
    doc = pymupdf.open(pdf) # open a document
    full_text = []
    for page in doc: # iterate the document pages
        text =  page.get_text()
        text = text.replace("\n" , " ")
        full_text.append(text)
    doc.close()
    return "".join(full_text)


def sliding_window(text, window_size, overlap_size):
    """Chunks text using a sliding window approach."""
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + window_size, len(text))  # Ensure we do not go out of bounds
        chunk = text[start:end]
        chunks.append(chunk)
        if end == len(text): #without this one line the code breaks 
            break
        start = end - overlap_size  # Move window by (window_size - overlap_size)
    return chunks



