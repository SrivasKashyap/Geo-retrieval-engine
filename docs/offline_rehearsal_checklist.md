# Offline Rehearsal & Verification Protocol

Use this checklist to verify complete offline sovereignty before SIH demonstration.

## Step 1: Disconnect Network Access
- [ ] Turn off Wi-Fi on dev laptop.
- [ ] Unplug Ethernet / mobile tethering.

## Step 2: Verify Local Vector Search
- [ ] Launch backend: `.\satsearch\Scripts\uvicorn api.main:app`
- [ ] Issue query to API: `curl "http://127.0.0.1:8000/api/search?q=construction"`
- [ ] Verify HTTP 200 response with ranked local tile IDs and similarity scores.

## Step 3: Verify Analyst Workbench UI
- [ ] Launch UI: `cd frontend && npm run dev`
- [ ] Navigate to `http://localhost:5173/` in browser.
- [ ] Perform semantic search and confirm pins render on local tile basemap without API errors.

## Step 4: Lineage & Provenance Trace
- [ ] Verify `PROVENANCE.md` and all top-level `OWNER.md` files are intact in git history.