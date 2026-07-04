from pathlib import Path
from typing import List

import fitz  # PyMuPDF
from langchain_core.documents import Document


class PDFLoader:
    """
    Loads PDF documents and converts them into LangChain Document objects.
    """

    def load_pdf(self, pdf_path: str) -> List[Document]:
        """
        Load a single PDF and return a list of Documents.
        """
        documents = []

        pdf = fitz.open(pdf_path)

        for page_num, page in enumerate(pdf, start=1):
            text = page.get_text("text")

            if text.strip():
                documents.append(
                    Document(
                        page_content=text,
                        metadata={
                            "source": Path(pdf_path).name,
                            "page": page_num,
                        },
                    )
                )

        pdf.close()
        return documents

    def load_multiple_pdfs(self, pdf_paths: List[str]) -> List[Document]:
        """
        Load multiple PDFs.
        """
        all_documents = []

        for pdf in pdf_paths:
            all_documents.extend(self.load_pdf(pdf))

        return all_documents