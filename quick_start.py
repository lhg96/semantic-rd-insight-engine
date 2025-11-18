"""
샘플 데이터를 사용한 빠른 시작 스크립트
"""
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.preprocessing.text_processor import TextProcessor
from src.embedding.sentence_embedder import SentenceEmbedder
from src.vectordb.qdrant_client import QdrantVectorDB


def main():
    print("=" * 60)
    print("Semantic R&D Insight Engine - Quick Start")
    print("=" * 60)
    
    # 샘플 문서
    sample_documents = [
        {
            "id": "1",
            "title": "스마트팜 IoT 센서 기반 작물 생육 모니터링 시스템",
            "abstract": "본 연구는 IoT 센서를 활용하여 온도, 습도, 토양 수분 등을 실시간으로 모니터링하고 "
                       "인공지능 기반 분석을 통해 최적의 재배 환경을 제공하는 스마트팜 시스템을 제안한다.",
            "type": "patent",
            "source": "KIPRIS"
        },
        {
            "id": "2",
            "title": "AI 기반 수질 오염 예측 및 관리 시스템",
            "abstract": "딥러닝 모델을 이용한 수질 데이터 분석을 통해 오염도를 예측하고, "
                       "실시간 모니터링으로 수질 관리의 효율성을 높이는 시스템",
            "type": "paper",
            "source": "arXiv"
        },
        {
            "id": "3",
            "title": "스마트시티 교통 데이터 분석 플랫폼 구축 사업",
            "abstract": "도시 교통 데이터를 수집·분석하여 교통 흐름을 최적화하고 "
                       "시민들에게 실시간 교통 정보를 제공하는 플랫폼 개발",
            "type": "announcement",
            "source": "K-Startup"
        },
        {
            "id": "4",
            "title": "빅데이터 기반 농작물 병해충 조기 진단 시스템",
            "abstract": "이미지 인식 기술과 빅데이터 분석을 결합하여 농작물의 병해충을 조기에 발견하고 "
                       "적절한 대응 방안을 제시하는 시스템",
            "type": "patent",
            "source": "KIPRIS"
        },
        {
            "id": "5",
            "title": "블록체인 기반 스마트 계약 시스템",
            "abstract": "블록체인 기술을 활용하여 투명하고 안전한 계약 체결 및 이행을 보장하는 "
                       "분산 원장 기반 스마트 계약 플랫폼",
            "type": "paper",
            "source": "Semantic Scholar"
        }
    ]
    
    print(f"\n✅ {len(sample_documents)}개 샘플 문서 준비 완료")
    
    # 1. 텍스트 전처리
    print("\n[1/4] 텍스트 전처리 중...")
    processor = TextProcessor()
    
    for doc in sample_documents:
        text = doc['abstract']
        doc['text'] = processor.clean_text(text)
    
    print("✅ 전처리 완료")
    
    # 2. 임베딩 생성
    print("\n[2/4] 문서 임베딩 중...")
    embedder = SentenceEmbedder()
    
    texts = [doc['text'] for doc in sample_documents]
    embeddings = embedder.encode(texts, show_progress=False)
    
    for doc, emb in zip(sample_documents, embeddings):
        doc['embedding'] = emb.tolist()
    
    print(f"✅ 임베딩 완료 (차원: {len(embeddings[0])})")
    
    # 3. Vector DB에 저장
    print("\n[3/4] Vector DB에 저장 중...")
    db = QdrantVectorDB(use_memory=True)
    
    db.create_collection("demo_docs", vector_size=embedder.embedding_dim)
    db.insert_documents("demo_docs", sample_documents)
    
    print("✅ 저장 완료")
    
    # 4. 검색 테스트
    print("\n[4/4] 검색 테스트")
    print("-" * 60)
    
    test_queries = [
        "스마트 농업 기술",
        "수질 분석",
        "교통 데이터"
    ]
    
    for query in test_queries:
        print(f"\n🔍 쿼리: '{query}'")
        
        # 쿼리 임베딩
        query_vector = embedder.encode(query)
        
        # 검색
        results = db.search("demo_docs", query_vector, limit=3)
        
        # 결과 출력
        print(f"   상위 {len(results)}개 결과:")
        for i, result in enumerate(results, 1):
            payload = result['payload']
            print(f"   {i}. [{payload['type']}] {payload['title']}")
            print(f"      유사도: {result['score']:.4f} | 출처: {payload['source']}")
    
    print("\n" + "=" * 60)
    print("✨ Quick Start 완료!")
    print("=" * 60)
    print("\n다음 단계:")
    print("  1. 실제 API 키로 데이터 수집: python pipeline.py")
    print("  2. API 서버 실행: cd src/api && python main.py")
    print("  3. API 문서 확인: http://localhost:8000/docs")


if __name__ == "__main__":
    main()
