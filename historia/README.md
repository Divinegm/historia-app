# Historia — Local Educational AI Tutor

This repository contains Historia, a client-only educational AI tutor.

Available modes (client-side only):

- Direct API mode: the browser calls the model API using a session-provided API key (paste key in UI). CORS or API restrictions may apply.
- Offline mode: client-only, uses embedded local documents for quick answers without any server or API key.

Quick start (client-only):

1. Open `index.html` in your browser.
2. Choose Mode → `Offline` (local docs) or `Direct API` (paste API key via the UI for session use).

Notes and safety:

- Do not paste production API keys into shared environments. The Direct API key is stored only in `sessionStorage` during the browser session.

Files of interest:

- `index.html` — Frontend UI, offline retriever, direct-API mode.
- `docs/` — Local text documents used for offline answers.

If you'd like, I can:
- Add more local documents to improve offline coverage.
- Implement a browser-based embeddings index for better semantic matching.
- Prepare an optional hosted backend or serverless endpoint (not included by default).
 
Progressive Web App & Play Store
-------------------------------

This project now includes PWA support so Historia can be installed on devices and packaged for distribution.

How to test PWA locally:

1. Serve the project (recommended):

```powershell
cd "c:\Users\FLORENCE\OneDrive\Desktop\historia app\historia"
python -m http.server 8000
```

2. Open `http://localhost:8000/index.html` in Chrome/Edge.
3. You should be prompted to "Install" the app or see an install icon in the address bar. The Service Worker (`sw.js`) enables offline caching.

Packaging for Google Play (overview):

1. Create a PWA-ready site and ensure HTTPS hosting.
2. Install Bubblewrap (requires Node.js):

```bash
npm install -g @bubblewrap/cli
```

3. Initialize a TWA (Trusted Web Activity):

```bash
bubblewrap init --manifest https://your-public-site.com/manifest.json
```

4. Build and sign the Android App Bundle (AAB):

```bash
bubblewrap build
```

5. Upload the resulting `.aab` to Google Play Console.

Requirements: Android SDK, Java JDK, and an HTTPS-hosted PWA are required for Play Store publishing. I can help with step-by-step Bubblewrap setup and signing if you want.

