import zipfile

import pytest
from docx import Document
from odf.opendocument import OpenDocumentText
from odf.text import H, P
from pypdf import PdfWriter

from domain.interfaces.FileReader import UnreadableFileError
from infrastructure.readers.DocxReader import DocxReader
from infrastructure.readers.OdtReader import OdtReader
from infrastructure.readers.PdfReader import PdfReader
from infrastructure.readers.XmlReader import XmlReader


@pytest.mark.parametrize("reader", [PdfReader, DocxReader, OdtReader])
@pytest.mark.parametrize("content", [b"", b"lixo", b"%PDF-1.7\nlixo", b"PK\x03\x04lixo"])
def test_garbage_is_unreadable(reader, content, tmp_path):
    path = tmp_path / "arquivo"
    path.write_bytes(content)
    with pytest.raises(UnreadableFileError):
        reader().extract(str(path))


def write_zip(path, name, content):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as package:
        package.writestr(name, content)


@pytest.mark.parametrize("reader, name", [(DocxReader, "word/document.xml"), (OdtReader, "content.xml")])
@pytest.mark.parametrize("content", ["<a><b></a>", "<a>" + " " * 21 * 1024 * 1024 + "</a>"])
def test_broken_or_huge_inner_xml_is_unreadable(reader, name, content, tmp_path):
    path = tmp_path / "arquivo"
    write_zip(path, name, content)
    with pytest.raises(UnreadableFileError):
        reader().extract(str(path))


def test_encrypted_pdf_says_so(tmp_path):
    writer = PdfWriter()
    writer.add_blank_page(100, 100)
    writer.encrypt("senha", algorithm="RC4-128")
    writer.write(tmp_path / "a.pdf")
    with pytest.raises(UnreadableFileError, match="senha"):
        PdfReader().extract(str(tmp_path / "a.pdf"))


def test_docx_reads_header_and_tables_in_order(tmp_path):
    doc = Document()
    doc.sections[0].header.paragraphs[0].text = "cabeçalho"
    doc.add_paragraph("antes")
    table = doc.add_table(rows=2, cols=2)
    table.cell(0, 0).merge(table.cell(0, 1)).text = "mesclada"
    table.cell(1, 0).text = "PLACA"
    table.cell(1, 1).text = "ABC1D23"
    doc.add_paragraph("depois")
    doc.save(tmp_path / "a.docx")
    lines = [line for line in DocxReader().extract(str(tmp_path / "a.docx")).split("\n") if line]
    assert lines == ["cabeçalho", "antes", "mesclada", "PLACA", "ABC1D23", "depois"]


def test_odt_reads_headings_in_order(tmp_path):
    doc = OpenDocumentText()
    doc.text.addElement(P(text="um"))
    doc.text.addElement(H(outlinelevel=1, text="dois"))
    doc.text.addElement(P(text="três"))
    doc.save(tmp_path / "a.odt")
    assert OdtReader().extract(str(tmp_path / "a.odt")) == "um\ndois\ntrês"


@pytest.mark.parametrize("encoding", ["utf-8", "utf-8-sig", "latin-1", "utf-16", "utf-16-le", "utf-16-be"])
def test_xml_encodings(encoding, tmp_path):
    path = tmp_path / "a.xml"
    path.write_bytes("<NFe>ação</NFe>".encode(encoding))
    assert XmlReader().extract(str(path)) == "<NFe>ação</NFe>"
