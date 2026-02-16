# LuminaLib: Master Architectural Specification

**Version:** 1.0  
**Status:** Finalized / Contractual  
**Scope:** Full-Stack Intelligent Library System  

---

## 0. Project Vision & Executive Summary

### 0.1 The Mission
LuminaLib is a *content-aware* digital library.  
It moves beyond traditional keyword-based searching by using Local AI (**Llama 3**) to understand the semantic meaning, emotional tone, and conceptual relationships within a book collection.

### 0.2 Minimal Feature Roadmap (MVP)
- **AI Ingestion Pipeline**: Automatic text extraction and vectorization.  
- **Semantic Search**: Discovery based on concepts (e.g., *"Finding hope in adversity"*).  
- **Sentiment Visualization**: A graphical *Emotional Arc* for every book in the system.  
- **Vector Recommendations**: Suggestions based on conceptual similarity rather than metadata.  

---

## 1. Architectural Overview

### 1.1 Philosophy: Clean Architecture (Hexagonal)
The system is built to ensure that business logic remains independent of external tools.  
The **Core** contains the library rules, while the **Adapters** handle the database, the AI model, and the web interface.

### 1.2 System Topology
- **Frontend (LuminaWeb)**: Next.js (React) utilizing Server-Side Rendering (SSR).  
- **Backend (LuminaCore)**: FastAPI (Python) utilizing Dependency Injection (DI).  
- **Intelligence (LuminaBrain)**: Integrated Llama 3 engine.  
- **Persistence (LuminaData)**: PostgreSQL with the pgvector extension.  

---

## 2. Component Specifications

### 2.1 LuminaWeb (Presentation Layer)
- **Responsibilities**: User interaction, data visualization (sentiment graphs), and SSR for SEO.  
- **Contractual Constraint**: UI components must use a Service Layer Abstraction. Components are forbidden from fetching data directly; they must interact via `IBookService` or `IAnalysisService`.  
- **Dependencies**: LuminaCore REST API.  

### 2.2 LuminaCore (Application Layer)
- **Responsibilities**: Orchestrating the ingestion pipeline, managing user sessions, and enforcing business rules.  
- **Contractual Constraint**: Must use Dependency Injection for all infrastructure. The service logic must interact with an interface (e.g., `ILLMProvider`), not a specific implementation.  
- **Code Hygiene**: Strict Pydantic models for request/response validation and 100% type-hint coverage.  

### 2.3 LuminaBrain (Intelligence Layer)
- **Responsibilities**: Text embedding generation and sentiment inference.  
- **The Contract**: Implementation must satisfy the `ILLMProvider` interface:  
  - `generate_embedding(text: str) -> ℝⁿ` (Vector of *n* dimensions).  
  - `analyze_sentiment(text: str) -> Structured JSON (Score/Label)`.  

### 2.4 LuminaData (Persistence Layer)
- **Responsibilities**: Storage of relational metadata and high-dimensional vectors.  
- **Vector Math**: Similarity is calculated using **Cosine Similarity**:  

  

\[
  \text{similarity} = \frac{\mathbf{A} \cdot \mathbf{B}}{\|\mathbf{A}\| \|\mathbf{B}\|}
  \]



---

## 3. Cross-Cutting Concerns

### 3.1 Security & Auth
- **Protocol**: OAuth2 with JWT (JSON Web Tokens).  
- **Persistence**: Tokens stored in HTTP-only cookies to mitigate XSS risks.  

### 3.2 Configuration Management
- **Standard**: 12-Factor App methodology.  
- **Mechanism**: All secrets and environment-specific toggles (e.g., `LLM_MODEL_PATH`) are injected via `.env` and managed by Docker Compose.  

### 3.3 Logging & Monitoring
- **Format**: Structured JSON logging.  
- **Correlation**: Every request must carry an `X-Request-ID` to trace logs across the Frontend and Backend containers.  

---

## 4. Non-Functional Requirements (NFRs)

| Category            | Requirement                                                                 |
|---------------------|------------------------------------------------------------------------------|
| **Operational Maturity** | Docker-first. The entire stack must initialize via `docker-compose up`. |
| **Maintainability** | Decoupled LLM provider. Swapping Llama 3 for another model should require zero changes to business logic. |
| **Scalability**     | Stateless backend. The API layer should be horizontally scalable.            |
| **Performance**     | Vector search results must return in under 200ms for a collection of 10,000 documents. |

---

## 5. Design Rationale & Trade-offs

- **Why Next.js?**  
  SSR is critical for text-heavy library systems to ensure books are indexable and load times are minimized.  

- **Why pgvector?**  
  Storing vectors in the same database as metadata reduces architectural complexity (no need for a separate vector DB like Pinecone).  

- **Why Local Llama 3?**  
  Ensures data privacy and removes external API costs/latencies.  
