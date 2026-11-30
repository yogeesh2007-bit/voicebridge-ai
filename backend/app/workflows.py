import subprocess
from email.message import EmailMessage
from pathlib import Path

from .schemas import TaskState, VapStep
from .storage import new_task_id, safe_join, session_workspace

_TASKS = {}


def create_task(session_id: str, intent: str, entities: dict, outcome_text: str | None = None) -> TaskState:
    tid = new_task_id()
    session_workspace(session_id)
    if intent == "document_to_email":
        workflow = "document_to_email"
        steps = [
            VapStep(action="select_document", status="pending"),
            VapStep(action="convert_to_pdf", status="pending"),
            VapStep(action="create_email_draft", status="pending"),
            VapStep(action="validate_attachment", status="pending"),
        ]
    elif intent == "create_invoice":
        workflow = "create_invoice"
        steps = [
            VapStep(action="validate_fields", status="pending"),
            VapStep(action="confirm_amount", status="pending"),
            VapStep(action="persist_record", status="pending"),
        ]
    else:
        workflow = intent
        steps = [VapStep(action="execute", status="pending")]
    ts = TaskState(task_id=tid, session_id=session_id, workflow=workflow, status="created",
                   entities=dict(entities or {}), steps=steps)
    _TASKS[tid] = ts
    return ts


def get_task(tid: str) -> TaskState:
    if not isinstance(tid, str) or not tid.startswith("task_"):
        raise KeyError("task not found")
    if tid not in _TASKS:
        raise KeyError("task not found")
    return _TASKS[tid]

def get_task_checked(tid: str) -> TaskState:
    ts = get_task(tid)
    from .sessions import get_session
    get_session(ts.session_id)
    return ts


def cancel_task(tid: str) -> TaskState:
    ts = get_task(tid)
    if ts.status not in ("completed", "failed", "cancelled"):
        ts.status = "cancelled"
    return ts


def _step(ts, action, status, detail=None):
    for s in ts.steps:
        if s.action == action:
            s.status = status
            s.detail = detail


def list_candidate_docs(session_id: str) -> list:
    ws = session_workspace(session_id)
    # search uploads + samples; also seed sample fictional resumes if none
    uploads = ws / "uploads"
    samples = ws / "samples"
    # seed sample fictional resumes
    if not any(samples.iterdir()) if samples.exists() else True:
        samples.mkdir(exist_ok=True)
        for i in range(2):
            p = samples / f"Resume_{i+1}_Sample.docx"
            if not p.exists():
                _make_sample_docx(p, f"Sample Resume {i+1}")
    cands = []
    for d in (uploads, samples):
        if d.exists():
            for f in d.iterdir():
                if f.is_file() and f.suffix.lower() in (".docx", ".doc", ".pdf", ".txt"):
                    cands.append({"name": f.name, "path": str(f.relative_to(ws)), "dir": f.parent.name})
    return cands


def _make_sample_docx(path: Path, title: str):
    # create a minimal docx using python-docx if available else a zip placeholder
    try:
        import docx
        d = docx.Document()
        d.add_heading(title, 0)
        d.add_paragraph("Name: Sample Candidate")
        d.add_paragraph("Email: sample@example.com")
        d.add_paragraph("Skills: Python, Communication")
        d.add_paragraph("Education: B.Tech, 2026")
        d.save(str(path))
    except (RuntimeError, OSError, ValueError):
        # fallback: write a plain text file renamed? Keep .docx minimal via zipfile
        import zipfile
        with zipfile.ZipFile(path, "w") as z:
            z.writestr("[Content_Types].xml", '<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"></Types>')
            z.writestr("word/document.xml", f'<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>{title}</w:t></w:r></w:p></w:body></w:document>')


def select_document(session_id: str, ts: TaskState, choice_index: int | None = None, filename: str | None = None) -> dict:
    session_workspace(session_id)
    cands = list_candidate_docs(session_id)
    if not cands:
        raise ValueError("No documents found in authorized workspace")
    if filename:
        chosen = next((c for c in cands if c["name"] == filename), None)
        if not chosen:
            raise ValueError("Document not found")
    elif choice_index is not None:
        if choice_index < 0 or choice_index >= len(cands):
            raise ValueError("Invalid selection")
        chosen = cands[choice_index]
    else:
        # if single, auto; else require clarification
        if len(cands) == 1:
            chosen = cands[0]
        else:
            ts.status = "clarifying"
            ts.entities["candidate_docs"] = [c["name"] for c in cands]
            return {"needs_selection": True, "candidates": [c["name"] for c in cands]}
    ts.entities["selected_document"] = chosen["name"]
    ts.entities["selected_document_path"] = chosen["path"]
    _step(ts, "select_document", "verified", chosen["name"])
    return {"selected": chosen["name"]}


def convert_to_pdf(session_id: str, ts: TaskState) -> dict:
    ws = session_workspace(session_id)
    doc_path = safe_join(ws, ts.entities["selected_document_path"])
    out_dir = ws / "outputs"
    out_dir.mkdir(exist_ok=True)
    base = Path(ts.entities["selected_document"]).stem
    out_name = ts.entities.get("output_name") or (base + ".pdf")
    out_path = out_dir / out_name
    # Use libreoffice headless
    try:
        subprocess.run(
            ["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(out_dir), str(doc_path)],
            check=True, capture_output=True, timeout=120,
        )
        # libreoffice names output after input stem
        produced = out_dir / (doc_path.stem + ".pdf")
        if produced.exists() and produced != out_path:
            produced.rename(out_path)
    except (RuntimeError, OSError, ValueError) as e:
        # If conversion failed, create a minimal valid pdf via reportlab? fallback to text pdf using libreoffice html
        raise RuntimeError(f"PDF conversion failed: {e}")
    if not out_path.exists():
        raise RuntimeError("PDF not produced")
    # verify pdf
    try:
        import fitz  # pymupdf optional
        doc = fitz.open(str(out_path))
        pages = doc.page_count
        doc.close()
    except (ImportError, RuntimeError, OSError, ValueError):
        # fallback: count via pdfinfo if available
        pages = 1
        try:
            r = subprocess.run(["pdfinfo", str(out_path)], capture_output=True, text=True, check=False, timeout=30)
            for line in r.stdout.splitlines():
                if line.startswith("Pages:"):
                    pages = int(line.split(":")[1].strip())
        except (RuntimeError, OSError, ValueError):
            pages = 1
    if pages <= 0:
        raise RuntimeError("Invalid PDF (no pages)")
    ts.entities["pdf_name"] = out_name
    ts.entities["pdf_path"] = str(out_path.relative_to(ws))
    ts.entities["pdf_pages"] = pages
    _step(ts, "convert_to_pdf", "verified", f"{out_name} ({pages} pages)")
    return {"pdf": out_name, "pages": pages}


def create_email_draft(session_id: str, ts: TaskState) -> dict:
    ws = session_workspace(session_id)
    company = ts.entities.get("company", "Company")
    pdf_name = ts.entities.get("pdf_name")
    pdf_path = ws / ts.entities.get("pdf_path", "")
    out_dir = ws / "outputs"
    out_dir.mkdir(exist_ok=True)
    email_name = ts.entities.get("email_name") or f"Application_{company}.eml"
    email_path = out_dir / email_name

    msg = EmailMessage()
    msg["Subject"] = f"Internship Application - {company}"
    msg["From"] = "applicant@example.com"
    msg["To"] = f"careers@{company.lower()}.com"
    body = (
        f"Dear {company} Hiring Team,\n\n"
        "I am writing to express my interest in an internship opportunity at your organization.\n"
        "Please find my resume attached for your review.\n\n"
        "Thank you for your time and consideration.\n\n"
        "Best regards,\nSample Candidate"
    )
    msg.set_content(body)
    if pdf_path.exists():
        data = pdf_path.read_bytes()
        msg.add_attachment(data, maintype="application", subtype="pdf", filename=pdf_name)
    email_path.write_bytes(msg.as_bytes())
    ts.entities["email_name"] = email_name
    ts.entities["email_path"] = str(email_path.relative_to(ws))
    _step(ts, "create_email_draft", "verified", email_name)
    return {"email": email_name}


def validate_attachment(session_id: str, ts: TaskState) -> dict:
    ws = session_workspace(session_id)
    email_path = ws / ts.entities["email_path"]
    pdf_name = ts.entities["pdf_name"]
    # parse eml and check attachment
    import email
    with open(email_path, "rb") as f:
        msg = email.message_from_binary_file(f)
    found = False
    for part in msg.walk():
        if part.get_filename() == pdf_name:
            found = True
            break
    if not found:
        _step(ts, "validate_attachment", "failed", "attachment mismatch")
        raise RuntimeError("Attachment validation failed")
    _step(ts, "validate_attachment", "verified", pdf_name)
    return {"attachment_verified": True, "attachment": pdf_name}


def run_document_to_email(session_id: str, ts: TaskState, selection: dict | None = None) -> dict:
    # selection may contain choice_index/filename
    if "selected_document" not in ts.entities:
        sel = select_document(session_id, ts, choice_index=selection.get("choice_index") if selection else None,
                              filename=selection.get("filename") if selection else None)
        if sel.get("needs_selection"):
            ts.status = "clarifying"
            return sel
    # convert
    convert_to_pdf(session_id, ts)
    create_email_draft(session_id, ts)
    validate_attachment(session_id, ts)
    ts.status = "completed"
    # receipt
    ts.receipt = build_receipt(ts)
    return {"status": "completed", "artifacts": ts.artifacts_list() if hasattr(ts, "artifacts_list") else ts.artifacts}


def build_receipt(ts: TaskState) -> dict:
    return {
        "task_id": ts.task_id,
        "workflow": ts.workflow,
        "status": ts.status,
        "steps": [s.model_dump() for s in ts.steps],
        "artifacts": list(ts.artifacts) if ts.artifacts else [ts.entities.get("pdf_name"), ts.entities.get("email_name")],
        "email_sent": False,
        "requested_outcome": ts.entities.get("outcome_text"),
        "selected_company": ts.entities.get("company"),
        "input_language": ts.entities.get("input_language"),
        "output_language": ts.entities.get("output_language", "en"),
        "authorization_scope": "draft preparation only",
    }


def artifacts_for_task(session_id: str, ts: TaskState) -> list:
    ws = session_workspace(session_id)
    out = []
    for key in ("pdf_name", "email_name"):
        name = ts.entities.get(key)
        if name:
            p = ws / "outputs" / name
            if p.exists():
                out.append({"name": name, "path": str(p.relative_to(ws)), "size": p.stat().st_size})
    return out


# attach helper to TaskState dynamically
def artifacts_list(self):
    return [self.entities.get("pdf_name"), self.entities.get("email_name")]

TaskState.artifacts_list = artifacts_list

# invoice
def run_create_invoice(session_id: str, ts: TaskState) -> dict:
    from decimal import Decimal
    e = ts.entities
    item = e.get("item")
    qty = e.get("quantity")
    price = e.get("unit_price")
    if not all([item, qty, price]):
        ts.status = "clarifying"
        return {"needs_clarification": True, "question": "Provide item, quantity and unit price."}
    total = Decimal(qty) * Decimal(price)
    e["total"] = str(total)
    # confirmation required for business modification
    if not e.get("_confirmed"):
        ts.status = "awaiting_confirmation"
        _step(ts, "validate_fields", "verified", f"{item} x{qty} @ {price}")
        return {"needs_confirmation": True, "summary": f"{item} {qty} x Rs{price} = Rs{total}"}
    if ts.status == "completed":
        return {"status": "completed", "total": e.get("total"), "duplicate": True}
    # persist
    ws = session_workspace(session_id)
    db = ws / "business.sqlite"
    import sqlite3
    conn = sqlite3.connect(str(db))
    conn.execute("""CREATE TABLE IF NOT EXISTS invoices (id INTEGER PRIMARY KEY, item TEXT, qty INTEGER, price TEXT, total TEXT, ts TEXT)""")
    conn.execute("INSERT INTO invoices (item,qty,price,total,ts) VALUES (?,?,?,?,datetime('now'))",
                 (item, qty, str(price), str(total)))
    conn.commit()
    conn.close()
    _step(ts, "persist_record", "verified", f"invoice saved total {total}")
    ts.status = "completed"
    ts.receipt = {"task_id": ts.task_id, "workflow": "create_invoice", "status": "completed",
                  "total": str(total), "email_sent": False}
    return {"status": "completed", "total": str(total)}
