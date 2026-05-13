import os
from typing import List
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_core.documents import Document
from dotenv import load_dotenv

load_dotenv()

class DocumentRetriever:
    
    def __init__(self, persist_directory: str = "./data/chroma"):
        # Using a local embedding model (all-MiniLM-L6-v2 is fast and accurate)
        self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        self.persist_directory = persist_directory
        self.vector_db = None

    def add_documents(self, processed_pages: List[dict]):
        docs = [
            Document(
                page_content=page["content"],
                metadata={"page": page["page_number"], "source": page["source"]}
            ) for page in processed_pages
        ]
        
        if self.vector_db is None:
            self.vector_db = Chroma.from_documents(
                documents=docs,
                embedding=self.embeddings,
                persist_directory=self.persist_directory
            )
        else:
            self.vector_db.add_documents(docs)

    def retrieve(self, query: str, k: int = 5) -> List[Document]:
        if self.vector_db is None:
            self.vector_db = Chroma(
                persist_directory=self.persist_directory,
                embedding_function=self.embeddings
            )
        
        return self.vector_db.similarity_search(query, k=k)
