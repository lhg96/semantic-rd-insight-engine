"""
간단한 통합 테스트
"""
import pytest
import os
import sys

# 프로젝트 루트를 Python 경로에 추가
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.preprocessing.text_processor import TextProcessor


class TestTextProcessor:
    """텍스트 전처리 테스트"""
    
    def setup_method(self):
        """각 테스트 전에 실행"""
        self.processor = TextProcessor()
    
    def test_clean_text_removes_html(self):
        """HTML 태그 제거 테스트"""
        text = "이것은 <b>굵은</b> 글씨입니다. <a href='test'>링크</a>"
        cleaned = self.processor.clean_text(text)
        
        assert "<b>" not in cleaned
        assert "</b>" not in cleaned
        assert "<a" not in cleaned
        assert "굵은" in cleaned
        assert "링크" in cleaned
    
    def test_clean_text_removes_urls(self):
        """URL 제거 테스트"""
        text = "웹사이트는 https://example.com 입니다."
        cleaned = self.processor.clean_text(text)
        
        assert "https://" not in cleaned
        assert "example.com" not in cleaned
        assert "웹사이트는" in cleaned
    
    def test_clean_text_removes_multiple_spaces(self):
        """연속 공백 제거 테스트"""
        text = "여러    공백이    있습니다."
        cleaned = self.processor.clean_text(text)
        
        assert "    " not in cleaned
        assert "여러 공백이 있습니다" in cleaned
    
    def test_split_sentences_basic(self):
        """기본 문장 분리 테스트"""
        text = "첫 번째 문장입니다. 두 번째 문장입니다! 세 번째 문장입니다?"
        sentences = self.processor.split_sentences(text)
        
        assert len(sentences) >= 3
        assert isinstance(sentences, list)
        assert all(isinstance(s, str) for s in sentences)
    
    def test_split_sentences_empty_input(self):
        """빈 입력 테스트"""
        sentences = self.processor.split_sentences("")
        assert sentences == []
        
        sentences = self.processor.split_sentences("   ")
        assert sentences == []
    
    def test_split_sentences_korean(self):
        """한국어 문장 분리 테스트"""
        text = """
        스마트시티는 첨단 정보통신기술을 활용합니다.
        IoT 센서를 통해 도시 데이터를 수집합니다.
        인공지능으로 교통 흐름을 최적화합니다.
        """
        sentences = self.processor.split_sentences(text)
        
        assert len(sentences) >= 3
        assert "스마트시티" in sentences[0]
    
    def test_chunk_text_by_sentences(self):
        """문장 단위 청킹 테스트"""
        text = "이것은 첫 번째 문장입니다. " * 100  # 긴 텍스트 생성
        chunks = self.processor.chunk_text(text, chunk_size=200, overlap=50, by_sentence=True)
        
        assert len(chunks) > 1
        assert all(isinstance(chunk, str) for chunk in chunks)
        assert all(len(chunk) <= 500 for chunk in chunks)  # 대략적인 크기 확인
    
    def test_preprocess_document_full_pipeline(self):
        """전체 전처리 파이프라인 테스트"""
        text = """
        <h1>제목</h1>
        <p>이것은 HTML 태그가 포함된 문서입니다.</p>
        https://example.com 링크도 있습니다.
        여러    공백도    있습니다.
        첫 번째 문장입니다. 두 번째 문장입니다!
        """
        
        result = self.processor.preprocess_document(
            text,
            clean=True,
            remove_tables=True,
            chunk=False
        )
        
        assert isinstance(result, list)
        assert len(result) > 0
        assert all("<" not in s for s in result)
        assert all("https://" not in s for s in result)
    
    def test_remove_tables_and_formulas(self):
        """표와 수식 제거 테스트"""
        text = """
        일반 텍스트입니다.
        | 컬럼1 | 컬럼2 |
        | 데이터1 | 데이터2 |
        수식 $E=mc^2$ 입니다.
        더 많은 텍스트.
        """
        
        cleaned = self.processor.remove_tables_and_formulas(text)
        
        assert "|" not in cleaned
        assert "$E=mc^2$" not in cleaned
        assert "일반 텍스트" in cleaned
        assert "더 많은 텍스트" in cleaned


class TestPatentCollector:
    """특허 수집기 테스트 (API 키 필요)"""
    
    def test_patent_collector_import(self):
        """특허 수집기 임포트 테스트"""
        from src.collectors.patent_collector import PatentCollector
        assert PatentCollector is not None
    
    @pytest.mark.skipif(
        not os.getenv("KIPRIS_API_KEY"),
        reason="KIPRIS API 키가 설정되지 않음"
    )
    def test_patent_collector_with_api_key(self):
        """API 키를 사용한 특허 수집 테스트"""
        from dotenv import load_dotenv
        from src.collectors.patent_collector import PatentCollector
        
        load_dotenv()
        api_key = os.getenv("KIPRIS_API_KEY")
        
        collector = PatentCollector(api_key)
        patents = collector.search_patents("스마트시티", limit=3)
        
        # API 응답이 올 경우
        if patents:
            assert isinstance(patents, list)
            assert len(patents) <= 3
            if len(patents) > 0:
                assert "title" in patents[0]
                assert "type" in patents[0]
                assert patents[0]["type"] == "patent"


class TestPaperCollector:
    """논문 수집기 테스트"""
    
    def test_paper_collector_import(self):
        """논문 수집기 임포트 테스트"""
        from src.collectors.paper_collector import PaperCollector
        assert PaperCollector is not None


def test_project_structure():
    """프로젝트 구조 테스트"""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    # 필수 디렉토리 확인
    assert os.path.exists(os.path.join(base_dir, "src"))
    assert os.path.exists(os.path.join(base_dir, "src", "collectors"))
    assert os.path.exists(os.path.join(base_dir, "src", "preprocessing"))
    assert os.path.exists(os.path.join(base_dir, "src", "embedding"))
    assert os.path.exists(os.path.join(base_dir, "src", "vectordb"))
    assert os.path.exists(os.path.join(base_dir, "src", "api"))
    assert os.path.exists(os.path.join(base_dir, "data"))
    assert os.path.exists(os.path.join(base_dir, "config"))
    
    # 필수 파일 확인
    assert os.path.exists(os.path.join(base_dir, "requirements.txt"))
    assert os.path.exists(os.path.join(base_dir, "README.md"))
    assert os.path.exists(os.path.join(base_dir, "config", "config.yaml"))


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
