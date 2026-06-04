# ingestion/loader.py

import os
import fitz
from docx import Document as DocxDocument
from langchain_core.documents import Document
from config import SUPPORTED_EXTENSIONS


def load_pdf(file_path):
    """
    Load PDF as LangChain Document
    """

    text = ""

    pdf = fitz.open(file_path)

    for page in pdf:
        page_text = page.get_text("text")

        if page_text:
            text += page_text + "\n"

    pdf.close()

    return Document(
        page_content=text,
        metadata={
            "source": file_path,
            "title": os.path.basename(file_path)
        }
    )


def load_docx(file_path):
    """
    Load DOCX as LangChain Document
    """

    doc = DocxDocument(file_path)

    text = "\n".join([
        para.text
        for para in doc.paragraphs
    ])

    return Document(
        page_content=text,
        metadata={
            "source": file_path,
            "title": os.path.basename(file_path)
        }
    )


def load_document(file_path):
    """
    Load one document
    """

    ext = os.path.splitext(file_path)[1].lower()

    if ext not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Unsupported format: {ext}")

    if ext == ".pdf":
        return load_pdf(file_path)

    elif ext == ".docx":
        return load_docx(file_path)