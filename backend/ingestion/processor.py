import os
import hashlib
import uuid
from typing import List, Optional
from pathlib import Path
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import pymupdf

from core.config import settings
from core.database import sync_session_maker
from models.document import Document, DocumentChunk, DocumentStatus
from rag.embeddings import get_embedding_model


class DocumentProcessor:
    def __init__(self):
        self.embedding_model = get_embedding_model()
        self.chunk_size = settings.CHUNK_SIZE
        self.chunk_overlap = settings.CHUNK_OVERLAP
        self.upload_dir = Path("./uploads")
        self.upload_dir.mkdir(exist_ok=True)

    def extract_text_from_pdf(self, file_path: str) -> List[dict]:
        pages = []
        try:
            doc = pymupdf.open(file_path)
            for page_num, page in enumerate(doc, start=1):
                text = page.get_text()
                if text.strip():
                    pages.append({
                        "content": text,
                        "page_number": page_num
                    })
            doc.close()
        except Exception as e:
            print(f"Error extracting PDF: {e}")
        return pages

    def extract_text_from_docx(self, file_path: str) -> List[dict]:
        try:
            from docx import Document as DocxDocument
            doc = DocxDocument(file_path)
            text = "\n".join([para.text for para in doc.paragraphs])
            return [{"content": text, "page_number": 1}]
        except Exception as e:
            print(f"Error extracting DOCX: {e}")
            return []

    def extract_text_from_txt(self, file_path: str) -> List[dict]:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
            return [{"content": content, "page_number": 1}]
        except Exception as e:
            print(f"Error extracting TXT: {e}")
            return []

    def extract_text_from_markdown(self, file_path: str) -> List[dict]:
        return self.extract_text_from_txt(file_path)

    def extract_text(self, file_path: str, file_type: str) -> List[dict]:
        extractors = {
            "pdf": self.extract_text_from_pdf,
            "docx": self.extract_text_from_docx,
            "doc": self.extract_text_from_docx,
            "txt": self.extract_text_from_txt,
            "md": self.extract_text_from_markdown,
            "markdown": self.extract_text_from_markdown
        }
        extractor = extractors.get(file_type.lower())
        if extractor:
            return extractor(file_path)
        return []

    def semantic_chunking(self, text: str) -> List[str]:
        sentences = text.replace("\n", " ").split(". ")
        chunks = []
        current_chunk = []
        current_length = 0

        for sentence in sentences:
            sentence = sentence.strip() + "."
            if not sentence or sentence == ".":
                continue

            sentence_length = len(sentence.split())

            if current_length + sentence_length > self.chunk_size and current_chunk:
                chunks.append(" ".join(current_chunk))
                overlap_sentences = " ".join(current_chunk[-2:])
                current_chunk = [overlap_sentences, sentence]
                current_length = len(overlap_sentences.split()) + sentence_length
            else:
                current_chunk.append(sentence)
                current_length += sentence_length

        if current_chunk:
            chunks.append(" ".join(current_chunk))

        return [chunk for chunk in chunks if chunk.strip()]

    def process_document(self, document_id: str) -> bool:
        from rag.vector_store import VectorStore

        with sync_session_maker() as db:
            result = db.execute(select(Document).where(Document.id == document_id))
            document = result.scalar_one_or_none()

            if not document:
                return False

            document.status = DocumentStatus.PROCESSING.value
            db.commit()

            try:
                pages = self.extract_text(document.file_path, document.file_type)

                for page_data in pages:
                    chunks = self.semantic_chunking(page_data["content"])

                    for idx, chunk_text in enumerate(chunks):
                        chunk_id = str(uuid.uuid4())
                        embedding = self.embedding_model.embed_query(chunk_text)

                        chunk = DocumentChunk(
                            id=uuid.UUID(chunk_id),
                            document_id=document.id,
                            chunk_index=idx,
                            content=chunk_text,
                            embedding_id=chunk_id,
                            page_number=page_data.get("page_number")
                        )
                        db.add(chunk)

                        vector_store = VectorStore()
                        vector_store.add_embedding(chunk_id, embedding, {
                            "document_id": str(document.id),
                            "chunk_index": idx,
                            "content": chunk_text,
                            "page_number": page_data.get("page_number")
                        })

                document.status = DocumentStatus.COMPLETED.value
                db.commit()
                return True

            except Exception as e:
                document.status = DocumentStatus.FAILED.value
                document.error_message = str(e)
                db.commit()
                return False

    def delete_document_chunks(self, document_id: str):
        with sync_session_maker() as db:
            result = db.execute(select(DocumentChunk).where(DocumentChunk.document_id == document_id))
            chunks = result.scalars().all()

            from rag.vector_store import VectorStore
            vector_store = VectorStore()

            for chunk in chunks:
                if chunk.embedding_id:
                    vector_store.delete_embedding(chunk.embedding_id)
                db.delete(chunk)

            db.commit()


processor = DocumentProcessor()

def process_document_background(document_id: str, file_path: str, file_type: str):
    """Process document in background - extract text and create chunks"""
    try:
        print(f"Processing document {document_id}...")
        
        # Extract text based on file type
        if file_type == 'pdf':
            pages = processor.extract_text_from_pdf(file_path)
        elif file_type in ['docx', 'doc']:
            pages = processor.extract_text_from_docx(file_path)
        elif file_type in ['txt', 'md', 'markdown']:
            pages = processor.extract_text_from_txt(file_path)
        else:
            print(f"Unknown file type: {file_type}")
            return
        
        # Create chunks
        all_chunks = []
        for page in pages:
            chunks = processor.semantic_chunking(page['content'])
            for idx, chunk_text in enumerate(chunks):
                all_chunks.append({
                    'content': chunk_text,
                    'page_number': page['page_number'],
                    'chunk_index': idx
                })
        
        # Save chunks to DB
        from core.database import sync_session_maker
        from models.document import DocumentChunk
        
        with sync_session_maker() as db:
            for chunk_data in all_chunks:
                chunk = DocumentChunk(
                    id=str(uuid.uuid4()),
                    document_id=document_id,
                    chunk_index=chunk_data['chunk_index'],
                    content=chunk_data['content'],
                    embedding_id=str(uuid.uuid4()),
                    page_number=chunk_data['page_number']
                )
                db.add(chunk)
            
            db.commit()
        
        print(f"Created {len(all_chunks)} chunks for document {document_id}")
        
    except Exception as e:
        print(f"Error processing document: {e}")