# Semantic R&D Insight Engine - 개발 가이드

## 개발 환경 설정

### 1. Python 가상환경

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. 필수 외부 서비스

#### Qdrant Vector DB

**Docker 사용 (권장)**
```bash
docker run -p 6333:6333 qdrant/qdrant
```

**로컬 설치**
```bash
# macOS
brew install qdrant

# Linux
wget https://github.com/qdrant/qdrant/releases/download/v1.7.0/qdrant-x86_64-unknown-linux-gnu.tar.gz
tar -xvf qdrant-x86_64-unknown-linux-gnu.tar.gz
./qdrant
```

### 3. API 키 발급

#### KIPRIS (특허청 Open API)
1. https://www.kipris.or.kr 회원가입
2. Open API 신청
3. API 키를 `.env` 파일에 저장

## 모듈별 사용법

### 1. 데이터 수집

#### 특허 데이터
```python
from src.collectors.patent_collector import PatentCollector

collector = PatentCollector(api_key="YOUR_KEY")
patents = collector.search_patents("스마트시티", limit=100)
collector.save_to_file(patents, "data/raw/patents.json")
```

#### 논문 데이터
```python
from src.collectors.paper_collector import PaperCollector

collector = PaperCollector()

# arXiv
papers = collector.search_arxiv("machine learning", max_results=50)

# Semantic Scholar
papers = collector.search_semantic_scholar("deep learning", limit=50)
```

#### PDF 추출
```python
from src.collectors.pdf_extractor import PDFExtractor

extractor = PDFExtractor()
result = extractor.extract_text("report.pdf")
print(result['text'])
```

### 2. 텍스트 전처리

```python
from src.preprocessing.text_processor import TextProcessor

processor = TextProcessor()

# 문장 분리
sentences = processor.split_sentences(text)

# 텍스트 정제
cleaned = processor.clean_text(text)

# 청킹
chunks = processor.chunk_text(text, chunk_size=512, overlap=50)

# 전체 파이프라인
processed = processor.preprocess_document(
    text, 
    clean=True, 
    chunk=True
)
```

### 3. 임베딩

```python
from src.embedding.sentence_embedder import SentenceEmbedder

embedder = SentenceEmbedder()

# 단일 문장
embedding = embedder.encode("스마트시티 기술")

# 여러 문장
embeddings = embedder.encode([
    "문장 1",
    "문장 2",
    "문장 3"
])

# 문서 리스트 임베딩
documents = [
    {"text": "문장 1"},
    {"text": "문장 2"}
]
embedded_docs = embedder.encode_documents(documents)

# 유사도 계산
similarity = embedder.similarity(embedding1, embedding2)
```

### 4. Vector DB

```python
from src.vectordb.qdrant_client import QdrantVectorDB

db = QdrantVectorDB()

# 컬렉션 생성
db.create_collection("my_docs", vector_size=768)

# 문서 삽입
documents = [
    {
        "id": "1",
        "text": "문서 내용",
        "embedding": [0.1, 0.2, ...],  # 768차원
        "metadata": "추가 정보"
    }
]
db.insert_documents("my_docs", documents)

# 검색
query_vector = embedder.encode("검색 쿼리")
results = db.search(
    "my_docs", 
    query_vector, 
    limit=10,
    filter_conditions={"type": "patent"}
)
```

### 5. API 서버

#### 서버 실행
```bash
cd src/api
python main.py

# 또는
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

#### API 엔드포인트

**검색**
```bash
curl -X POST "http://localhost:8000/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "스마트시티",
    "limit": 10,
    "score_threshold": 0.5,
    "doc_type": "patent"
  }'
```

**임베딩 생성**
```bash
curl -X POST "http://localhost:8000/embed?text=스마트시티"
```

**컬렉션 목록**
```bash
curl -X GET "http://localhost:8000/collections"
```

## 전체 파이프라인 실행

```bash
python pipeline.py
```

또는 Python 코드로:

```python
from pipeline import Pipeline

pipeline = Pipeline()

# 데이터 수집 및 처리
documents = pipeline.run(
    queries=["스마트시티", "AI 농업"],
    save_path="data/processed/output.json"
)

# 검색
results = pipeline.search("스마트 농업 기술", limit=5)
```

## 테스트

```bash
# 전체 테스트
pytest tests/

# 특정 테스트
pytest tests/test_basic.py -v

# 커버리지
pytest --cov=src tests/
```

## 프로젝트 확장 가이드

### 새로운 데이터 소스 추가

1. `src/collectors/` 에 새 수집기 클래스 생성
2. 기본 인터페이스 구현:
   - `collect()`: 데이터 수집
   - `parse()`: 데이터 파싱
   - `save()`: 데이터 저장

```python
class NewCollector:
    def collect(self, query: str) -> List[Dict]:
        # 구현
        pass
```

### 새로운 전처리 기능 추가

`src/preprocessing/text_processor.py`의 `TextProcessor` 클래스에 메서드 추가

### 다른 임베딩 모델 사용

```python
embedder = SentenceEmbedder(
    model_name="other-model-name",
    device="cuda"  # GPU 사용
)
```

### Vector DB 변경 (Qdrant → Milvus 등)

`src/vectordb/` 에 새 클라이언트 클래스 생성 및 동일 인터페이스 구현

## 배포

### Docker

```dockerfile
FROM python:3.9

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "src/api/main.py"]
```

### Docker Compose

```yaml
version: '3.8'
services:
  api:
    build: .
    ports:
      - "8000:8000"
    depends_on:
      - qdrant
  
  qdrant:
    image: qdrant/qdrant
    ports:
      - "6333:6333"
```

## 트러블슈팅

### GPU 사용 시 CUDA 오류
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### Qdrant 연결 실패
- Docker 컨테이너 실행 확인
- 포트 6333 확인
- 또는 메모리 모드 사용: `QdrantVectorDB(use_memory=True)`

### KSS 한국어 문장 분리 오류
```bash
pip install kss --upgrade
```

## 성능 최적화

### 배치 처리
```python
# 대용량 데이터 처리 시
embeddings = embedder.encode(texts, batch_size=64)
```

### GPU 활용
```python
embedder = SentenceEmbedder(device="cuda")
```

### 멀티프로세싱
```python
from multiprocessing import Pool

with Pool(4) as p:
    results = p.map(process_function, data_list)
```

## 참고 자료

- [KoSentenceBERT](https://github.com/BM-K/KoSentenceBERT)
- [Qdrant Documentation](https://qdrant.tech/documentation/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [sentence-transformers](https://www.sbert.net/)
