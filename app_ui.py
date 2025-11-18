"""
Gradio UI for Semantic R&D Insight Engine
특허·사업공고·논문 유사도 검색 시스템 UI
"""
import gradio as gr
import os
import sys
import json
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.preprocessing.text_processor import TextProcessor
from src.embedding.sentence_embedder import SentenceEmbedder
from src.vectordb.qdrant_client import QdrantVectorDB

# 전역 변수
embedder = None
vector_db = None
text_processor = None
collection_name = "demo_docs"

def initialize_system():
    """시스템 초기화"""
    global embedder, vector_db, text_processor
    
    print("🚀 시스템 초기화 중...")
    
    # 텍스트 전처리기
    text_processor = TextProcessor()
    
    # 임베더 초기화
    embedder = SentenceEmbedder()
    
    # Vector DB 초기화
    vector_db = QdrantVectorDB(use_memory=True)
    
    # 샘플 데이터 로드
    load_sample_data()
    
    print("✅ 시스템 초기화 완료!")

def load_sample_data():
    """샘플 데이터 로드 및 Vector DB에 저장"""
    global vector_db, embedder, text_processor
    
    sample_documents = [
        {
            "id": "1",
            "title": "스마트팜 IoT 센서 기반 작물 생육 모니터링 시스템",
            "abstract": "본 연구는 IoT 센서를 활용하여 온도, 습도, 토양 수분 등을 실시간으로 모니터링하고 "
                       "인공지능 기반 분석을 통해 최적의 재배 환경을 제공하는 스마트팜 시스템을 제안한다.",
            "type": "patent",
            "source": "KIPRIS",
            "year": "2024"
        },
        {
            "id": "2",
            "title": "AI 기반 수질 오염 예측 및 관리 시스템",
            "abstract": "딥러닝 모델을 이용한 수질 데이터 분석을 통해 오염도를 예측하고, 실시간 모니터링으로 수질 관리의 효율성을 높이는 시스템",
            "type": "paper",
            "source": "arXiv",
            "year": "2024"
        },
        {
            "id": "3",
            "title": "스마트시티 교통 데이터 분석 플랫폼 구축 사업",
            "abstract": "도시 교통 데이터를 수집·분석하여 교통 흐름을 최적화하고 "
                       "시민들에게 실시간 교통 정보를 제공하는 플랫폼 개발",
            "type": "announcement",
            "source": "K-Startup",
            "year": "2024"
        },
        {
            "id": "4",
            "title": "빅데이터 기반 농작물 병해충 조기 진단 시스템",
            "abstract": "이미지 인식 기술과 빅데이터 분석을 결합하여 농작물의 병해충을 조기에 발견하고 "
                       "적절한 대응 방안을 제시하는 시스템",
            "type": "patent",
            "source": "KIPRIS",
            "year": "2023"
        },
        {
            "id": "5",
            "title": "블록체인 기반 스마트 계약 시스템",
            "abstract": "블록체인 기술을 활용하여 투명하고 안전한 계약 체결 및 이행을 보장하는 "
                       "분산 원장 기반 스마트 계약 플랫폼",
            "type": "paper",
            "source": "Semantic Scholar",
            "year": "2023"
        },
        {
            "id": "6",
            "title": "딥러닝 기반 의료 영상 진단 시스템",
            "abstract": "CNN과 Transformer 모델을 결합한 의료 영상 분석으로 질병을 조기에 진단하고 "
                       "진단 정확도를 향상시키는 AI 시스템",
            "type": "paper",
            "source": "arXiv",
            "year": "2024"
        },
        {
            "id": "7",
            "title": "재생에너지 통합 관리 플랫폼 개발",
            "abstract": "태양광, 풍력 등 재생에너지 발전량을 실시간으로 모니터링하고 "
                       "에너지 저장 시스템과 연계하여 효율적인 에너지 관리를 실현",
            "type": "announcement",
            "source": "NTIS",
            "year": "2024"
        },
        {
            "id": "8",
            "title": "자율주행 차량의 객체 인식 및 경로 계획 기술",
            "abstract": "LiDAR와 카메라 센서 융합을 통한 실시간 객체 인식 및 안전한 경로 계획으로 "
                       "자율주행의 안정성과 신뢰성을 향상",
            "type": "patent",
            "source": "KIPRIS",
            "year": "2024"
        },
        {
            "id": "9",
            "title": "양자 컴퓨팅 기반 암호화 시스템",
            "abstract": "양자 컴퓨팅의 원리를 활용한 차세대 암호화 알고리즘으로 "
                       "기존 암호 시스템의 보안 취약점을 해결",
            "type": "paper",
            "source": "Semantic Scholar",
            "year": "2023"
        },
        {
            "id": "10",
            "title": "메타버스 기반 원격 교육 플랫폼 구축",
            "abstract": "가상현실과 증강현실을 결합한 몰입형 교육 환경을 제공하고 "
                       "실시간 상호작용을 통해 학습 효과를 극대화하는 교육 플랫폼",
            "type": "announcement",
            "source": "K-Startup",
            "year": "2024"
        }
    ]
    
    # 전처리
    for doc in sample_documents:
        text = doc['abstract']
        doc['text'] = text_processor.clean_text(text)
    
    # 임베딩
    texts = [doc['text'] for doc in sample_documents]
    embeddings = embedder.encode(texts, show_progress=False)
    
    for doc, emb in zip(sample_documents, embeddings):
        doc['embedding'] = emb.tolist()
    
    # Vector DB에 저장
    vector_db.create_collection(collection_name, vector_size=embedder.embedding_dim, recreate=True)
    vector_db.insert_documents(collection_name, sample_documents)
    
    print(f"✅ {len(sample_documents)}개 샘플 문서 로드 완료")

def search_documents(query, doc_type, limit, threshold):
    """문서 검색"""
    global embedder, vector_db
    
    if not query.strip():
        return "검색어를 입력해주세요.", ""
    
    try:
        # 쿼리 임베딩
        query_vector = embedder.encode(query)
        
        # 필터 조건
        filter_conditions = {}
        if doc_type != "전체":
            type_map = {"특허": "patent", "논문": "paper", "공고": "announcement"}
            filter_conditions['type'] = type_map.get(doc_type)
        
        # 검색
        results = vector_db.search(
            collection_name=collection_name,
            query_vector=query_vector,
            limit=int(limit),
            score_threshold=float(threshold) if threshold else None,
            filter_conditions=filter_conditions if filter_conditions else None
        )
        
        # 결과 포맷팅
        if not results:
            return "검색 결과가 없습니다.", ""
        
        # Markdown 테이블 생성
        result_md = f"## 🔍 검색 결과 ({len(results)}건)\n\n"
        result_md += "| 순위 | 제목 | 유형 | 유사도 | 출처 | 연도 |\n"
        result_md += "|------|------|------|--------|------|------|\n"
        
        type_emoji = {"patent": "🔬", "paper": "📄", "announcement": "📢"}
        type_name = {"patent": "특허", "paper": "논문", "announcement": "공고"}
        
        detailed_results = []
        
        for i, result in enumerate(results, 1):
            payload = result['payload']
            doc_type_str = type_name.get(payload.get('type', 'unknown'), '기타')
            emoji = type_emoji.get(payload.get('type', 'unknown'), '📋')
            
            result_md += f"| {i} | {emoji} {payload.get('title', 'N/A')} | {doc_type_str} | {result['score']:.4f} | {payload.get('source', 'N/A')} | {payload.get('year', 'N/A')} |\n"
            
            # 상세 정보
            detailed_results.append(f"""
### {i}. {emoji} {payload.get('title', 'N/A')}
- **유형**: {doc_type_str}
- **유사도**: {result['score']:.4f}
- **출처**: {payload.get('source', 'N/A')}
- **연도**: {payload.get('year', 'N/A')}
- **초록**: {payload.get('text', 'N/A')}

---
""")
        
        detail_md = "\n".join(detailed_results)
        
        return result_md, detail_md
        
    except Exception as e:
        return f"❌ 검색 중 오류 발생: {str(e)}", ""

def get_statistics():
    """통계 정보"""
    try:
        info = vector_db.get_collection_info(collection_name)
        
        stats = f"""
## 📊 시스템 통계

- **전체 문서 수**: {info['points_count']}개
- **벡터 차원**: {embedder.embedding_dim}
- **임베딩 모델**: {embedder.model_name}
- **Vector DB**: Qdrant (메모리 모드)
- **상태**: 🟢 정상 작동 중
"""
        return stats
    except:
        return "통계 정보를 가져올 수 없습니다."

# 시스템 초기화
initialize_system()

# Gradio UI 구성
with gr.Blocks(title="Semantic R&D Insight Engine", theme=gr.themes.Soft()) as demo:
    gr.Markdown("""
    # 🚀 Semantic R&D Insight Engine
    ### 특허·사업공고·논문 의미 기반 검색 시스템
    
    KoSentenceBERT와 Vector DB를 활용한 기술문서 유사도 분석 엔진입니다.
    """)
    
    with gr.Tabs():
        # 검색 탭
        with gr.Tab("🔍 문서 검색"):
            with gr.Row():
                with gr.Column(scale=2):
                    query_input = gr.Textbox(
                        label="검색어",
                        placeholder="예: 스마트 농업 기술, AI 의료 진단, 블록체인 보안",
                        lines=2
                    )
                    
                    with gr.Row():
                        doc_type = gr.Dropdown(
                            choices=["전체", "특허", "논문", "공고"],
                            value="전체",
                            label="문서 유형"
                        )
                        limit = gr.Slider(
                            minimum=1,
                            maximum=10,
                            value=5,
                            step=1,
                            label="최대 결과 수"
                        )
                        threshold = gr.Slider(
                            minimum=0.0,
                            maximum=1.0,
                            value=0.0,
                            step=0.05,
                            label="최소 유사도"
                        )
                    
                    search_btn = gr.Button("🔍 검색", variant="primary", size="lg")
                    
                    gr.Examples(
                        examples=[
                            ["스마트 농업 기술"],
                            ["AI 기반 의료 진단"],
                            ["블록체인 보안"],
                            ["재생에너지 관리"],
                            ["자율주행 기술"]
                        ],
                        inputs=query_input
                    )
            
            with gr.Row():
                with gr.Column():
                    result_output = gr.Markdown(label="검색 결과")
                    detail_output = gr.Markdown(label="상세 정보")
            
            search_btn.click(
                fn=search_documents,
                inputs=[query_input, doc_type, limit, threshold],
                outputs=[result_output, detail_output]
            )
        
        # 통계 탭
        with gr.Tab("📊 시스템 정보"):
            stats_output = gr.Markdown(value=get_statistics())
            refresh_btn = gr.Button("🔄 새로고침")
            refresh_btn.click(fn=get_statistics, outputs=stats_output)
            
            gr.Markdown("""
            ### 💡 시스템 구성
            
            - **데이터 수집**: 특허(KIPRIS), 공고(K-Startup, NTIS), 논문(arXiv, Semantic Scholar)
            - **텍스트 전처리**: KSS 문장 분리, 정제, 청킹
            - **임베딩**: KoSentenceBERT (jhgan/ko-sbert-nli)
            - **Vector DB**: Qdrant
            - **검색**: 코사인 유사도 기반
            
            ### 🎯 주요 기능
            
            1. **의미 기반 검색**: 키워드가 아닌 의미로 문서 검색
            2. **문서 유형 필터**: 특허, 논문, 공고 별도 검색
            3. **유사도 임계값**: 원하는 정확도로 결과 필터링
            4. **실시간 처리**: 빠른 검색 및 결과 제공
            """)
        
        # 샘플 데이터 탭
        with gr.Tab("📚 샘플 데이터"):
            gr.Markdown("""
            ### 현재 로드된 샘플 문서 (10건)
            
            1. **특허**: 스마트팜 IoT 센서 기반 작물 생육 모니터링 시스템
            2. **논문**: AI 기반 수질 오염 예측 및 관리 시스템
            3. **공고**: 스마트시티 교통 데이터 분석 플랫폼 구축 사업
            4. **특허**: 빅데이터 기반 농작물 병해충 조기 진단 시스템
            5. **논문**: 블록체인 기반 스마트 계약 시스템
            6. **논문**: 딥러닝 기반 의료 영상 진단 시스템
            7. **공고**: 재생에너지 통합 관리 플랫폼 개발
            8. **특허**: 자율주행 차량의 객체 인식 및 경로 계획 기술
            9. **논문**: 양자 컴퓨팅 기반 암호화 시스템
            10. **공고**: 메타버스 기반 원격 교육 플랫폼 구축
            
            실제 운영 시에는 KIPRIS API, arXiv, Semantic Scholar 등에서 실시간 데이터를 수집합니다.
            """)
    
    gr.Markdown("""
    ---
    **Semantic R&D Insight Engine** v0.1.0 | Powered by KoSentenceBERT + Qdrant
    """)

if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False
    )
