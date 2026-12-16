import os
import json
import time
from typing import List
import pandas as pd
import openpyxl
from openpyxl.styles import PatternFill, Font
from PIL import Image
from pydantic import BaseModel
from google import genai
from google.genai import types
import gradio as gr
from sample_data import create_all_samples

create_all_samples()
scan_path = "messy_field_sheet.png"
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

class AuditedRow(BaseModel):
    row_number: int
    extracted_fields_json: str
    qa_status: str
    audit_flags: str

class UniversalAuditReport(BaseModel):
    detected_document_type: str
    rows: List[AuditedRow]

def call_gemini_with_retry(contents_payload):
    models_to_try = ["gemini-3.5-flash-lite", "gemini-3-flash-preview", "gemini-2.5-flash-lite"]
    for model_name in models_to_try:
        for attempt in range(2):
            try:
                return client.models.generate_content(
                    model=model_name,
                    contents=contents_payload,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        response_schema=UniversalAuditReport,
                        temperature=0.0,
                    ),
                )
            except Exception as e:
                if "503" in str(e) or "UNAVAILABLE" in str(e):
                    time.sleep(2)
                else:
                    break
    raise RuntimeError("Gemini servers temporarily busy. Try again in a moment.")

def run_universal_qa(file_path, custom_rules=""):
    start_time = time.time()
    ext = os.path.splitext(file_path)[1].lower()
    rules_instruction = custom_rules.strip() if custom_rules and custom_rules.strip() else "Perform a comprehensive general QA audit."
    prompt = (
        "You are an expert AI Data Quality Auditor. Extract every tabular row into 'extracted_fields_json' "
        "as a JSON string and audit each row. Rules: " + rules_instruction +
        ". Always flag missing/null values, typos, math errors, or invalid dates/coordinates. "
        "Set qa_status to PASS or REVIEW_REQUIRED and list issues in audit_flags."
    )
    if ext in [".xlsx", ".xls", ".csv"]:
        df_raw = pd.read_csv(file_path) if ext == ".csv" else pd.read_excel(file_path)
        contents = [prompt + "\n\nSPREADSHEET:\n" + df_raw.to_string(index=False)]
    elif ext == ".pdf":
        with open(file_path, "rb") as f:
            pdf_bytes = f.read()
        contents = [types.Part.from_bytes(data=pdf_bytes, mime_type="application/pdf"), prompt]
    elif ext in [".png", ".jpg", ".jpeg", ".webp"]:
        img = Image.open(file_path)
        if img.width > 1600:
            img = img.resize((1600, int(img.height * (1600 / img.width))), Image.Resampling.LANCZOS)
        contents = [img, prompt]
    else:
        raise ValueError(f"Unsupported format: {ext}")

    response = call_gemini_with_retry(contents)
    report = json.loads(response.text)
    flattened_rows = []
    for item in report["rows"]:
        try:
            fields = json.loads(item["extracted_fields_json"])
        except Exception:
            fields = {"Raw Data": item["extracted_fields_json"]}
        row_dict = {"Row #": item["row_number"]}
        row_dict.update(fields)
        row_dict["QA Status"] = item["qa_status"]
        row_dict["Audit Flags"] = item["audit_flags"]
        flattened_rows.append(row_dict)
    return report["detected_document_type"], pd.DataFrame(flattened_rows), round(time.time() - start_time, 2)

def export_styled_excel(df, filename="audited_qa_report.xlsx"):
    df.to_excel(filename, index=False)
    wb = openpyxl.load_workbook(filename)
    ws = wb.active
    for cell in ws[1]:
        cell.fill = PatternFill(start_color="0F172A", end_color="0F172A", fill_type="solid")
        cell.font = Font(color="FFFFFF", bold=True)
    status_idx = next((i for i, c in enumerate(ws[1], 1) if c.value == "QA Status"), None)
    if status_idx:
        for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
            fill = PatternFill(start_color="DCFCE7" if row[status_idx - 1].value == "PASS" else "FEE2E2", fill_type="solid")
            for cell in row:
                cell.fill = fill
    wb.save(filename)
    return filename

def build_kpi_html(doc_type, elapsed, total, passed, flagged, accuracy):
    return (
        f'<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-bottom:16px;">'
        f'<div style="background:#0f172a;border:1px solid #334155;border-radius:10px;padding:14px;"><div style="color:#94a3b8;font-size:11px;">SCHEMA</div><div style="color:#38bdf8;font-size:17px;font-weight:700;">{doc_type}</div><div style="color:#64748b;font-size:11px;">{elapsed}s</div></div>'
        f'<div style="background:#0f172a;border:1px solid #334155;border-radius:10px;padding:14px;"><div style="color:#94a3b8;font-size:11px;">CLEAN</div><div style="color:#10b981;font-size:24px;font-weight:800;">{passed}/{total}</div></div>'
        f'<div style="background:#0f172a;border:1px solid #334155;border-radius:10px;padding:14px;"><div style="color:#94a3b8;font-size:11px;">FLAGGED</div><div style="color:#f43f5e;font-size:24px;font-weight:800;">{flagged}</div></div>'
        f'<div style="background:#0f172a;border:1px solid #334155;border-radius:10px;padding:14px;"><div style="color:#94a3b8;font-size:11px;">INTEGRITY</div><div style="color:#fbbf24;font-size:24px;font-weight:800;">{accuracy}%</div></div></div>'
    )

def preview_uploaded_file(uploaded_file):
    target = uploaded_file if uploaded_file is not None else scan_path
    ext = os.path.splitext(target)[1].lower()
    if ext in [".png", ".jpg", ".jpeg", ".webp"]:
        return gr.update(value=target, visible=True), gr.update(visible=False)
    elif ext in [".xlsx", ".xls", ".csv"]:
        df_prev = pd.read_csv(target).head(8) if ext == ".csv" else pd.read_excel(target).head(8)
        return gr.update(visible=False), gr.update(value=df_prev.to_string(index=False), visible=True)
    return gr.update(visible=False), gr.update(value=f"PDF Loaded: {os.path.basename(target)}", visible=True)

def filter_existing_table(df, choice):
    if df is None or len(df) == 0:
        return df
    df_disp = df.copy()
    df_disp["QA Status"] = df_disp["QA Status"].apply(lambda x: "PASS" if x == "PASS" else "REVIEW REQUIRED")
    if choice == "Flagged Only":
        return df_disp[df_disp["QA Status"] == "REVIEW REQUIRED"]
    elif choice == "Passed Only":
        return df_disp[df_disp["QA Status"] == "PASS"]
    return df_disp

def process_command_center(uploaded_file, custom_rules, filter_choice):
    target_path = uploaded_file if uploaded_file is not None else scan_path
    doc_type, df, elapsed = run_universal_qa(target_path, custom_rules)
    total = len(df)
    flagged = len(df[df["QA Status"] == "REVIEW_REQUIRED"])
    passed = total - flagged
    accuracy = round((passed / total) * 100, 1) if total > 0 else 0.0
    return build_kpi_html(doc_type, elapsed, total, passed, flagged, accuracy), filter_existing_table(df, filter_choice), export_styled_excel(df), df

custom_css = "body, .gradio-container { background-color: #060b14 !important; color: #e2e8f0 !important; }"

with gr.Blocks(css=custom_css, title="AI Data Quality Command Center") as demo:
    full_df_state = gr.State()
    gr.Markdown("# Universal AI Data Quality & Document Auditor")
    with gr.Row():
        with gr.Column(scale=4):
            file_input = gr.File(value=scan_path, label="Upload PNG, JPG, PDF, XLSX, XLS, or CSV", file_types=[".png", ".jpg", ".jpeg", ".webp", ".pdf", ".xlsx", ".xls", ".csv"])
            img_preview = gr.Image(value=scan_path, label="Visual Inspector", height=200, interactive=False)
            text_preview = gr.Textbox(label="Data Inspector", lines=6, visible=False, interactive=False)
            rules_input = gr.Textbox(label="Custom Validation Rules (Optional)", lines=3)
            with gr.Row():
                load_bio = gr.Button("Sample: Wildlife (.png)", size="sm")
                load_inv = gr.Button("Sample: Invoices (.xlsx)", size="sm")
                load_rec = gr.Button("Sample: Staff (.csv)", size="sm")
            run_btn = gr.Button("EXECUTE QA AUDIT", variant="primary")
        with gr.Column(scale=7):
            kpi_cards = gr.HTML(build_kpi_html("Awaiting Input", "0.0", 0, 0, 0, 0.0))
            with gr.Row():
                filter_radio = gr.Radio(choices=["All Records", "Flagged Only", "Passed Only"], value="All Records", label="Filter")
                download_btn = gr.File(label="Color-Coded Excel Log (.xlsx)", interactive=False)
            output_table = gr.Dataframe(label="Audited Matrix", interactive=True, wrap=True)

    load_bio.click(lambda: ("messy_field_sheet.png", "Verify species taxonomy; flag coordinates outside Kenyan coast (-5.0 to -1.5 lat, 39.0 to 41.6 lon); flag missing counts."), outputs=[file_input, rules_input])
    load_inv.click(lambda: ("test_invoices.xlsx", "Verify Quantity x Unit Price = Line Total; flag missing invoice IDs or negative amounts."), outputs=[file_input, rules_input])
    load_rec.click(lambda: ("test_records.csv", "Flag missing emails, invalid phones, duplicate IDs, or dates outside 2025-2026."), outputs=[file_input, rules_input])
    file_input.change(fn=preview_uploaded_file, inputs=[file_input], outputs=[img_preview, text_preview])
    run_btn.click(fn=process_command_center, inputs=[file_input, rules_input, filter_radio], outputs=[kpi_cards, output_table, download_btn, full_df_state])
    filter_radio.change(fn=filter_existing_table, inputs=[full_df_state, filter_radio], outputs=[output_table])

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=int(os.environ.get("PORT", 7860)))
