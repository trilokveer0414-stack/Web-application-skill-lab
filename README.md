# Previous Year Question Analyzer

A clean, zero-dependency full-stack web application that analyzes pasted past exam questions to identify the **top five most frequently tested topics**, recurring question patterns, marks weight, year-by-year trends, and prioritized study recommendations.

## Features

- **Top 5 Topic Ranking** — Groups synonymous questions using a multi-domain academic topic ontology (DBMS, Operating Systems, Computer Networks, Data Structures & Algorithms, Software Engineering, AI/ML, Mathematics, Physics, Biology, Economics) plus unsupervised TF/bigram clustering for any other subject (e.g., History, Law, Literature).
- **Flexible Question Parsing** — Accepts numbered lists (`1.`, `Q1.`), bullet points, blank-line separated paragraphs, inline years (`[2023]`), year headers (`--- 2024 ---`), and marks tags (`(10 marks)`, `[5M]`).
- **Custom Syllabus Hints** — Optionally provide your own topic names to prioritize grouping around your syllabus units.
- **Repeated Question Detection** — Automatically highlights near-duplicate or closely rephrased questions across past papers.
- **Interactive SVG Charts** — Horizontal frequency bar chart, question style donut chart, and year-by-year distribution bar chart with zero external chart libraries.
- **File Upload & Drag-and-Drop** — Load `.txt`, `.md`, or `.csv` question banks straight into the analyzer.
- **Local History & Export** — Saves recent reports in `localStorage`, supports light/dark mode, and exports to **Markdown**, **CSV**, **JSON**, or **Print / PDF**.
- **Built-in Input Validation & Security** — Validates payloads, enforces configurable input limits, prevents directory traversal, and keeps secrets strictly in environment variables.

## Tech Stack

- **Backend**: Python 3.9+ standard library (`http.server`, `json`, `re`, `collections`) — zero `pip` packages required.
- **Frontend**: HTML5, CSS3 (custom properties + responsive grid + dark mode + print styles), ES Modules JavaScript, and inline SVG charts.
- **Tests**: Python `unittest`.

## Project Structure

```text
web-application-skill-lab/
├── .env.example          # Environment variable placeholders
├── .gitignore            # Excludes secrets, caches, build artifacts, logs, OS files
├── README.md
├── server.py             # HTTP server & REST API (/api/health, /api/analyze)
├── app/
│   ├── __init__.py
│   ├── config.py         # Zero-dependency .env & environment variable loader
│   └── analyzer.py       # Question parser, topic extractor & ranking engine
├── static/
│   ├── index.html        # Application shell
│   ├── styles.css        # Responsive light/dark & print stylesheet
│   └── js/
│       ├── app.js        # UI controller, history, drag-and-drop & exports
│       ├── charts.js     # Inline SVG visualizations
│       └── samples.js    # One-click sample past exam papers
└── tests/
    └── test_analyzer.py  # Unit tests for parsing, clustering & validation
```

## Setup & Running Locally

### Prerequisites

- **Python 3.9+** (verify with `python3 --version`)

No `npm install` or `pip install` step is needed.

### 1. Configure Environment Variables (Optional)

Copy `.env.example` to `.env` if you want to customize defaults:

```bash
cp .env.example .env
```

Available environment variables:

| Variable | Default | Description |
| :--- | :--- | :--- |
| `APP_NAME` | `Previous Year Question Analyzer` | Title displayed in the header and browser tab |
| `HOST` | `127.0.0.1` | Host interface to bind |
| `PORT` | `8000` | Port to listen on |
| `DEBUG` | `false` | Enable request logging to stderr when `true` |
| `DEFAULT_TOP_N` | `5` | Default number of highlighted top topics |
| `MAX_TOP_N` | `10` | Maximum allowed `topN` value |
| `MAX_INPUT_CHARS` | `100000` | Maximum characters accepted per analysis request |
| `MAX_QUESTIONS` | `500` | Maximum parsed questions per request |
| `AI_API_URL` | *(empty)* | Optional future AI endpoint placeholder |
| `AI_API_KEY` | *(empty)* | Optional API key placeholder (never commit real keys) |
| `AI_MODEL` | *(empty)* | Optional model name placeholder |

> **Note:** The built-in analyzer works completely offline without any API keys.

### 2. Run the Application

```bash
python3 server.py
```

Open **http://127.0.0.1:8000** in your browser.

### 3. Run Automated Tests

```bash
python3 -m unittest discover -s tests -v
```

## API Reference

### `GET /api/health`
Returns server status and public configuration defaults.

### `POST /api/analyze`
Request body:

```json
{
  "questions": "1. Explain 3NF and BCNF. (10 marks)\n2. What are ACID properties?",
  "topN": 5,
  "topicHints": ""
}
```

Returns ranked `topTopics`, `otherTopics`, `summary`, `questionTypes`, `yearTrend`, `repeatedQuestions`, and `studyTips`.

## License

MIT
