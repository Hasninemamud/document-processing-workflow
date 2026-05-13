# Architecture Overview: Pearson Specter Litt AI Workflow

## 1. Document Processing (Ingestion)
The system addresses the "messy input" requirement by leveraging **Gemini 1.5 Flash's multimodal capabilities**. 
- **Workflow:** PDF -> Page-wise Image Conversion -> Gemini Vision OCR -> Structured Extraction.
- **Rationale:** Traditional OCR fails on handwriting and low-res scans. LLM-based vision models can interpret context and correct errors during extraction.

## 2. Grounded Retrieval (RAG)
To ensure generation is anchored in source material:
- **Embeddings:** `models/embedding-001` (Google Embeddings).
- **Vector Store:** `ChromaDB` (Local persistence).
- **Retrieval:** Semantic similarity search with metadata tracking (page numbers, source files).

## 3. Draft Generation
- **Strategy:** Retrieval-Augmented Generation (RAG).
- **Grounding:** The prompt explicitly instructs the LLM to use *only* provided context and provides a structure for citations.
- **Model:** Gemini 1.5 Flash.

## 4. Improvement Loop (Learning from Edits)
The system implements a **Few-Shot Feedback Mechanism**:
- **Capture:** Edits are stored as triples (Original, Edited, Rationale).
- **Learning:** The system retrieves the most recent/relevant edits and injects them into the prompt for the next draft.
- **Result:** The model learns the "Operator Style" (e.g., tone, specific phrasing, formatting preferences) without needing retraining.
