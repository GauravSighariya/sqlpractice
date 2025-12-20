# Performance Optimization Plan: SQL Practice Platform

## 1. Frontend Optimization (Critical)
**Current Issue:** The website currently loads Tailwind CSS via a CDN script (`<script src="https://cdn.tailwindcss.com"></script>`). 
**Impact:** This forces the browser to download a large script, parse it, and generate CSS at runtime *on every page load*. This significantly slows down the "First Contentful Paint" and causes high CPU usage on mobile devices.

**Action Plan:**
1.  **Initialize NPM Project**: Create a `package.json` to manage frontend dependencies.
2.  **Install Tailwind CLI**: Install `tailwindcss` locally.
3.  **Configure Tailwind**: Create `tailwind.config.js` to scan your HTML/Python templates for class usage.
4.  **Build CSS**: Generate a static `static/css/styles.css` file containing *only* the used CSS.
5.  **Update Templates**: Replace the CDN `<script>` with a standard `<link rel="stylesheet" href="/static/css/styles.css">`.
   
## 2. Backend Optimization (FastAPI)
**Current Issue:** 
- The application reads SQL schema files (e.g., `hospital.sql`) from the disk on *every* request to the editor page (`/`).
- No compression is enabled for network responses.

**Action Plan:**
1.  **Implement Caching**: Use `@lru_cache` for schema loading functions so files are read only once.
2.  **Enable Gzip Compression**: Add `GZipMiddleware` to FastAPI. This reduces the size of HTML/JSON responses by ~70%, strictly speeding up transfer times on slow networks.
3.  **Optimize Static Files**: Ensure static files (`/static`) are served with proper cache-control headers.

## 3. Resource Loading
**Current Issue:** Multiple external blocking resources (Google Fonts, Font Awesome).
**Action Plan:**
1.  **Preconnect**: We have already added `<link rel="preconnect">` tags (Good!).
2.  **Self-host Fonts (Optional)**: If speed is still an issue, downloading Google Fonts to `/static` eliminates external DNS lookups.

## Implementation Steps (Priority Order)
1.  **Setup Node.js environment & Build Tailwind CSS** (Highest Impact)
2.  **Enable Gzip & Backend Caching** (Quick Win)
3.  **Verify & Test Scores**

---
**Status**: Awaiting User Approval to begin Step 1.
