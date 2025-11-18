"""
전체 시스템 데모 - 샘플 데이터로 완전한 파이프라인 실행
"""
import sys
import os
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.preprocessing.text_processor import TextProcessor
from src.embedding.sentence_embedder import SentenceEmbedder
from src.vectordb.qdrant_client import QdrantVectorDB


def create_sample_data():
    """풍부한 샘플 데이터 생성"""
    return [
        # 특허 데이터
        {
            "id": "patent_001",
            "title": "스마트팜 IoT 센서 기반 실시간 작물 생육 환경 모니터링 시스템",
            "abstract": """
            본 발명은 IoT 센서를 활용하여 온도, 습도, 토양 수분, 일조량, CO2 농도 등을 
            실시간으로 모니터링하고 인공지능 기반 데이터 분석을 통해 최적의 재배 환경을 제공하는 
            스마트팜 시스템에 관한 것이다. 빅데이터 분석을 통해 작물의 생육 패턴을 학습하고, 
            자동으로 온실 환경을 제어하여 생산성을 극대화한다. 모바일 앱을 통해 원격 모니터링 및 
            제어가 가능하며, 병해충 조기 감지 기능도 포함한다.
            """,
            "applicant": "한국농업기술연구소",
            "application_date": "2024-03-15",
            "type": "patent",
            "source": "KIPRIS",
            "keywords": ["IoT", "스마트팜", "농업", "센서", "AI", "자동화"]
        },
        {
            "id": "patent_002",
            "title": "딥러닝 기반 수질 오염 실시간 예측 및 관리 플랫폼",
            "abstract": """
            본 발명은 딥러닝 모델을 이용한 수질 데이터 분석 시스템이다. 다양한 수질 지표
            (pH, DO, BOD, COD, 탁도 등)를 실시간으로 측정하고, LSTM 네트워크를 통해 
            오염도를 예측한다. 클라우드 기반 플랫폼으로 구축되어 다수의 측정소에서 데이터를 
            수집하고 통합 분석한다. 조기 경보 시스템을 통해 수질 이상 징후를 신속하게 감지하며,
            정부 및 지자체의 수질 관리 정책 수립에 활용될 수 있다.
            """,
            "applicant": "환경기술주식회사",
            "application_date": "2024-05-20",
            "type": "patent",
            "source": "KIPRIS",
            "keywords": ["딥러닝", "수질", "환경", "예측", "모니터링"]
        },
        {
            "id": "patent_003",
            "title": "컴퓨터 비전 기반 농작물 병해충 자동 진단 시스템",
            "abstract": """
            본 발명은 이미지 인식 기술과 빅데이터 분석을 결합하여 농작물의 병해충을 
            조기에 발견하고 적절한 대응 방안을 제시하는 시스템이다. CNN 모델을 사용하여 
            잎의 변색, 반점, 기형 등을 분석하고 60여 종의 병해충을 95% 이상의 정확도로 
            식별한다. 농업인은 스마트폰으로 작물을 촬영하여 즉시 진단 결과를 받을 수 있으며,
            처방전과 방제 방법도 함께 제공받는다. 기상 데이터와 연동하여 병해충 발생을 예측한다.
            """,
            "applicant": "농업ICT융합센터",
            "application_date": "2024-02-10",
            "type": "patent",
            "source": "KIPRIS",
            "keywords": ["컴퓨터비전", "병해충", "농업", "AI", "진단"]
        },
        
        # 사업공고 데이터
        {
            "id": "announcement_001",
            "title": "2024년 스마트시티 교통 데이터 분석 플랫폼 구축 사업",
            "content": """
            [사업 목적]
            도시 교통 데이터를 수집·분석하여 교통 흐름을 최적화하고 시민들에게 
            실시간 교통 정보를 제공하는 통합 플랫폼을 개발한다.
            
            [지원 내용]
            - 총 사업비: 50억원 (정부지원 70%, 민간부담 30%)
            - 사업 기간: 2024.07 ~ 2026.06 (2년)
            - 지원 분야: 교통데이터 수집, AI 분석, 플랫폼 구축
            
            [핵심 기술]
            - 차량 센서 및 CCTV 데이터 통합
            - 실시간 교통량 예측 AI 모델
            - 신호등 자동 제어 시스템
            - 시민 참여형 교통정보 앱
            
            [신청 자격]
            중소기업, 중견기업, 대학, 연구소 등
            IoT, 빅데이터, AI 분야 기술 보유 기관
            """,
            "organization": "국토교통부",
            "start_date": "2024-06-01",
            "end_date": "2024-06-30",
            "type": "announcement",
            "source": "K-Startup",
            "keywords": ["스마트시티", "교통", "데이터분석", "AI", "IoT"]
        },
        {
            "id": "announcement_002",
            "title": "친환경 에너지 관리 시스템(EMS) 개발 지원 사업",
            "content": """
            [사업 개요]
            신재생에너지 통합 관리 및 에너지 효율 최적화를 위한 지능형 
            에너지 관리 시스템(EMS) 개발을 지원합니다.
            
            [지원 규모]
            - 과제당 최대 3억원
            - 10개 과제 선정
            - 개발기간: 1년
            
            [필수 요구사항]
            - 태양광, 풍력 등 신재생에너지 연동
            - 실시간 에너지 사용량 모니터링
            - AI 기반 에너지 수요 예측
            - ESS(에너지저장장치) 연계
            - 블록체인 기반 에너지 거래 플랫폼
            
            [우대사항]
            - 실증 파일럿 구축 경험
            - 에너지 관련 특허 보유
            - 해외 진출 계획
            """,
            "organization": "산업통상자원부",
            "start_date": "2024-04-01",
            "end_date": "2024-05-15",
            "type": "announcement",
            "source": "NTIS",
            "keywords": ["에너지", "EMS", "신재생", "AI", "블록체인"]
        },
        {
            "id": "announcement_003",
            "title": "AI 기반 의료 데이터 분석 플랫폼 개발 과제",
            "content": """
            [과제 목표]
            의료 빅데이터를 활용한 질병 예측, 진단 보조, 맞춤형 치료 추천 시스템 개발
            
            [지원 내용]
            - 연구개발비: 과제당 5억원
            - 5개 컨소시엄 선정
            - 수행기간: 24개월
            
            [연구 범위]
            - 의료영상 AI 분석 (CT, MRI, X-ray)
            - 전자의무기록(EMR) 데이터 마이닝
            - 유전체 데이터 분석
            - 개인 맞춤형 건강관리 서비스
            - 의료데이터 보안 및 개인정보 보호
            
            [참여 자격]
            의료기관, 대학병원, AI 전문기업, 연구기관 컨소시엄 구성 필수
            """,
            "organization": "보건복지부",
            "start_date": "2024-08-01",
            "end_date": "2024-09-15",
            "type": "announcement",
            "source": "K-Startup",
            "keywords": ["AI", "의료", "빅데이터", "진단", "헬스케어"]
        },
        
        # 논문 데이터
        {
            "id": "paper_001",
            "title": "Deep Learning Approaches for Smart Agriculture: A Comprehensive Survey",
            "abstract": """
            This paper presents a comprehensive survey of deep learning applications in smart agriculture.
            We review recent advances in crop disease detection, yield prediction, soil analysis, and 
            automated irrigation systems. Convolutional Neural Networks (CNNs) have shown remarkable 
            performance in plant disease classification with accuracy exceeding 95%. We also discuss 
            the integration of IoT sensors with deep learning models for real-time monitoring and 
            decision-making in precision agriculture. Challenges such as limited labeled datasets, 
            model interpretability, and edge computing deployment are addressed. Future research 
            directions include federated learning for privacy-preserving agricultural data analysis 
            and transfer learning for adapting models across different crop types and regions.
            """,
            "authors": ["Kim, J.", "Lee, S.", "Park, M."],
            "year": "2024",
            "citation_count": 45,
            "type": "paper",
            "source": "arXiv",
            "keywords": ["deep learning", "smart agriculture", "CNN", "IoT", "precision farming"]
        },
        {
            "id": "paper_002",
            "title": "Blockchain-Based Decentralized Energy Trading Platform for Smart Grids",
            "abstract": """
            This research proposes a blockchain-based decentralized platform for peer-to-peer 
            energy trading in smart grids. Using Ethereum smart contracts, prosumers can directly 
            trade excess renewable energy without intermediaries. The platform employs a consensus 
            mechanism optimized for energy transactions, ensuring transparency and security. 
            We implement a dynamic pricing algorithm based on supply-demand matching and integrate 
            IoT sensors for real-time energy monitoring. Experimental results demonstrate a 30% 
            reduction in transaction costs and improved grid stability. The system also incorporates 
            machine learning for energy consumption prediction and optimal battery storage management.
            We discuss scalability challenges and propose layer-2 solutions for high-frequency trading.
            """,
            "authors": ["Chen, W.", "Zhang, L.", "Johnson, R."],
            "year": "2024",
            "citation_count": 78,
            "type": "paper",
            "source": "Semantic Scholar",
            "keywords": ["blockchain", "smart grid", "energy trading", "IoT", "machine learning"]
        },
        {
            "id": "paper_003",
            "title": "Real-time Water Quality Monitoring Using LSTM Networks and IoT Sensors",
            "abstract": """
            We present a real-time water quality monitoring system combining Long Short-Term Memory 
            (LSTM) networks with IoT sensor networks. The system continuously measures pH, dissolved 
            oxygen, temperature, turbidity, and conductivity at multiple locations. LSTM models 
            predict water quality parameters 24 hours in advance with R² > 0.92. An edge computing 
            architecture enables low-latency processing and reduces bandwidth requirements. 
            The platform integrates with existing water treatment facilities and provides early 
            warning alerts for contamination events. We deployed the system across 50 monitoring 
            stations and achieved 95% accuracy in detecting pollution incidents 6 hours before 
            traditional methods. Future work includes incorporating satellite imagery and weather 
            data for improved prediction accuracy.
            """,
            "authors": ["Anderson, T.", "Kim, H.", "Martinez, A."],
            "year": "2024",
            "citation_count": 62,
            "type": "paper",
            "source": "arXiv",
            "keywords": ["LSTM", "water quality", "IoT", "monitoring", "edge computing"]
        },
        {
            "id": "paper_004",
            "title": "Computer Vision for Autonomous Driving: Object Detection and Tracking",
            "abstract": """
            This paper reviews state-of-the-art computer vision techniques for autonomous vehicles,
            focusing on object detection, tracking, and scene understanding. We compare YOLO, 
            Faster R-CNN, and transformer-based models for real-time detection of pedestrians, 
            vehicles, and traffic signs. Multi-object tracking algorithms using DeepSORT and 
            ByteTrack are evaluated under various weather and lighting conditions. The integration 
            of LiDAR and camera fusion improves detection robustness. We also discuss semantic 
            segmentation for drivable area identification and depth estimation for collision 
            avoidance. Experimental results on nuScenes and KITTI datasets show our proposed 
            ensemble approach achieves 98.5% mAP with 50 FPS processing speed on edge GPUs.
            """,
            "authors": ["Liu, X.", "Wang, Y.", "Brown, J."],
            "year": "2024",
            "citation_count": 134,
            "type": "paper",
            "source": "Semantic Scholar",
            "keywords": ["computer vision", "autonomous driving", "object detection", "deep learning"]
        },
        {
            "id": "paper_005",
            "title": "Federated Learning for Privacy-Preserving Healthcare Analytics",
            "abstract": """
            We propose a federated learning framework for collaborative healthcare analytics while 
            preserving patient privacy. Multiple hospitals train a shared model without exchanging 
            raw patient data, addressing HIPAA and GDPR compliance requirements. Our differentially 
            private federated averaging algorithm ensures individual patient records remain 
            confidential. The framework supports multi-task learning for disease diagnosis, 
            treatment outcome prediction, and drug interaction detection. Experiments on distributed 
            medical imaging datasets demonstrate comparable performance to centralized training 
            while maintaining ε-differential privacy guarantees. We also implement secure aggregation 
            using homomorphic encryption and evaluate communication efficiency. The system successfully 
            deployed across 12 hospitals for COVID-19 severity prediction with 91% accuracy.
            """,
            "authors": ["Patel, R.", "Nguyen, T.", "Schmidt, M."],
            "year": "2024",
            "citation_count": 89,
            "type": "paper",
            "source": "arXiv",
            "keywords": ["federated learning", "privacy", "healthcare", "medical imaging"]
        }
    ]


def print_section(title):
    """섹션 제목 출력"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def main():
    print_section("🚀 Semantic R&D Insight Engine - 전체 데모")
    
    # 1. 샘플 데이터 생성
    print_section("📦 단계 1: 샘플 데이터 생성")
    documents = create_sample_data()
    print(f"✅ {len(documents)}개의 샘플 문서 생성 완료")
    print(f"   - 특허: 3건")
    print(f"   - 사업공고: 3건")
    print(f"   - 논문: 5건")
    
    # 샘플 저장
    os.makedirs("data/raw", exist_ok=True)
    with open("data/raw/sample_documents.json", "w", encoding="utf-8") as f:
        json.dump(documents, f, ensure_ascii=False, indent=2)
    print(f"✅ 샘플 데이터 저장: data/raw/sample_documents.json")
    
    # 2. 텍스트 전처리
    print_section("🔧 단계 2: 텍스트 전처리")
    processor = TextProcessor()
    
    for doc in documents:
        # 제목과 초록/내용 결합
        text_field = "abstract" if "abstract" in doc else "content"
        full_text = f"{doc['title']}. {doc.get(text_field, '')}"
        
        # 전처리
        cleaned = processor.clean_text(full_text)
        doc["text"] = cleaned
    
    print(f"✅ {len(documents)}개 문서 전처리 완료")
    print(f"   - HTML 태그 제거")
    print(f"   - URL 제거")
    print(f"   - 공백 정규화")
    
    # 3. 임베딩 생성
    print_section("🧠 단계 3: KoSentenceBERT 임베딩")
    embedder = SentenceEmbedder()
    
    texts = [doc["text"] for doc in documents]
    print(f"📊 임베딩 진행 중... (문서 {len(texts)}개)")
    embeddings = embedder.encode(texts, show_progress=True)
    
    for doc, emb in zip(documents, embeddings):
        doc["embedding"] = emb.tolist()
        doc["embedding_model"] = "jhgan/ko-sbert-nli"
    
    print(f"✅ 임베딩 완료 (차원: {embedder.embedding_dim})")
    
    # 4. Vector DB 저장
    print_section("💾 단계 4: Vector Database 저장")
    db = QdrantVectorDB(use_memory=True)
    
    collection_name = "rnd_documents"
    db.create_collection(collection_name, vector_size=embedder.embedding_dim, recreate=True)
    db.insert_documents(collection_name, documents)
    
    info = db.get_collection_info(collection_name)
    print(f"✅ 컬렉션 '{collection_name}' 생성")
    print(f"   - 저장된 문서: {info['points_count']}개")
    print(f"   - 벡터 차원: {embedder.embedding_dim}")
    
    # 5. 검색 데모
    print_section("🔍 단계 5: 의미 기반 검색 데모")
    
    test_queries = [
        {
            "query": "스마트 농업 IoT 센서 기술",
            "description": "농업 관련 IoT 기술 검색"
        },
        {
            "query": "인공지능 기반 수질 모니터링",
            "description": "환경 모니터링 시스템 검색"
        },
        {
            "query": "블록체인 에너지 거래 플랫폼",
            "description": "블록체인 기반 에너지 시스템 검색"
        },
        {
            "query": "딥러닝 의료 영상 진단",
            "description": "AI 의료 기술 검색"
        },
        {
            "query": "자율주행 객체 인식",
            "description": "자율주행 관련 컴퓨터 비전 검색"
        }
    ]
    
    for i, test in enumerate(test_queries, 1):
        query = test["query"]
        description = test["description"]
        
        print(f"\n[검색 {i}] {description}")
        print(f"🔍 쿼리: \"{query}\"")
        print("-" * 70)
        
        # 쿼리 임베딩
        query_vector = embedder.encode(query)
        
        # 검색 실행
        results = db.search(collection_name, query_vector, limit=3)
        
        if results:
            print(f"📊 상위 {len(results)}개 결과:\n")
            for rank, result in enumerate(results, 1):
                payload = result["payload"]
                score = result["score"]
                
                doc_type = payload.get("type", "unknown")
                title = payload.get("title", "제목 없음")
                source = payload.get("source", "출처 미상")
                
                # 문서 타입별 이모지
                type_emoji = {
                    "patent": "📄",
                    "announcement": "📢",
                    "paper": "📚"
                }.get(doc_type, "📄")
                
                print(f"  {rank}. {type_emoji} [{doc_type.upper()}] {title}")
                print(f"     💯 유사도: {score:.4f} | 📍 출처: {source}")
                
                # 키워드가 있으면 표시
                if "keywords" in payload:
                    keywords = payload["keywords"]
                    if keywords:
                        print(f"     🏷️  키워드: {', '.join(keywords[:5])}")
                print()
    
    # 6. 타입별 필터링 검색
    print_section("🎯 단계 6: 문서 타입별 필터링 검색")
    
    query = "인공지능 데이터 분석"
    query_vector = embedder.encode(query)
    
    print(f"🔍 공통 쿼리: \"{query}\"\n")
    
    for doc_type in ["patent", "announcement", "paper"]:
        type_name = {"patent": "특허", "announcement": "사업공고", "paper": "논문"}[doc_type]
        type_emoji = {"patent": "📄", "announcement": "📢", "paper": "📚"}[doc_type]
        
        print(f"{type_emoji} {type_name}만 검색:")
        
        results = db.search(
            collection_name, 
            query_vector, 
            limit=2,
            filter_conditions={"type": doc_type}
        )
        
        for rank, result in enumerate(results, 1):
            payload = result["payload"]
            title = payload.get("title", "제목 없음")
            score = result["score"]
            print(f"  {rank}. {title[:60]}...")
            print(f"     유사도: {score:.4f}")
        print()
    
    # 7. 통계 정보
    print_section("📈 단계 7: 시스템 통계")
    
    print(f"📚 총 문서 수: {len(documents)}개")
    print(f"   - 특허: {sum(1 for d in documents if d['type'] == 'patent')}건")
    print(f"   - 사업공고: {sum(1 for d in documents if d['type'] == 'announcement')}건")
    print(f"   - 논문: {sum(1 for d in documents if d['type'] == 'paper')}건")
    
    print(f"\n🧠 임베딩 모델: {embedder.model_name}")
    print(f"   - 벡터 차원: {embedder.embedding_dim}")
    print(f"   - 디바이스: {embedder.device}")
    
    print(f"\n💾 Vector Database: Qdrant")
    print(f"   - 컬렉션: {collection_name}")
    print(f"   - 저장된 포인트: {info['points_count']}개")
    print(f"   - 거리 메트릭: Cosine Similarity")
    
    # 8. 결과 저장
    print_section("💾 단계 8: 처리된 데이터 저장")
    
    os.makedirs("data/processed", exist_ok=True)
    
    # 임베딩 데이터 저장
    output_file = "data/processed/embedded_documents.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(documents, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 임베딩 데이터 저장: {output_file}")
    
    # 통계 저장
    stats = {
        "total_documents": len(documents),
        "by_type": {
            "patent": sum(1 for d in documents if d['type'] == 'patent'),
            "announcement": sum(1 for d in documents if d['type'] == 'announcement'),
            "paper": sum(1 for d in documents if d['type'] == 'paper')
        },
        "embedding_model": embedder.model_name,
        "vector_dimension": embedder.embedding_dim,
        "collection_name": collection_name
    }
    
    stats_file = "data/processed/statistics.json"
    with open(stats_file, "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 통계 정보 저장: {stats_file}")
    
    # 완료
    print_section("✨ 데모 완료!")
    
    print("""
다음 단계:
  1. 🌐 API 서버 실행: cd src/api && python main.py
  2. 📖 API 문서 확인: http://localhost:8000/docs
  3. 🔧 실제 데이터 수집: python pipeline.py
  4. 📊 더 많은 분석: notebooks/ 폴더에서 Jupyter 노트북 활용
    """)
    
    print("=" * 70)


if __name__ == "__main__":
    main()
