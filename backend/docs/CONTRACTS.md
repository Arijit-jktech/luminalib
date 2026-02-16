# LuminaLib Implementation Standards

**Status:** Active  
**Focus:** Implementation Standards  

---

## 1. Intelligence Contract (ILLMProvider)

All LLM implementations must satisfy the following Python ABC:

- `generate_embedding(text: str)`  
  Returns a vector of floats.

- `analyze_sentiment(text: str)`  
  Returns a structured JSON object with score and label.

---

## 2. API Standards

- **Versioning**  
  All endpoints prefixed with `/api/v1/`.

- **Persistence**  
  Complex queries must be abstracted into the Repository layer.

- **Similarity Metric**  
  Semantic search will utilize **Cosine Similarity**:

  

\[
  \text{similarity} = \frac{\mathbf{A} \cdot \mathbf{B}}{\|\mathbf{A}\| \|\mathbf{B}\|}
  \]


