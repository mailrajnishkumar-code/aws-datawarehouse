# Database Assessment Tool

Minimal Flask-based tool to assess database servers and unstructured data sources.

Features:
- Connect to MCP server/agent (placeholder HTTP-based connector).
- Connect to SQL Server to enumerate databases, schemas, tables and row counts.
- Ingest CSV/XLS files locally (via file upload) or from S3/Azure Blob Storage.
- Produce an HTML report with metadata and summary.

Quick start (Windows):

1. Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Run the app

```powershell
python app.py
```

Open http://127.0.0.1:5000 in your browser.

Notes:
- This scaffold follows SDLC best-practices guidance: modular connectors, tests, and documentation.
- Fill real credentials in the web UI; SQL Server requires an ODBC driver (ODBC Driver 17+).
- For local files, use the browse button to upload CSV/XLS files for assessment.
- SSL certificate verification is disabled for cloud connectors (Azure/S3) for development ease; enable in production by removing verify=False and setting proper CA bundles.
