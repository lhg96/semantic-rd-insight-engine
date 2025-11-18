"""
FastAPI 기반 검색 API
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict
import sys
import os

# 상위 디렉토리를 Python 경로에 추가
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from embedding.sentence_embedder import SentenceEmbedder
from vectordb.qdrant_client import QdrantVectorDB


app = FastAPI(
    title="Semantic R&D Insight Engine API",
    description="특허·사업공고·논문 유사도 검색 API",
    version="0.1.0"
)

# 전역 객체
embedder = None
vector_db = None


class SearchRequest(BaseModel):
    """검색 요청 모델"""
    query: str
    limit: int = 10
    score_threshold: Optional[float] = None
    doc_type: Optional[str] = None  # 'patent', 'paper', 'announcement'


class SearchResult(BaseModel):
    """검색 결과 모델"""
    id: str
    title: str
    content: str
    type: str
    source: str
    score: float


@app.on_event("startup")
async def startup_event():
    """서버 시작 시 모델 로딩"""
    global embedder, vector_db
    
    print("모델 로딩 중...")
    embedder = SentenceEmbedder()
    
    print("Vector DB 연결 중...")
    vector_db = QdrantVectorDB(use_memory=True)  # 실제 운영시 use_memory=False
    
    print("API 서버 준비 완료!")


@app.get("/")
async def root():
    """루트 엔드포인트"""
    return {
        "message": "Semantic R&D Insight Engine API",
        "version": "0.1.0",
        "endpoints": {
            "search": "/search",
            "health": "/health"
        }
    }


@app.get("/health")
async def health_check():
    """헬스 체크"""
    return {
        "status": "healthy",
        "embedder": "loaded" if embedder else "not loaded",
        "vector_db": "connected" if vector_db else "not connected"
    }


@app.post("/search", response_model=List[SearchResult])
async def search_documents(request: SearchRequest):
    """
    유사 문서 검색
    
    Args:
        request: 검색 요청
        
    Returns:
        검색 결과 리스트
    """
    if not embedder or not vector_db:
        raise HTTPException(status_code=503, detail="서비스가 준비되지 않았습니다")
    
    try:
        # 쿼리 임베딩
        query_vector = embedder.encode(request.query, convert_to_numpy=True)
        
        # 필터 조건 생성
        filter_conditions = {}
        if request.doc_type:
            filter_conditions['type'] = request.doc_type
        
        # 벡터 검색
        results = vector_db.search(
            collection_name="documents",
            query_vector=query_vector,
            limit=request.limit,
            score_threshold=request.score_threshold,
            filter_conditions=filter_conditions if filter_conditions else None
        )
        
        # 결과 포맷팅
        formatted_results = []
        for result in results:
            payload = result['payload']
            formatted_results.append(
                SearchResult(
                    id=payload.get('id', str(result['id'])),
                    title=payload.get('title', ''),
                    content=payload.get('abstract', payload.get('content', '')),
                    type=payload.get('type', 'unknown'),
                    source=payload.get('source', 'unknown'),
                    score=result['score']
                )
            )
        
        return formatted_results
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"검색 오류: {str(e)}")


@app.post("/embed")
async def embed_text(text: str):
    """
    텍스트 임베딩 생성
    
    Args:
        text: 입력 텍스트
        
    Returns:
        임베딩 벡터
    """
    if not embedder:
        raise HTTPException(status_code=503, detail="임베더가 로드되지 않았습니다")
    
    try:
        embedding = embedder.encode(text, convert_to_numpy=True)
        return {
            "text": text,
            "embedding": embedding.tolist(),
            "dimension": len(embedding)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"임베딩 오류: {str(e)}")


@app.get("/collections")
async def list_collections():
    """컬렉션 목록 조회"""
    if not vector_db:
        raise HTTPException(status_code=503, detail="Vector DB가 연결되지 않았습니다")
    
    try:
        collections = vector_db.client.get_collections().collections
        return {
            "collections": [
                {
                    "name": col.name,
                } for col in collections
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"조회 오류: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
