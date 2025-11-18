"""
Qdrant Vector DB 클라이언트
"""
from typing import List, Dict, Optional, Union
from qdrant_client import QdrantClient
from qdrant_client.models import (
    VectorParams, 
    Distance, 
    PointStruct,
    Filter,
    FieldCondition,
    MatchValue
)
import numpy as np


class QdrantVectorDB:
    """Qdrant Vector Database 클라이언트"""
    
    def __init__(
        self, 
        host: str = "localhost", 
        port: int = 6333,
        use_memory: bool = False
    ):
        """
        Args:
            host: Qdrant 서버 호스트
            port: Qdrant 서버 포트
            use_memory: 메모리 모드 사용 여부 (테스트용)
        """
        if use_memory:
            self.client = QdrantClient(":memory:")
            print("Qdrant 메모리 모드로 초기화")
        else:
            self.client = QdrantClient(host=host, port=port)
            print(f"Qdrant 연결: {host}:{port}")
    
    def create_collection(
        self, 
        collection_name: str, 
        vector_size: int,
        distance: str = "Cosine",
        recreate: bool = False
    ):
        """
        컬렉션 생성
        
        Args:
            collection_name: 컬렉션명
            vector_size: 벡터 차원
            distance: 거리 측정 방식 (Cosine, Euclid, Dot)
            recreate: 기존 컬렉션 삭제 후 재생성 여부
        """
        distance_map = {
            "Cosine": Distance.COSINE,
            "Euclid": Distance.EUCLID,
            "Dot": Distance.DOT
        }
        
        if recreate and self.collection_exists(collection_name):
            self.client.delete_collection(collection_name)
            print(f"기존 컬렉션 삭제: {collection_name}")
        
        if not self.collection_exists(collection_name):
            self.client.create_collection(
                collection_name=collection_name,
                vectors_config=VectorParams(
                    size=vector_size, 
                    distance=distance_map.get(distance, Distance.COSINE)
                )
            )
            print(f"컬렉션 생성 완료: {collection_name}")
        else:
            print(f"컬렉션 이미 존재: {collection_name}")
    
    def collection_exists(self, collection_name: str) -> bool:
        """
        컬렉션 존재 여부 확인
        
        Args:
            collection_name: 컬렉션명
            
        Returns:
            존재 여부
        """
        collections = self.client.get_collections().collections
        return any(col.name == collection_name for col in collections)
    
    def insert_documents(
        self, 
        collection_name: str,
        documents: List[Dict],
        vector_field: str = 'embedding',
        id_field: str = 'id'
    ):
        """
        문서 삽입
        
        Args:
            collection_name: 컬렉션명
            documents: 문서 리스트
            vector_field: 벡터가 저장된 필드명
            id_field: ID 필드명
        """
        points = []
        
        for i, doc in enumerate(documents):
            # ID 생성
            point_id = doc.get(id_field, i)
            if isinstance(point_id, str):
                point_id = hash(point_id) % (10 ** 8)  # 문자열 ID를 숫자로 변환
            
            # 벡터 추출
            vector = doc.get(vector_field, [])
            if isinstance(vector, np.ndarray):
                vector = vector.tolist()
            
            # 페이로드 생성 (벡터 제외한 나머지 데이터)
            payload = {k: v for k, v in doc.items() if k != vector_field}
            
            point = PointStruct(
                id=point_id,
                vector=vector,
                payload=payload
            )
            points.append(point)
        
        # 배치 삽입
        self.client.upload_points(
            collection_name=collection_name,
            points=points
        )
        
        print(f"문서 {len(points)}개 삽입 완료")
    
    def search(
        self,
        collection_name: str,
        query_vector: Union[List[float], np.ndarray],
        limit: int = 10,
        score_threshold: Optional[float] = None,
        filter_conditions: Optional[Dict] = None
    ) -> List[Dict]:
        """
        유사도 검색
        
        Args:
            collection_name: 컬렉션명
            query_vector: 쿼리 벡터
            limit: 최대 결과 수
            score_threshold: 최소 유사도 임계값
            filter_conditions: 필터 조건 (예: {'source': 'patent'})
            
        Returns:
            검색 결과 리스트
        """
        if isinstance(query_vector, np.ndarray):
            query_vector = query_vector.tolist()
        
        # 필터 생성
        query_filter = None
        if filter_conditions:
            from qdrant_client.models import Filter as QdrantFilter, FieldCondition as QdrantFieldCondition, MatchValue as QdrantMatchValue
            conditions = []
            for key, value in filter_conditions.items():
                conditions.append(
                    QdrantFieldCondition(
                        key=key,
                        match=QdrantMatchValue(value=value)
                    )
                )
            query_filter = QdrantFilter(must=conditions)
        
        # 검색 실행 (scroll 사용하여 모든 포인트 가져온 후 수동 유사도 계산)
        # 이는 간단한 구현이며, 대용량 데이터에는 적합하지 않음
        from qdrant_client.models import ScrollRequest
        
        all_points, _ = self.client.scroll(
            collection_name=collection_name,
            limit=1000,
            with_vectors=True,
            with_payload=True
        )
        
        # 코사인 유사도 계산
        results = []
        query_vec = np.array(query_vector)
        query_norm = np.linalg.norm(query_vec)
        
        for point in all_points:
            if hasattr(point, 'vector') and point.vector:
                point_vec = np.array(point.vector)
                point_norm = np.linalg.norm(point_vec)
                
                if query_norm > 0 and point_norm > 0:
                    similarity = np.dot(query_vec, point_vec) / (query_norm * point_norm)
                    
                    if score_threshold is None or similarity >= score_threshold:
                        results.append({
                            'id': point.id,
                            'score': float(similarity),
                            'payload': point.payload if hasattr(point, 'payload') else {}
                        })
        
        # 유사도 순으로 정렬
        results.sort(key=lambda x: x['score'], reverse=True)
        
        # 상위 N개만 반환
        return results[:limit]
    
    def get_collection_info(self, collection_name: str) -> Dict:
        """
        컬렉션 정보 조회
        
        Args:
            collection_name: 컬렉션명
            
        Returns:
            컬렉션 정보
        """
        info = self.client.get_collection(collection_name)
        return {
            'name': collection_name,
            'points_count': info.points_count if hasattr(info, 'points_count') else 0,
            'status': info.status if hasattr(info, 'status') else 'unknown'
        }
    
    def delete_collection(self, collection_name: str):
        """
        컬렉션 삭제
        
        Args:
            collection_name: 컬렉션명
        """
        self.client.delete_collection(collection_name)
        print(f"컬렉션 삭제 완료: {collection_name}")


if __name__ == "__main__":
    # 테스트 코드
    db = QdrantVectorDB(use_memory=True)
    
    # 컬렉션 생성
    db.create_collection("test_docs", vector_size=768)
    
    # 샘플 문서
    sample_docs = [
        {
            'id': '1',
            'text': '인공지능 기술',
            'embedding': np.random.rand(768).tolist(),
            'type': 'patent'
        },
        {
            'id': '2',
            'text': '스마트팜 시스템',
            'embedding': np.random.rand(768).tolist(),
            'type': 'paper'
        }
    ]
    
    # 문서 삽입
    db.insert_documents("test_docs", sample_docs)
    
    # 검색
    query = np.random.rand(768)
    results = db.search("test_docs", query, limit=2)
    
    print(f"\n검색 결과: {len(results)}건")
    for i, result in enumerate(results, 1):
        print(f"{i}. 유사도: {result['score']:.4f}, 텍스트: {result['payload']['text']}")
