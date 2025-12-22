# src/ai/rag_pipeline.py

from typing import Optional, List, Dict
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document
from langchain_groq import ChatGroq
from src.core.config import settings


class RAGPipeline:
    def __init__(
        self,
        persist_dir: Optional[str] = None,
        chunk_size: Optional[int] = None,
        chunk_overlap: Optional[int] = None,
    ):
        self.persist_dir = persist_dir or settings.QUAD_DIR
        self.chunk_size = chunk_size or settings.VECTOR_CHUNK_SIZE
        self.chunk_overlap = chunk_overlap or settings.VECTOR_CHUNK_OVERLAP

        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )

        self.llm = ChatGroq(
            model="compound-beta-mini",
            temperature=0.2
        )

        self.vectorstore = Chroma(
            collection_name="rag_docs",
            persist_directory=self.persist_dir,
            embedding_function=self.embeddings,
        )

    # ---------------- INDEX PDF ----------------
    def index_pdf(self, pdf_path: str, metadata: Dict) -> int:
        loader = PyPDFLoader(pdf_path)
        docs = loader.load()

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
        )

        split_docs = splitter.split_documents(docs)

        ids = []
        for i, doc in enumerate(split_docs):
            doc.metadata.update(metadata)
            doc.metadata["chunk"] = i

            #  deterministic document id
            ids.append(f"{metadata['doc_id']}-chunk-{i}")

        self.vectorstore.add_documents(split_docs, ids=ids)
        self.vectorstore.persist()
        return len(split_docs)

    # ---------------- QUERY ----------------
    def query(
        self,
        query_text: str,
        k: int = 4,
        filters: Optional[Dict] = None,
    ) -> str:
        search_kwargs = {"k": k}

        if filters:
            search_kwargs["filter"] = filters

        retriever = self.vectorstore.as_retriever(
            search_type="similarity",
            search_kwargs=search_kwargs,
        )

        docs: List[Document] = retriever.invoke(query_text)
        return "\n\n".join(d.page_content for d in docs)





#--------------------------------------------------------------------------------------
# import os
# from typing import Optional, List
# from langchain_community.document_loaders import PyPDFLoader
# from langchain_text_splitters import RecursiveCharacterTextSplitter
# from langchain_huggingface import HuggingFaceEmbeddings
# from langchain_community.vectorstores import Chroma
# from langchain_groq import ChatGroq
# from langchain_core.documents import Document
# from src.core.config import settings
# from dotenv import load_dotenv

# load_dotenv()


# class RAGPipeline:
#     def __init__(
#         self,
#         persist_dir: Optional[str] = None,
#         chunk_size: Optional[int] = None,
#         chunk_overlap: Optional[int] = None,
#     ):
#         self.persist_dir = persist_dir or settings.QUAD_DIR  
#         self.chunk_size = chunk_size or settings.VECTOR_CHUNK_SIZE
#         self.chunk_overlap = chunk_overlap or settings.VECTOR_CHUNK_OVERLAP

#         self.embeddings = HuggingFaceEmbeddings(
#             model_name="sentence-transformers/all-MiniLM-L6-v2"
#         )

#         self.llm = ChatGroq(
#             model="llama3-70b-8192",
#             temperature=0.2
#         )

#         self.vectorstore = Chroma(
#             collection_name="rag_docs",
#             embedding_function=self.embeddings,
#             persist_directory=self.persist_dir
#         )

#     # Index PDF and persist automatically
#     def index_pdf(self, pdf_path: str, metadata: dict | None = None) -> int:
#         loader = PyPDFLoader(pdf_path)
#         docs = loader.load()

#         splitter = RecursiveCharacterTextSplitter(
#             chunk_size=self.chunk_size,
#             chunk_overlap=self.chunk_overlap
#         )

#         split_docs = splitter.split_documents(docs)
#         #--   
#         ids=[]
#         for i, doc in enumerate(split_docs):
#             if metadata:
#                 doc.metadata.update(metadata)
#             doc.metadata["chunk"] = i
#             #--
#             ids.append(f"{metadata['doc_id']}-chunk-{i}")

#         self.vectorstore.add_documents(split_docs,ids=ids)#--
#         return len(split_docs)
    

#     def _clean_filters(self,filters: dict | None) -> dict | None:
#         if not filters:
#             return None
#         return {k: v for k, v in filters.items() if v is not None}



#     # Query with metadata filtering
#     def query(self,query_text: str,k: int = 4,filters: dict | None = None):
#         clean_filters =self._clean_filters(filters)

#         retriever = self.vectorstore.as_retriever(
#         search_type="similarity",
#         search_kwargs={
#             "k": k,
#             "filter": clean_filters
#         }
#     )

#         docs = retriever.invoke(query_text)
#         return "\n\n".join(d.page_content for d in docs)


#--------------------------------------------------------------------------------------------------------------













# import os
# from typing import Optional, List
# from langchain_community.document_loaders import PyPDFLoader
# from langchain_text_splitters import RecursiveCharacterTextSplitter
# from langchain_huggingface import HuggingFaceEmbeddings
# from langchain_groq import ChatGroq
# from langchain_core.documents import Document
# from qdrant_client import QdrantClient
# from qdrant_client.models import VectorParams, Distance, PointStruct, Filter, FieldCondition, MatchValue
# from src.core.config import settings
# from dotenv import load_dotenv

# load_dotenv()


# class RAGPipeline:
#     def __init__(
#         self,
#         persist_dir: Optional[str] = None,
#         chunk_size: Optional[int] = None,
#         chunk_overlap: Optional[int] = None,
#     ):
#         self.persist_dir = persist_dir or settings.QUAD_DIR
#         self.chunk_size = chunk_size or settings.VECTOR_CHUNK_SIZE
#         self.chunk_overlap = chunk_overlap or settings.VECTOR_CHUNK_OVERLAP

#         self.embeddings = HuggingFaceEmbeddings(
#             model_name="sentence-transformers/all-MiniLM-L6-v2"
#         )

#         self.llm = ChatGroq(
#             model="llama3-70b-8192",
#             temperature=0.2
#         )

#         # Initialize Qdrant local DB
#         self.vectorstore = QdrantClient(path=self.persist_dir)

#         # Ensure collection exists
#         if "rag_docs" not in [c.name for c in self.vectorstore.get_collections().collections]:
#             self.vectorstore.create_collection(
#                 collection_name="rag_docs",
#                 vectors_config=VectorParams(
#                     size=384,
#                     distance=Distance.COSINE
#                 )
#             )

#     # Index PDF and persist automatically
#     def index_pdf(self, pdf_path: str, metadata: dict | None = None) -> int:
#         loader = PyPDFLoader(pdf_path)
#         docs = loader.load()

#         splitter = RecursiveCharacterTextSplitter(
#             chunk_size=self.chunk_size,
#             chunk_overlap=self.chunk_overlap
#         )

#         split_docs = splitter.split_documents(docs)

#         points: List[PointStruct] = []
#         for i, doc in enumerate(split_docs):
#             payload = doc.metadata.copy() if doc.metadata else {}
#             if metadata:
#                 payload.update(metadata)
#             payload["chunk"] = i
#             # Generate vector embedding
#             vector = self.embeddings.embed_documents([doc.page_content])[0]
#             points.append(PointStruct(id=f"{pdf_path}_{i}", vector=vector, payload=payload))

#         self.vectorstore.upsert(collection_name="rag_docs", points=points)
#         return len(split_docs)

#     def _clean_filters(self, filters: dict | None) -> Filter | None:
#         if not filters:
#             return None
#         must_conditions = [FieldCondition(key=k, match=MatchValue(value=v)) for k, v in filters.items() if v is not None]
#         return Filter(must=must_conditions) if must_conditions else None

#     # Query with metadata filtering
#     def query(self, query_text: str, k: int = 4, filters: dict | None = None):
#         clean_filter = self._clean_filters(filters)
#         query_vector = self.embeddings.embed_query(query_text)

#         results = self.vectorstore.search(
#             collection_name="rag_docs",
#             query_vector=query_vector,
#             query_filter=clean_filter,
#             limit=k
#         )

#         return "\n\n".join(r.payload.get("text", "") for r in results)







