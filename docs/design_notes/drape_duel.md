# One-Page Design Note: `drape_duel` (Flag Off: `"drape_duel": false`)

> **Status:** Optional post-R2.2 design note only (`config/features.json -> "drape_duel": false`). Do not implement until all Section 9 gates and live device checks are green.

## 1. User Problem & Goal
Buyers sharing their shortlist with a sister or friend (or reviewing two close seasons on their phone) want a quick, side-by-side animated `9:16` visual flip between Season A and Season B without uploading their selfie to any server or third-party video API.

## 2. Proposed On-Device Architecture
- **100% Client-Side Canvas + `MediaRecorder` Pipeline:**
  - Renders a `720 x 1280` (`9:16`) `<canvas>` at `30 fps` for `4.0 seconds` (`120` frames):
    - `0.0–1.8 s`: Season A 6-swatch collar wheel + label (`Season A · Core Shades`).
    - `1.8–2.2 s`: Smooth vertical wipe transition (`prefers-reduced-motion: reduce` switches to an instant cut).
    - `2.2–4.0 s`: Season B 6-swatch collar wheel + label (`Season B · Core Shades`).
  - Subtle bottom-corner footer watermark (`Capsule Glow Studio · Daylight Shortlist`) in `#4A423B` on `#FAF7F2`.
- **Universal WebKit / Fallback Strategy:**
  - Primary: `canvas.captureStream(30)` -> `MediaRecorder` (`video/mp4` on Safari 16+, `video/webm` on Chromium/Firefox).
  - Automatic Fallback: If `MediaRecorder` or `captureStream` is unsupported (e.g., restricted iOS in-app WebView), automatically export a crisp 2-panel `1080 x 1920` side-by-side PNG comparison image so the button never fails.

## 3. Privacy, Performance & Wording Guardrails
- **Zero network / zero storage:** Recorded `Blob` lives strictly in volatile RAM and is revoked via `URL.revokeObjectURL()` 60 seconds after download; never written to `localStorage` or IndexedDB.
- **CPU/Memory budget:** Capped at `720p` and `4 seconds` (`< 3.5 MB` peak buffer, `< 1.8 s` encode time on mid-range mobile).
- **Wording:** Label strictly as `"Compare Drapes Clip"`—never `"Before / After"` or `"Good vs. Bad"`.
