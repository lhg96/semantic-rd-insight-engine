"""
통합 파이프라인 실행 스크립트
데이터 수집 → 전처리 → 임베딩 → VectorDB 저장까지 한번에 실행
"""
import os
import sys
import json
from typing import List, Dict
from datetime import datetime

# 경로 추가
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.collectors.patent_collector import PatentCollector
from src.collectors.paper_collector import PaperCollector
from src.preprocessing.text_processor import TextProcessor
from src.embedding.sentence_embedder import SentenceEmbedder
from src.vectordb.qdrant_client import QdrantVectorDB


class Pipeline:
    """통합 파이프라인"""
    
    def __init__(self, config: Dict = None):
        """
        Args:
            config: 설정 딕셔너리
        """
        self.config = config or {}
        
        # 컴포넌트 초기화
        self.text_processor = TextProcessor()
        self.embedder = SentenceEmbedder()
        self.vector_db = QdrantVectorDB(use_memory=True)
        
        print("파이프라인 초기화 완료")
    
    def collect_data(self, queries: List[str]) -> List[Dict]:
        """
        데이터 수집
        
        Args:
            queries: 검색 쿼리 리스트
            
        Returns:
            수집된 문서 리스트
        """
        all_documents = []
        
        # 논문 수집 (API 키 불필요)
        paper_collector = PaperCollector()
        
        for query in queries:
            print(f"\n쿼리 '{query}'로 데이터 수집 중...")
            
            # arXiv 논문
            papers = paper_collector.search_arxiv(query, max_results=5)
            all_documents.extend(papers)
            print(f"  - 논문 {len(papers)}건 수집")
        
        return all_documents
    
    def preprocess_documents(self, documents: List[Dict]) -> List[Dict]:
        """
        문서 전처리
        
        Args:
            documents: 원본 문서 리스트
            
        Returns:
            전처리된 문서 리스트
        """
        print("\n문서 전처리 중...")
        processed_docs = []
        
        for doc in documents:
            # 텍스트 추출
            text = doc.get('abstract', '') or doc.get('content', '')
            
            if not text:
                continue
            
            # 전처리
            cleaned_text = self.text_processor.clean_text(text)
            
            # 청킹 (긴 텍스트는 나눔)
            if len(cleaned_text) > 1000:
                chunks = self.text_processor.chunk_text(cleaned_text, chunk_size=512)
                
                # 각 청크를 별도 문서로 생성
                for i, chunk in enumerate(chunks):
                    chunk_doc = doc.copy()
                    chunk_doc['text'] = chunk
                    chunk_doc['chunk_id'] = i
                    chunk_doc['is_chunked'] = True
                    processed_docs.append(chunk_doc)
            else:
                doc['text'] = cleaned_text
                doc['is_chunked'] = False
                processed_docs.append(doc)
        
        print(f"전처리 완료: {len(processed_docs)}개 문서")
        return processed_docs
    
    def embed_documents(self, documents: List[Dict]) -> List[Dict]:
        """
        문서 임베딩
        
        Args:
            documents: 전처리된 문서 리스트
            
        Returns:
            임베딩이 추가된 문서 리스트
        """
        print("\n문서 임베딩 중...")
        
        embedded_docs = self.embedder.encode_documents(
            documents,
            text_field='text',
            batch_size=32
        )
        
        print(f"임베딩 완료: {len(embedded_docs)}개 문서")
        return embedded_docs
    
    def store_in_vectordb(self, documents: List[Dict], collection_name: str = "documents"):
        """
        Vector DB에 저장
        
        Args:
            documents: 임베딩된 문서 리스트
            collection_name: 컬렉션명
        """
        print(f"\nVector DB에 저장 중 (컬렉션: {collection_name})...")
        
        # 컬렉션 생성
        self.vector_db.create_collection(
            collection_name,
            vector_size=self.embedder.embedding_dim,
            recreate=True
        )
        
        # 문서 삽입
        self.vector_db.insert_documents(collection_name, documents)
        
        print("저장 완료")
    
    def run(self, queries: List[str], save_path: str = None):
        """
        전체 파이프라인 실행
        
        Args:
            queries: 검색 쿼리 리스트
            save_path: 결과 저장 경로 (optional)
        """
        print("=" * 50)
        print("Semantic R&D Insight Engine - Pipeline")
        print("=" * 50)
        
        # 1. 데이터 수집
        documents = self.collect_data(queries)
        
        if not documents:
            print("수집된 문서가 없습니다.")
            return
        
        # 2. 전처리
        processed_docs = self.preprocess_documents(documents)
        
        # 3. 임베딩
        embedded_docs = self.embed_documents(processed_docs)
        
        # 4. Vector DB 저장
        self.store_in_vectordb(embedded_docs)
        
        # 5. 결과 저장 (optional)
        if save_path:
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            with open(save_path, 'w', encoding='utf-8') as f:
                json.dump(embedded_docs, f, ensure_ascii=False, indent=2)
            print(f"\n결과 저장: {save_path}")
        
        print("\n" + "=" * 50)
        print("파이프라인 실행 완료!")
        print(f"총 {len(embedded_docs)}개 문서 처리")
        print("=" * 50)
        
        return embedded_docs
    
    def search(self, query: str, limit: int = 5):
        """
        검색 수행
        
        Args:
            query: 검색 쿼리
            limit: 최대 결과 수
            
        Returns:
            검색 결과
        """
        print(f"\n검색 쿼리: '{query}'")
        
        # 쿼리 임베딩
        query_vector = self.embedder.encode(query)
        
        # 검색
        results = self.vector_db.search(
            collection_name="documents",
            query_vector=query_vector,
            limit=limit
        )
        
        # 결과 출력
        print(f"\n검색 결과 {len(results)}건:")
        for i, result in enumerate(results, 1):
            payload = result['payload']
            print(f"\n{i}. [{payload.get('type', 'unknown')}] {payload.get('title', 'N/A')}")
            print(f"   유사도: {result['score']:.4f}")
            print(f"   출처: {payload.get('source', 'N/A')}")
            text = payload.get('text', '')[:100]
            print(f"   내용: {text}...")
        
        return results


if __name__ == "__main__":
    # 파이프라인 실행 예시
    pipeline = Pipeline()
    
    # 데이터 수집 및 처리
    queries = [
        "스마트시티 IoT",
        "인공지능 농업",
        "데이터 분석"
    ]
    
    documents = pipeline.run(
        queries=queries,
        save_path="data/processed/pipeline_output.json"
    )
    
    # 검색 테스트
    if documents:
        pipeline.search("스마트 농업 기술", limit=5)
        pipeline.search("도시 데이터 분석", limit=5)
