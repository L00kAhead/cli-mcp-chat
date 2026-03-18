from mcp.server.fastmcp.prompts import base
from pydantic import Field
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("DocumentMCP", log_level="ERROR")


docs = {
    "deposition.md": "This deposition covers the testimony of Angela Smith, P.E.",
    "report.pdf": "The report details the state of a 20m condenser tower.",
    "financials.docx": "These financials outline the project's budget and expenditures.",
    "outlook.pdf": "This document presents the projected future performance of the system.",
    "plan.md": "The plan outlines the steps for the project's implementation.",
    "spec.txt": "These specifications define the technical requirements for the equipment.",
}

@mcp.tool(
    name="read_doc_contents",
    description="Read the content of a document and return it as a string."
)
def read_documents(
    doc_id: str = Field(description="Id of the document to read")
) -> str:
    
    if doc_id not in docs:
        raise ValueError(f"Doc with id {doc_id} not found.")
    return docs[doc_id]

@mcp.tool(
    name="edit_document",
    description="Edit a document by replacing a string in the documents content with a new string"
)
def edit_document(
    doc_id: str = Field(description="Id of the document that will be edited"),
    old_str: str = Field(description="The test to replace. Must match exactly, including whitespace"),
    new_str: str = Field(description="The new text to insert in place of the old text")
) -> None:
    if doc_id not in docs:
        raise ValueError(f"Doc with id {doc_id} not found.")
    docs[doc_id] = docs[doc_id].replace(old_str, new_str)

@mcp.resource("docs://documents", mime_type="application/json")
def list_docs() -> list[str]:
    return list(docs.keys())

@mcp.resource("docs://documents/{doc_id}", mime_type="text/plain")
def fetch_doc(
    doc_id: str = Field(description="Id of the document to read")
) -> str:
    
    if doc_id not in docs:
        raise ValueError(f"Doc with id {doc_id} not found")
    return docs[doc_id]


@mcp.prompt(
    name="format",
    description="Rewrites the contents of the document in Markdown format.",
)
def format_document(
    doc_id: str = Field(description="Id of the document to format"),
) -> list[base.Message]:
    
    prompt = f"""
    Your goal is to reformat a document to be written with markdown syntax.

    The id of the document you need to reformat is:
    <document_id>
    {doc_id}
    </document_id>

    Add in headers, bullet points, tables, etc as necessary. Feel free to add in extra text, but don't change the meaning of the report.
    Use the 'edit_document' tool to edit the document. After the document has been edited, respond with the final version of the doc. Don't explain your changes.
    """

    return [base.UserMessage(prompt)]


@mcp.prompt(
    name="summarize",
    description="Summarize the contents of the document in Markdown format.",
)
def summarize_document(
    doc_id: str = Field(description="Id of the document to format"),
) -> list[base.Message]:
    
    prompt = f"""
    Your goal is to summarize a document concisely in Markdown format.

    The id of the document you need to summarize is:
    <document_id>
    {doc_id}
    </document_id>

    Create a brief summary that captures the key points. Use headers, bullet points, and tables as needed. Keep the summary concise while preserving the meaning.
    Use the 'edit_document' tool to replace the document content with your summary. After editing, respond with the final summarized version. Don't explain your changes.
    """
    
    return [base.UserMessage(prompt)]


if __name__ == "__main__":
    mcp.run(transport="stdio")
