# **System Design Overview — Scalable AI Pipeline for Converting Recurring Meeting Notes into Training Modules**

## **1\. Purpose of the System**

This system ingests large, unstructured meeting notes (including multi-megabyte transcripts such as city council meetings), detects recurring themes, and automatically converts them into reusable learning assets such as:

* Tutorials  
* FAQs  
* How-to guides  
* Role-based learning paths  
* Versioned modules tied to project \+ role

It is designed to scale from small internal team meetings to enterprise-level, multi-year institutional archives containing **gigabytes of transcripts**.

## 

## **2\. High-Level Architecture**

### **A. Ingestion Layer**

* Reads CSV files or folders containing meeting notes.  
* Supports batch ingestion.  
* Maps each row to a structured format:  
  **project\_id → role → meeting\_date → content**.  
* Sends batched rows to the FastAPI backend.

### **B. Storage Layer**

* SQLModel \+ SQLite (or PostgreSQL when scaling).  
* Stores:  
  * Meeting notes  
  * Summaries  
  * Versioned training modules  
  * Topic mapping  
  * Role–project associations

### **C. AI Processing Layer (Agno Agents)**

Three specialized agents handle the entire workflow:

#### **1\. Summarizer Agent (Chunk Reducer)**

* Breaks extremely long transcripts into **200KB safe chunks (\~30k tokens)**.  
* Summarizes each chunk into dense, information-rich text.  
* Prevents API context overflow (keeps within 128k token limits).  
* Produces a final combined summary suitable for module generation.

#### **2\. Training Module Generator Agent**

* Takes the combined summary as input.  
* Outputs strict JSON using JSONOutput (no conversational drift).  
* Generates:  
  * Topics  
  * Titles  
  * Module types  
  * Markdown-formatted instructional content

#### **3\. Memory \+ Versioning Engine**

* Uses Agno session memory and system metadata.  
* Ensures:  
  * Latest module per topic is marked active  
  * Older versions preserved for historical reference  
  * Re-regeneration is supported

## **3\. Scalable Processing Pipeline (Map → Reduce → Generate)**

The pipeline follows a distributed-ready architecture similar to LlamaIndex and enterprise document summarizers:

### **Step 1 — Map**

Break large text into manageable **200KB chunks**.

Each chunk gets processed independently by the summarizer.

### **Step 2 — Reduce**

Combine all chunk summaries into a single compact representation.

This compresses tens of thousands of tokens into a few thousand tokens.

### **Step 3 — Generate**

The reduced summary feeds into the training-module generator, which outputs:

* Standardized JSON  
* Clean Markdown modules  
* Multiple module types in one call  
* Versioned storage in the database

This design ensures **constant-time LLM workloads**, independent of the size of original transcripts.

## **4\. Why the Design Scales**

* ### **Handles Gigabytes of Notes**

Because only summaries (not raw transcripts) reach the training agent, the model never sees more than \~5k tokens.

* ### **Bounded LLM Cost**

Instead of sending a 10MB transcript, the system sends \~4KB summary text.

* ### **Fault-Tolerant**

Chunking ensures long meetings, repeated text, and ASR noise never break the pipeline.

* ### **Modular and Maintainable**

Components are separated into:

* /agents  
* /services  
* /api  
* /models

making upgrades and replacements easy.

* ### **Model-Agnostic**

Works with:

* GPT-4o / 4o-mini  
* Claude  
* Mistral Large  
* Local LLMs using Agno wrappers

Because everything depends on summary \+ JSON output, not model context sizes.

* ### **Real-Time Regeneration \+ Versioning**

New uploads automatically:

* Identify whether modules must be regenerated  
* Store new versions without overwriting previous work  
* Update “latest module” flags

## **5\. Deployment \+ Scaling Options**

### **Local Dev**

uvicorn app.main:app \--reload \--host 0.0.0.0 \--port 8000

python ingest\_folder.py

### **Production**

* Deploy API as:  
  * Docker container  
  * Fly.io / Render  
  * AWS ECS / Lambda \+ API Gateway  
* Switch SQLite → PostgreSQL  
* Optional: Add background workers (Celery/RQ)

### **Enterprise Scale**

Add:

* S3 / GCS storage  
* Distributed summarization  
* Vector search for cross-meeting theme detection  
* Cron-based updates for new notes

# **6\. Summary**

This system transforms large-scale, recurring meeting transcripts into structured, versioned training modules using a scalable **map–reduce–generate** LLM pipeline.

It is architected for:

* Resilient ingestion  
* Extremely large input files  
* Low-cost AI processing  
* High-quality structured output  
* Safe JSON generation  
* Long-term maintainability

Perfect for:

* City councils  
* Corporate knowledge management  
* Compliance / policy teams  
* Customer operations  
* Any domain with repeat meetings and training needs

