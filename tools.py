import os
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from crewai.tools import tool

load_dotenv()

@tool("read_financial_document")
def read_financial_document(path: str) -> str:
    """
    Reads and returns the full text content of a financial PDF document.
    Provide the absolute or relative file path to the PDF.
    """
    if not os.path.exists(path):
        return f"Error: File not found at path '{path}'"

    try:
        loader = PyPDFLoader(path)
        docs = loader.load()
        full_report = "\n".join([doc.page_content.strip() for doc in docs])

        if not full_report.strip():
            return "Error: Document appears to be empty or unreadable."
            
        # Returning the full document text
        return full_report
    except Exception as e:
        return f"Error reading document: {str(e)}"

# Wrapper to maintain compatibility with legacy import references
class FinancialDocumentTool:
    read_data_tool = read_financial_document