# AI Document Processing System - Pearson Specter Litt

This system is designed to ingest messy legal documents, extract structured information, retrieve relevant evidence, and generate grounded drafts. It also features a feedback loop that learns from operator edits to improve future outputs.

## Setup

1. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Environment Variables:**
   Create a `.env` file in the root directory and add your Google API Key (for Gemini and Embeddings):
   ```
   GOOGLE_API_KEY=your_api_key_here
   ```

3. **External Dependencies:**
   Ensure `poppler` and `tesseract` (optional but recommended for non-PDF images) are installed on your system if you plan to process complex PDFs.
   - Mac: `brew install poppler tesseract`

## Usage

The system is controlled via a CLI tool:

### 1. Ingest a Document
Process a messy PDF and index it for retrieval.
```bash
python -m document_processing.main ingest data/raw/your_document.pdf
```

### 2. Generate a Draft
Retrieve context and generate a grounded draft based on a query.
```bash
python -m document_processing.main draft "Find all termination clauses" --task "Write a summary of termination rights"
```

### 3. Provide Feedback
If an operator edits the draft, capture the changes to improve future generations.
```bash
python -m document_processing.main feedback data/drafts/last_draft.txt data/drafts/edited_draft.txt --rationale "Preferred more formal tone"
```

## Architecture Overview

- **Processor:** Uses Gemini 1.5 Flash Vision to handle OCR and extraction from messy scans.
- **Retriever:** Uses Google Embeddings and ChromaDB for semantic search over document chunks.
- **Generator:** Grounded RAG approach using Gemini 1.5 Flash, incorporating past operator feedback into the prompt (few-shot learning).
- **Feedback Loop:** Persists operator edits and uses them as context for future generation tasks.

## Assumptions & Tradeoffs

- **Gemini for OCR:** We assume the use of Gemini's native multimodal capabilities for OCR, which is significantly more robust than traditional OCR (Tesseract) for noisy inputs.
- **Few-Shot Feedback:** Instead of fine-tuning (which is expensive and requires much data), we use few-shot learning by injecting relevant past edits into the prompt context.
- **Local Storage:** ChromaDB and Feedback JSON are stored locally for simplicity in this assessment.
