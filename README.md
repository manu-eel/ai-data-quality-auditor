Universal AI Data Quality & Document Auditor

An end-to-end multimodal data quality assurance (QA) web application built with Python, Google Gemini Structured Outputs, Pandas, and Gradio. Designed for AI data operations, document verification, and ecological/business record auditing.

Live Demo

🔗 Launch Live App on Render (Replace with your Render URL after deploying)

Key Features

• Multi-Format Ingestion: Supports screenshots, photos (.png, .jpg, .webp), multi-page .pdf documents, and .xlsx/.xls/.csv spreadsheets.
• Dynamic Schema Extraction: Automatically detects tabular structures and line items across any domain (wildlife field surveys, invoices, HR logs) without hardcoded column schemas.
• Flexible QA Policy Engine: Enforce custom natural-language validation rules alongside built-in checks for missing values, spelling/OCR typos, math discrepancies, and geospatial/date bounds.
• Human-in-the-Loop (HITL) Triage UI: Dark-mode telemetry dashboard with live KPI scorecards, instant filtering (All Records, Flagged Only, Passed Only), inline cell editing, and one-click sample datasets.
• Color-Coded Excel Exports: Generates styled .xlsx audit reports (openpyxl) highlighting compliant rows in green and flagged anomalies in red.

Tech Stack

• AI & Structured Extraction: Google GenAI SDK (gemini-3.5-flash-lite / gemini-3-flash-preview with Pydantic JSON schemas)
• Data Processing & Styling: Pandas, OpenPyXL, Pillow (PIL)
• Frontend UI: Gradio (Custom Dark Telemetry CSS)

Project Structure

├── app.py              # Multimodal extraction, QA rules engine, and Gradio dashboard
├── sample_data.py      # Synthetic dataset generator (wildlife logs, invoices, staff records)
├── requirements.txt    # Python dependencies
└── README.md           # Project documentation

Run Locally or Deploy on Render

1. Clone the repository:bash
git clone https://github.com/manu-eel/ai-data-quality-auditor.git
cd ai-data-quality-auditor
Use code with caution.
2. Install dependencies:bash
pip install -r requirements.txt
Use code with caution.
3. Set your API key and start the app:bash
export GEMINI_API_KEY="your_google_ai_studio_key"
python app.py
Use code with caution.
