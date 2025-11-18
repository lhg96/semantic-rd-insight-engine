"""
기본 테스트
"""
import pytest
from src.preprocessing.text_processor import TextProcessor


def test_text_processor_clean():
    """텍스트 정제 테스트"""
    processor = TextProcessor()
    
    dirty_text = "이것은 <b>HTML</b> 태그입니다.  공백도  많습니다."
    cleaned = processor.clean_text(dirty_text)
    
    assert "<b>" not in cleaned
    assert "</b>" not in cleaned
    assert "  " not in cleaned


def test_text_processor_sentences():
    """문장 분리 테스트"""
    processor = TextProcessor()
    
    text = "첫 번째 문장입니다. 두 번째 문장입니다! 세 번째 문장입니다?"
    sentences = processor.split_sentences(text)
    
    assert len(sentences) >= 3
    assert isinstance(sentences, list)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
