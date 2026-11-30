"""General document exports using the same content as the editable preview."""
from io import BytesIO
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
from threading import Lock
from xml.sax.saxutils import escape
from zipfile import ZIP_DEFLATED, ZipFile

_CONVERSION_LOCK = Lock()


def docx_bytes(title: str, body: str) -> bytes:
    def paragraph(text, heading=False):
        properties = '<w:pPr><w:spacing w:after="240"/></w:pPr>'
        font = '<w:rPr><w:b/><w:sz w:val="36"/></w:rPr>' if heading else ''
        return f'<w:p>{properties}<w:r>{font}<w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>'
    content = paragraph(title, True) + ''.join(paragraph(line) for line in body.split('\n'))
    stream = BytesIO()
    with ZipFile(stream, 'w', ZIP_DEFLATED) as archive:
        archive.writestr('[Content_Types].xml', '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>')
        archive.writestr('_rels/.rels', '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>')
        archive.writestr('word/document.xml', '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>' + content + '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1134"/></w:sectPr></w:body></w:document>')
    return stream.getvalue()


def export_document(title: str, body: str, format: str) -> bytes:
    source = docx_bytes(title, body)
    if format == 'docx':
        return source
    with TemporaryDirectory(prefix='voicebridge-document-') as directory:
        workspace = Path(directory)
        path = workspace / 'document.docx'
        path.write_bytes(source)
        with _CONVERSION_LOCK:
            run(['soffice', f'-env:UserInstallation={(workspace / "profile").as_uri()}', '--headless', '--convert-to', 'pdf', '--outdir', directory, str(path)], capture_output=True, check=True, timeout=45)
        pdf = (workspace / 'document.pdf').read_bytes()
        if not pdf.startswith(b'%PDF-'):
            raise ValueError('Invalid PDF conversion')
        return pdf


def validate_output(data: bytes, title: str, body: str, format: str):
    """Validate actual exported text, not merely a successful converter exit code."""
    from unicodedata import normalize
    from xml.etree import ElementTree
    def compact(text):
        return ''.join(normalize('NFKC', text).split())
    if format == 'docx':
        with ZipFile(BytesIO(data)) as archive:
            root = ElementTree.fromstring(archive.read('word/document.xml'))
            extracted = '\n'.join(node.text or '' for node in root.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t'))
    else:
        extracted = run(['pdftotext', '-raw', '-enc', 'UTF-8', '-', '-'], input=data, capture_output=True, check=True, timeout=15).stdout.decode('utf-8')
    if compact(title + '\n' + body) not in compact(extracted):
        raise ValueError('Exported text did not match the approved document')
    return True
