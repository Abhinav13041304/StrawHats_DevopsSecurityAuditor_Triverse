# SecureShip — FRONTEND Implementation Plan

## Stack: React 18 + Vite + Vanilla CSS
## Backend API: http://localhost:8000

---

## FOLDER STRUCTURE

```
frontend/
├── index.html
├── package.json
├── vite.config.js
├── public/
│   └── favicon.svg
├── src/
│   ├── main.jsx
│   ├── App.jsx
│   ├── index.css
│   ├── utils/
│   │   └── api.js
│   └── components/
│       ├── Header.jsx
│       ├── ScanInput.jsx
│       ├── ScanProgress.jsx
│       ├── Dashboard.jsx
│       ├── RiskGauge.jsx
│       ├── StatsBar.jsx
│       ├── CategoryBreakdown.jsx
│       ├── FindingsPanel.jsx
│       └── FindingCard.jsx
```

---

## SETUP

```bash
npx -y create-vite@latest ./ -- --template react
npm install
```

---

## FILE: src/index.css — DESIGN SYSTEM

### Color Tokens:
```css
:root {
  --bg-primary: #0a0e1a;
  --bg-secondary: #111827;
  --bg-card: rgba(17, 24, 39, 0.8);
  --bg-card-hover: rgba(17, 24, 39, 0.95);
  --border: rgba(0, 240, 255, 0.12);
  --border-hover: rgba(0, 240, 255, 0.3);
  --text-primary: #e0e6f0;
  --text-secondary: #8892b0;
  --text-muted: #5a6688;
  --accent-cyan: #00f0ff;
  --accent-purple: #7b61ff;
  --severity-critical: #ff3366;
  --severity-high: #ff6b35;
  --severity-medium: #ffaa00;
  --severity-low: #00ff88;
  --success: #00ff88;
  --font: 'Inter', -apple-system, sans-serif;
}
```

### Global Styles:
- Body: bg-primary, font family Inter (import from Google Fonts in index.html)
- All cards: bg-card with backdrop-filter: blur(12px), border 1px solid var(--border), border-radius 12px
- Scrollbar: thin, thumb color accent-cyan at 20% opacity
- Smooth transitions on everything: `transition: all 0.3s ease`

### Animations to define:
```css
@keyframes pulse-glow {
  0%, 100% { box-shadow: 0 0 5px var(--accent-cyan); }
  50% { box-shadow: 0 0 20px var(--accent-cyan), 0 0 40px rgba(0,240,255,0.2); }
}
@keyframes scan-line {
  0% { transform: translateY(-100%); }
  100% { transform: translateY(100vh); }
}
@keyframes fade-in-up {
  from { opacity: 0; transform: translateY(20px); }
  to { opacity: 1; transform: translateY(0); }
}
@keyframes count-pulse {
  0% { transform: scale(1); }
  50% { transform: scale(1.1); }
  100% { transform: scale(1); }
}
```

---

## FILE: src/utils/api.js

```javascript
const API_BASE = "http://localhost:8000";

export async function scanRepository(repoUrl) {
  const response = await fetch(`${API_BASE}/api/scan`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ repo_url: repoUrl }),
  });
  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || "Scan failed");
  }
  return response.json();
}
```

---

## FILE: src/App.jsx — MAIN APP

### State:
```javascript
const [scanState, setScanState] = useState("idle"); // "idle" | "scanning" | "results" | "error"
const [scanResults, setScanResults] = useState(null);
const [error, setError] = useState(null);
```

### Flow:
1. **idle** → Show Header + ScanInput
2. **scanning** → Show Header + ScanProgress (animated scanning UI)
3. **results** → Show Header + Dashboard (full results)
4. **error** → Show Header + ScanInput with error message

### handleScan function:
```
setScanState("scanning")
try {
  const results = await scanRepository(url)
  setScanResults(results)
  setScanState("results")
} catch(e) {
  setError(e.message)
  setScanState("error")
}
```

### Layout:
- Full viewport height, centered content
- Max-width 1200px, margin auto, padding 20px

---

## FILE: src/components/Header.jsx

- Logo: Shield icon (use Unicode 🛡️ or SVG) + "SecureShip" text
- Subtitle: "DevSecOps Security Auditor"
- Style: flex row, align center, gap 12px
- Logo text: font-size 1.8rem, font-weight 900, gradient text (cyan → purple)
- If scanState is "results", show a "New Scan" button on the right side
- Clicking "New Scan" resets to idle state

---

## FILE: src/components/ScanInput.jsx

### Props: `{ onScan, error }`

### UI:
- Large centered card (max-width 600px, margin auto)
- Title: "Scan a Repository" — font-size 1.5rem, white
- Subtitle: "Paste a public GitHub repository URL to begin security audit"
- Input field: full-width, dark bg, cyan border on focus, placeholder "https://github.com/owner/repo"
- Scan button: full-width, gradient bg (cyan → purple), font-weight 700, hover: scale(1.02) + glow
- If error prop exists, show red error banner below input
- Input validation: must start with "https://github.com/"

---

## FILE: src/components/ScanProgress.jsx

### Props: `{ repoUrl }`

### UI — Animated scanning visualization:
- Center-aligned card with scanning animation
- Show repo name extracted from URL
- Animated progress phases (cycle through these every 2 seconds):
  1. "Cloning repository..." 
  2. "Scanning for exposed secrets..."
  3. "Analyzing code vulnerabilities..."
  4. "Auditing CI/CD configurations..."
  5. "Checking dependency security..."
  6. "Calculating risk score..."
- Each phase: icon + label, with a pulsing dot animation
- A scanning line animation (horizontal line sweeping down)
- Use `useEffect` with `setInterval` to cycle through phases

---

## FILE: src/components/Dashboard.jsx

### Props: `{ results }`

### Layout (CSS Grid):
```
Row 1: [RiskGauge (span 4 cols)] [StatsBar (span 8 cols)]
Row 2: [CategoryBreakdown (span 12 cols)]
Row 3: [FindingsPanel (span 12 cols)]
```

### Additional info at top:
- Repo name (parsed from URL), scan duration, timestamp
- Style: muted text, small font

---

## FILE: src/components/RiskGauge.jsx

### Props: `{ score, level }`

### UI: Animated SVG circular gauge
- SVG circle: radius 80, stroke-width 10
- Background circle: dark gray
- Foreground arc: colored by level (CRITICAL=red, HIGH=orange, MEDIUM=yellow, LOW=green)
- Arc length = (score/100) * circumference
- Center text: the score number (large, bold) + level text below
- Animation: on mount, animate the arc from 0 to target score using CSS transition on stroke-dashoffset
- Glow effect: drop-shadow matching the level color

### SVG technique:
```
circumference = 2 * π * radius
dashoffset = circumference - (score/100) * circumference
```
Apply `stroke-dasharray: circumference` and `stroke-dashoffset: dashoffset` with CSS transition.

---

## FILE: src/components/StatsBar.jsx

### Props: `{ summary }`

### UI: 4 stat cards in a row
- Total Findings (white number)
- Critical (red number + red left border)
- High (orange number + orange left border)
- Medium (yellow number + yellow left border)

### Each card:
- Dark bg, left colored border (4px), padding 16px
- Number: font-size 2rem, font-weight 900
- Label: small muted text below
- Animation: fade-in-up with staggered delay (0.1s, 0.2s, 0.3s, 0.4s)

---

## FILE: src/components/CategoryBreakdown.jsx

### Props: `{ categoryScores }`

### UI: 4 horizontal progress bars
For each category (Secrets, Code Vulnerabilities, CI/CD, Dependencies):
- Label on left
- Horizontal bar: max-width proportional to score (out of 100)
- Bar color: gradient based on score (green→yellow→red)
- Count badge on right
- Animation: bars grow from 0 to target width on mount

---

## FILE: src/components/FindingsPanel.jsx

### Props: `{ findings }`

### State:
- `filterSeverity`: "ALL" | "CRITICAL" | "HIGH" | "MEDIUM" | "LOW"
- `filterCategory`: "ALL" | "secrets" | "code_vulnerabilities" | "cicd" | "dependencies"
- `searchQuery`: string

### UI:
- Title: "Security Findings" with total count badge
- Filter row: severity buttons (pill-shaped, colored) + category dropdown + search input
- Scrollable list of FindingCard components
- Apply filters to findings list before rendering
- If no findings match filters, show "No findings match your filters" message
- Sort: CRITICAL first, then HIGH, MEDIUM, LOW

---

## FILE: src/components/FindingCard.jsx

### Props: `{ finding }`

### State:
- `expanded`: boolean (toggle to show remediation)

### UI:
- Card with left colored border (color = severity color)
- Top row: severity badge (pill, colored bg) + title (bold white) + CWE badge if exists
- Second row: file path + line number (monospace, muted, clickable-looking)
- Code snippet: monospace, dark bg (#0d1117), with syntax highlighting approximation (just colored text)
- Expandable section (click "Show Fix" button): remediation text with green left border
- Hover: border-hover color, slight translateY(-1px)
- Animation: fade-in-up on mount

---

## FILE: index.html

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;700&display=swap" rel="stylesheet">
  <title>SecureShip — DevSecOps Security Auditor</title>
  <meta name="description" content="Scan GitHub repositories for secrets, vulnerabilities, and insecure CI/CD configurations." />
</head>
<body>
  <div id="root"></div>
  <script type="module" src="/src/main.jsx"></script>
</body>
</html>
```

---

## RUNNING THE FRONTEND

```bash
cd frontend
npm install
npm run dev
```

Dev server runs on `http://localhost:5173`.

---

## END-TO-END DEMO FLOW

1. Open `http://localhost:5173` in browser
2. Paste `https://github.com/OWASP/NodeGoat` (known vulnerable repo) or our test repo
3. Click "Scan Repository"
4. Watch scanning animation cycle through phases
5. Dashboard appears with:
   - Risk gauge showing score (e.g., 78 HIGH)
   - Stats cards with finding counts
   - Category bars showing breakdown
   - Scrollable findings list with severity filters
6. Click any finding → expand to see remediation

---

## CREATE A TEST REPO (for reliable demo)

Create a GitHub repo called `secureship-test-target` with these files:

### config.py
```python
AWS_ACCESS_KEY = "AKIAIOSFODNN7EXAMPLE"
AWS_SECRET_KEY = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"
DATABASE_URL = "postgres://admin:password123@db.example.com:5432/mydb"
JWT_SECRET = "super-secret-jwt-key-2024"
DEBUG = True
```

### app.js
```javascript
const query = "SELECT * FROM users WHERE id = " + req.params.id;
document.innerHTML = '<div>' + userInput + '</div>';
const exec = require('child_process').exec;
exec('rm -rf ' + req.body.path);
```

### .github/workflows/deploy.yml
```yaml
on: pull_request_target
permissions: write-all
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@main
      - run: echo ${{ secrets.API_KEY }}
```

### Dockerfile
```dockerfile
FROM node:latest
COPY .env /app/.env
COPY id_rsa /app/id_rsa
```

### package.json
```json
{
  "dependencies": {
    "lodash": "4.17.15",
    "express": "4.17.1",
    "jsonwebtoken": "8.5.1",
    "axios": "0.21.1"
  }
}
```

This test repo will guarantee findings across ALL 4 categories for a perfect demo.
