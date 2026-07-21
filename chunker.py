from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

def chunk_files(files: list[dict]) -> list[Document]:
    docs = []
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=100,
        separators=["\nclass ", "\ndef ", "\n\n", "\n", " "]
    )
    for file in files:
        chunks = splitter.split_text(file["content"])
        for i, chunk in enumerate(chunks):
            docs.append(Document(
                page_content=chunk,
                metadata={
                    "source": file["path"],
                    "chunk_index": i,
                    "extension": file["extension"]
                }
            ))
    return docs