# 🚀 Semantic R&D Insight Engine

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100%2B-009688)](https://fastapi.tiangolo.com/)
[![Qdrant](https://img.shields.io/badge/Vector%20DB-Qdrant-orange)](https://qdrant.tech/)
[![KSS](https://img.shields.io/badge/Korean%20Splitter-KSS-lightgrey)](https://github.com/hyunwoongko/kss)
[![SentenceTransformers](https://img.shields.io/badge/Embeddings-SentenceTransformers-4B8BBE)](https://www.sbert.net/)

Semantic search pipeline for patents, gov calls, papers, and PDFs using KSS-based preprocessing, KoSentenceBERT embeddings, and Qdrant with a FastAPI interface.  
한국어 특허·사업공고·논문·기술자료를 수집·임베딩해 의미 기반 검색을 제공합니다.

![App main view](screenshots/main.png)

## 📋 Overview / 개요

- Collect patents (KIPRIS), government calls (K-Startup, NTIS), papers (arXiv, Semantic Scholar), and PDF tech docs.  
  특허·공고·논문·PDF 데이터를 자동 수집합니다.
- Preprocess with KSS sentence splitting, cleaning, chunking.  
  KSS 문장 분리 및 정제/청킹을 수행합니다.
- Embed via KoSentenceBERT and store/search in Qdrant.  
  KoSentenceBERT 임베딩을 Qdrant에 저장·검색합니다.
- Serve REST APIs with FastAPI for semantic retrieval.  
  FastAPI로 유사도 검색 API를 제공합니다.

## 🏗️ Architecture

```
[Open API / Crawlers]
   ├─ Patents (KIPRIS)
   ├─ Calls (K-Startup, NTIS)
   ├─ Papers (arXiv, Semantic Scholar)
   └─ PDF Reports
        ↓
[Preprocessing]
   ├─ Sentence Split (KSS)
   ├─ Cleaning
   └─ Chunking
        ↓
[KoSentenceBERT Embedding]
        ↓
[Vector DB: Qdrant]
        ↓
[Search API (FastAPI)]
   └─ Recommendation / Similarity Search
```

## 🛠️ Tech Stack / 기술 스택

- **Language**: Python 3.8+  |  언어: Python 3.8+
- **NLP**: KoSentenceBERT, KSS, KoNLPy  |  NLP: KoSentenceBERT, KSS, KoNLPy
- **Embeddings**: sentence-transformers, Transformers, torch  |  임베딩: sentence-transformers, Transformers, torch
- **Vector DB**: Qdrant  |  벡터 DB: Qdrant
- **API**: FastAPI, Uvicorn  |  API: FastAPI, Uvicorn
- **Crawling**: BeautifulSoup, Selenium, feedparser  |  크롤링: BeautifulSoup, Selenium, feedparser
- **PDF**: PyMuPDF, PyPDF2, pdfplumber  |  PDF: PyMuPDF, PyPDF2, pdfplumber

## 📁 Project Structure / 프로젝트 구조

```
aiResearch/
├── config/                  # settings
├── data/                    # raw & processed data
├── src/
│   ├── collectors/          # data collectors
│   ├── preprocessing/       # text preprocessing
│   ├── embedding/           # embeddings
│   ├── vectordb/            # vector DB integration
│   └── api/                 # FastAPI server
├── notebooks/               # notebooks
├── tests/                   # tests
├── requirements.txt         # dependencies
├── .env.example             # env sample
└── README.md
```

## 🚀 Getting Started / 시작하기

1) Create & activate venv / 가상환경 생성·활성화
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2) Environment variables / 환경변수 설정
```bash
cp .env.example .env
# Set KIPRIS_API_KEY in .env  (.env에 KIPRIS_API_KEY 입력)
```

3) Run Qdrant / Qdrant 실행
```bash
docker run -p 6333:6333 qdrant/qdrant
```

4) Start API server / API 서버 실행
```bash
cd src/api
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

Docs: http://localhost:8000/docs  
API 문서: http://localhost:8000/docs

## 💡 Examples / 사용 예시

```python
from src.collectors.patent_collector import PatentCollector
collector = PatentCollector(api_key="YOUR_API_KEY")
patents = collector.search_patents("smart city", limit=100)
```

```python
from src.preprocessing.text_processor import TextProcessor
processor = TextProcessor()
sentences = processor.split_sentences(text)
cleaned = processor.clean_text(text)
chunks = processor.chunk_text(text, chunk_size=512)
```

```python
from src.vectordb.qdrant_client import QdrantVectorDB
db = QdrantVectorDB()
db.create_collection("documents", vector_size=768)
db.insert_documents("documents", documents)
results = db.search("documents", query_vector, limit=10)
```

## 📊 Key Features / 주요 기능

- Data collection: KIPRIS patents, K-Startup/NTIS calls, arXiv & Semantic Scholar, PDF text.  
  데이터 수집: 특허, 공고, 논문, PDF 텍스트.
- Text preprocessing: KSS sentence split, HTML/URL cleaning, table/formula removal, chunking.  
  텍스트 전처리: KSS 문장 분리, 정제, 표/수식 제거, 청킹.
- Semantic search: KoSentenceBERT embeddings, Qdrant vector search, cosine similarity filters.  
  의미 검색: KoSentenceBERT 임베딩과 Qdrant 기반 검색.
- REST API: FastAPI endpoints for similarity search with doc-type filters.  
  REST API: 문서 타입별 유사도 검색 엔드포인트.

## 🧪 Testing / 테스트

```bash
pytest tests/
```

## 🤝 Contributing / 기여

1. Fork the project  
2. Create a feature branch (`git checkout -b feature/YourFeature`)  
3. Commit changes (`git commit -m "Add YourFeature"`)  
4. Push and open a PR  
기여 환영합니다. 포크 후 브랜치에서 작업해 PR을 보내주세요.

## 📜 License / 라이선스

CC BY-NC 4.0 (Creative Commons Attribution-NonCommercial 4.0).  
비영리 목적 사용은 자유롭게 가능하며, 상업적 사용 시 별도 허가가 필요합니다.

## 👤 Author / 작성자

- GitHub: [@hyun](https://github.com/hyun)
- Email: your.email@example.com

## 🙏 Acknowledgements / 감사의 말

- KoSentenceBERT: [jhgan/ko-sbert-nli](https://huggingface.co/jhgan/ko-sbert-nli)
- Qdrant: [qdrant.tech](https://qdrant.tech)
- FastAPI: [fastapi.tiangolo.com](https://fastapi.tiangolo.com)

---

⭐ If this project helps you, consider giving a star!  
⭐ 프로젝트가 도움이 되었다면 Star 부탁드립니다.

## 📞 문의하기

**개발 관련 컨설팅 및 외주 받습니다.**

### 👨‍💼 프로젝트 관리자 연락처

**Email**: [hyun.lim@okkorea.net](mailto:hyun.lim@okkorea.net)  
**Homepage**: [https://www.okkorea.net](https://www.okkorea.net)  
**LinkedIn**: [https://www.linkedin.com/in/aionlabs/](https://www.linkedin.com/in/aionlabs/)  

### 🛠️ 전문 분야

- **IoT 시스템 설계 및 개발**
- **임베디드 소프트웨어 개발** (Arduino, ESP32)
- **AI 서비스 개발** (LLM, MCP Agent)
- **클라우드 서비스 구축** (Google Cloud Platform)
- **하드웨어 프로토타이핑**

### 💼 서비스

- **기술 컨설팅**: IoT 프로젝트 기획 및 설계 자문
- **개발 외주**: 펌웨어부터 클라우드까지 Full-stack 개발
- **교육 서비스**: 임베디드/IoT 개발 교육 및 멘토링
