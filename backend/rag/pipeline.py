import time
from typing import List, Dict, Tuple, Optional
from core.config import settings
from rag.embeddings import embedding_service
from rag.vector_store import vector_store
from rag.retrieval import bm25_retrieval
from rag.reranking import reranker
from rag.memory import memory


class RAGPipeline:
    def __init__(self):
        self.default_model = settings.DEFAULT_MODEL
        self.bm25_top_k = settings.BM25_TOP_K
        self.faiss_top_k = settings.FAISS_TOP_K
        self.rerank_top_k = settings.RERANK_TOP_K
        self.demo_mode = settings.DEMO_MODE
        
        self.client = None
        if not self.demo_mode and settings.OPENROUTER_API_KEY:
            from openai import AsyncOpenAI
            self.client = AsyncOpenAI(
                api_key=settings.OPENROUTER_API_KEY,
                base_url=settings.OPENROUTER_BASE_URL
            )

    def expand_query(self, query: str) -> str:
        expanded = query
        if "how" in query.lower() or "what" in query.lower():
            expanded = f"Explain in detail: {query}"
        elif "debug" in query.lower() or "error" in query.lower() or "issue" in query.lower():
            expanded = f"Troubleshooting steps for: {query}"
        return expanded

    def hybrid_retrieval(
        self,
        query: str,
        top_k: int = 20
    ) -> List[Tuple[str, float, Dict]]:
        bm25_results = []
        try:
            bm25_results = bm25_retrieval.search(query, top_k)
        except Exception as e:
            print(f"BM25 search failed: {e}")

        faiss_results = []
        try:
            expanded_query = self.expand_query(query)
            query_embedding = embedding_service.embed_query(expanded_query)
            faiss_results = vector_store.search(query_embedding, top_k)
        except Exception as e:
            print(f"FAISS search failed: {e}")

        all_results = {}
        seen_contents = set()

        for doc_id, score, metadata in bm25_results:
            content_key = metadata.get("content", "")[:100]
            if content_key not in seen_contents:
                all_results[doc_id] = (doc_id, score, metadata)
                seen_contents.add(content_key)

        for doc_id, score, metadata in faiss_results:
            content_key = metadata.get("content", "")[:100]
            if content_key not in seen_contents:
                all_results[doc_id] = (doc_id, score, metadata)
                seen_contents.add(content_key)
            elif doc_id in all_results:
                old_doc_id, old_score, old_metadata = all_results[doc_id]
                new_score = old_score + (1.0 / (score + 0.1))
                all_results[doc_id] = (doc_id, new_score, old_metadata)

        return list(all_results.values())

    def rerank_results(
        self,
        query: str,
        results: List[Tuple[str, float, Dict]]
    ) -> List[Tuple[str, float, Dict]]:
        try:
            return reranker.rerank(query, results, self.rerank_top_k)
        except Exception as e:
            print(f"Reranking failed: {e}")
            return results[:self.rerank_top_k]

    def build_context(
        self,
        query: str,
        results: List[Tuple[str, float, Dict]],
        max_context_length: int = 1500
    ) -> Tuple[str, List[Dict]]:
        context_parts = []
        sources = []

        for doc_id, score, metadata in results:
            content = metadata.get("content", "")
            if len("\n".join(context_parts)) + len(content) < max_context_length:
                context_parts.append(content)
                sources.append({
                    "id": doc_id,
                    "content": content[:200],
                    "score": score,
                    "page_number": metadata.get("page_number")
                })

        context = "\n".join(context_parts)
        return context, sources

    def _format_context(self, context: str) -> str:
        """Format context for better readability"""
        if not context:
            return "No relevant content found."
        
        lines = context.split('\n')
        formatted = []
        buffer = []
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            if line.isupper() or 'SECTION' in line:
                if buffer:
                    formatted.append('\n'.join(buffer))
                    buffer = []
                formatted.append(f"\n🔹 {line}\n")
            elif line.startswith(('- ', '•')):
                buffer.append(line)
            elif '[' in line and ']' in line:
                formatted.append(f"  {line}")
            else:
                buffer.append(line)
        
        if buffer:
            formatted.append('\n'.join(buffer))
        
        result = '\n'.join(formatted)
        return result if result.strip() else context[:1500]

    def generate_demo_response(self, query: str, context: str, sources: List[Dict]) -> str:
        """Generate a demo response without using LLM"""
        if not sources:
            return f"""## 📖 No documents found

I couldn't find any documents in the system yet.

**To get started:**
1. Upload PDF, DOCX, or TXT files
2. Ask questions about their content

**To enable AI answers:** Get an API key from [OpenRouter](https://openrouter.ai)
"""
        
        return f"""## 📋 Answer from your documents

{self._format_context(context)}

---

💡 **To enable AI-powered answers:**
Get a free API key from [OpenRouter](https://openrouter.ai) and set:
```
OPENROUTER_API_KEY=your_key
DEMO_MODE=false
```"""

    def generate_response(
        self,
        query: str,
        context: str,
        conversation_history: List[Dict],
        stream_callback: Optional[callable] = None,
        sources: Optional[List[Dict]] = None
    ) -> str:
        if self.demo_mode or not self.client:
            return self.generate_demo_response(query, context, sources or [])

        system_prompt = """You are an expert AI assistant. Use markdown formatting.
Be concise and helpful. Cite sources when available."""

        messages = [
            {"role": "system", "content": system_prompt}
        ]

        for hist_msg in conversation_history[-5:]:
            messages.append({
                "role": hist_msg.get("role", "user"),
                "content": hist_msg.get("content", "")
            })

        user_message = f"Context:\n{context}\n\nQuestion: {query}"
        messages.append({"role": "user", "content": user_message})

        try:
            response = self.client.chat.completions.create(
                model=self.default_model,
                messages=messages,
                temperature=0.7,
                max_tokens=2000,
                stream=stream_callback is not None
            )

            if stream_callback:
                full_response = ""
                for chunk in response:
                    if chunk.choices and chunk.choices[0].delta.content:
                        token = chunk.choices[0].delta.content
                        full_response += token
                        stream_callback(token)
                return full_response
            else:
                return response.choices[0].message.content

        except Exception as e:
            fallback_model = settings.FALLBACK_MODEL
            try:
                response = self.client.chat.completions.create(
                    model=fallback_model,
                    messages=messages,
                    temperature=0.7,
                    max_tokens=2000
                )
                return response.choices[0].message.content
            except:
                return self.generate_demo_response(query, context, sources or [])

    def process(
        self,
        query: str,
        conversation_id: str,
        stream_callback: Optional[callable] = None
    ) -> Dict:
        start_time = time.time()

        history = memory.get_context_messages(conversation_id, settings.MEMORY_WINDOW_MESSAGES)

        retrieval_start = time.time()
        raw_results = self.hybrid_retrieval(query)
        retrieval_time = int((time.time() - retrieval_start) * 1000)

        reranked_results = self.rerank_results(query, raw_results)

        context, sources = self.build_context(query, reranked_results)

        response = self.generate_response(query, context, history, stream_callback, sources)

        total_time = int((time.time() - start_time) * 1000)

        return {
            "response": response,
            "sources": sources,
            "retrieval_latency_ms": retrieval_time,
            "total_latency_ms": total_time,
            "results_count": len(reranked_results),
            "demo_mode": self.demo_mode
        }


pipeline = RAGPipeline()