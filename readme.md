# Structured Questionnaire Answering Tool

## Industry
FinTech

## Fictional Company

PayNexus Technologies is a fintech SaaS platform providing digital payment infrastructure, real-time fraud detection, and compliance automation tools for small and mid-sized businesses.

---

# Overview

This project is a full-stack AI-powered web application that automates structured questionnaire answering using reference documents as the source of truth.

The system demonstrates:

- User authentication
- Persistent data storage
- Structured workflow from upload to export
- Retrieval-augmented generation (RAG)
- Grounded AI outputs with citations
- Confidence scoring
- Evidence transparency

The application is fully functional end-to-end.

---

# System Architecture

### Backend
- Flask
- SQLAlchemy ORM
- SQLite (persistent storage)

### AI Components
- SentenceTransformers (`all-MiniLM-L6-v2`) for semantic embeddings
- FAISS for vector similarity search
- FLAN-T5 (google/flan-t5-base) for answer generation

---

# End-to-End Workflow

1. User signs up and logs in
2. Uploads a questionnaire document (.txt)
3. Uploads reference documents
4. System parses questionnaire into structured questions
5. Reference documents are chunked and embedded
6. FAISS retrieves relevant content per question
7. LLM generates grounded answers using retrieved context only
8. Each answer includes:
   - Citation
   - Confidence score
   - Evidence snippet
9. User can review and edit answers
10. Structured document export preserves question order

---

# Core Features Implemented

## Phase 1 Requirements

- User authentication (signup/login/logout)
- Persistent database storage
- Structured parsing of questionnaire
- Retrieval-based content grounding
- Citation per answer
- Strict "Not found in references." fallback
- Structured web output view

## Phase 2 Requirements

- Review & edit before export
- Structured downloadable document
- Original question order preserved
- Answers inserted under each question
- Citation included in export

---

# Nice-to-Have Features Implemented

- Confidence score (based on retrieval distance)
- Evidence snippet display
- Coverage summary:
  - Total questions
  - Answered with citation
  - Not found in references

---

# Assumptions

- Questionnaire is provided as text (.txt)
- Reference documents are clean text
- Single-user generation per session
- Citation granularity is document-level
- System runs in a local or lightweight deployment environment

---

# Trade-offs

- SQLite used instead of production-grade DB for simplicity
- Single LLM model (no dynamic routing)
- Basic UI styling (engineering focus over design polish)
- Synchronous generation (no background queue)

---

# Improvements With More Time

- Partial regeneration per selected question
- Version history for answer comparison
- Fine-grained sentence-level citations
- Async processing for scalability
- PDF and spreadsheet parsing
- Dockerized deployment
- Production-ready DB (PostgreSQL)

---

# Demo Credentials

## Demo Access

You can either create a new account using the **Sign Up** page or use the demo credentials below.

Email: testemail@gmail.com 
Password: supersecret123

Note: If the demo credentials do not work, simply create a new account via the Sign Up page.
---

# How to Run Locally

```bash
pip install -r requirements.txt
python run.py
