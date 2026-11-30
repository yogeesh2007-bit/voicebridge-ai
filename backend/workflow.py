"""Build and verify an internship draft from an explicitly selected demo resume."""

from base64 import b64encode
from email import policy
from email.message import EmailMessage
from email.parser import BytesParser
from hashlib import sha256
from pathlib import Path
from shutil import which
from subprocess import DEVNULL, PIPE, run
from tempfile import TemporaryDirectory
from xml.sax.saxutils import escape
from zipfile import ZipFile

RESUMES = {
    "embedded": ("Asha Raman — Embedded Systems", "Embedded Systems Projects"),
    "software": ("Asha Raman — Software", "Software Projects"),
}


def conversion_available():
    return all(which(tool) for tool in ("soffice", "pdftotext"))


def write_resume(path, focus):
    paragraphs = ["Asha Raman", "Fictional demonstration resume", focus,
                  "Electronics and Communication Engineering student",
                  "Academic project: sensor data collection and reporting"]
    document = "".join(f"<w:p><w:r><w:t>{escape(line)}</w:t></w:r></w:p>" for line in paragraphs)
    with ZipFile(path, "w") as archive:
        archive.writestr("[Content_Types].xml", """<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
</Types>""")
        archive.writestr("_rels/.rels", """<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>""")
        archive.writestr("word/document.xml",
                         '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                         f"<w:body>{document}</w:body></w:document>")


def prepare_draft(resume_id, company):
    label, focus = RESUMES[resume_id]
    pdf_name = f"asha-raman-{resume_id}.pdf"
    with TemporaryDirectory(prefix="voicebridge-") as directory:
        workspace = Path(directory)
        source = workspace / Path(pdf_name).with_suffix(".docx")
        target = workspace / pdf_name
        write_resume(source, focus)
        run(["soffice", f"-env:UserInstallation={(workspace / 'profile').as_uri()}",
             "--headless", "--convert-to", "pdf", "--outdir", directory, str(source)],
            stdout=DEVNULL, stderr=DEVNULL, check=True, timeout=25)
        pdf = target.read_bytes()
        extracted = run(["pdftotext", "-enc", "UTF-8", str(target), "-"],
                        stdout=PIPE, stderr=DEVNULL, check=True, timeout=10)
        if not pdf.startswith(b"%PDF-") or focus not in extracted.stdout.decode("utf-8"):
            raise ValueError("Converted PDF did not contain the selected resume")

    subject = f"Internship application — {company}"
    email = EmailMessage(policy=policy.SMTP)
    email["Subject"] = subject
    email.set_content(f"Dear {company} Hiring Team,\n\n"
                      "I am writing to apply for an internship. Please find my resume attached "
                      "for your consideration. I would welcome the opportunity to discuss "
                      "how I could contribute to your team.\n\n"
                      "Best regards,\nAsha Raman\n")
    email.add_attachment(pdf, maintype="application", subtype="pdf", filename=pdf_name)
    eml = email.as_bytes()
    parsed = BytesParser(policy=policy.default).parsebytes(eml)
    attachments = list(parsed.iter_attachments())
    if (str(parsed["Subject"]) != subject or parsed["To"] is not None
            or len(attachments) != 1 or attachments[0].get_filename() != pdf_name
            or attachments[0].get_content_type() != "application/pdf"
            or attachments[0].get_payload(decode=True) != pdf):
        raise ValueError("Email attachment verification failed")

    return {
        "receipt": {
            "company": company,
            "resume": label,
            "pdf_sha256": sha256(pdf).hexdigest(),
            "status": "Draft prepared without sending",
        },
        "files": [
            {"name": pdf_name, "mime": "application/pdf", "base64": b64encode(pdf).decode("ascii")},
            {"name": "internship-application.eml", "mime": "message/rfc822",
             "base64": b64encode(eml).decode("ascii")},
        ],
    }
