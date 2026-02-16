# LuminaLib User Experience & Logic Standards

**Status:** Active  
**Focus:** User Experience & Logic  

---

## 1. Service Layer Abstraction

UI components are prohibited from using `fetch` or `axios` directly.  
They must use the **IBookService** interface.

- `getLibrary()`  
  Returns paginated book metadata.

- `getSentimentArc(id)`  
  Returns coordinates for sentiment visualization.

---

## 2. Rendering Strategy

- **SSR (Server-Side Rendering)**  
  Used for the Catalog and Book Detail pages to ensure SEO and fast initial load.

- **Client-Side Rendering**  
  Used for interactive sentiment graphs and real-time search filtering.
