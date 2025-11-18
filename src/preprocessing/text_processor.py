"""
텍스트 전처리: 문장 분리, 정제, 청킹
"""
import re
from typing import List, Optional
import kss



class TextProcessor:
    """텍스트 전처리기"""
    
    def __init__(self):
        pass
    
    def split_sentences(self, text: str) -> List[str]:
        """
        KSS를 사용한 한국어 문장 분리
        
        Args:
            text: 입력 텍스트
            
        Returns:
            문장 리스트
        """
        if not text or not text.strip():
            return []
        
        sentences = kss.split_sentences(text)
        return [s.strip() for s in sentences if s.strip()]
    
    def clean_text(self, text: str) -> str:
        """
        텍스트 정제
        
        Args:
            text: 입력 텍스트
            
        Returns:
            정제된 텍스트
        """
        if not text:
            return ""
        
        # HTML 태그 제거
        text = re.sub(r'<[^>]+>', '', text)
        
        # URL 제거
        text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', text)
        
        # 이메일 제거
        text = re.sub(r'\S+@\S+', '', text)
        
        # 특수문자 정리 (일부 유지)
        text = re.sub(r'[^\w\s가-힣.,!?;:()\-]', ' ', text)
        
        # 연속된 공백 제거
        text = re.sub(r'\s+', ' ', text)
        
        # 연속된 줄바꿈 제거
        text = re.sub(r'\n+', '\n', text)
        
        return text.strip()
    
    def remove_tables_and_formulas(self, text: str) -> str:
        """
        표와 수식 제거 (간단한 패턴 기반)
        
        Args:
            text: 입력 텍스트
            
        Returns:
            정제된 텍스트
        """
        # 표 형태 제거 (|로 구분된 라인)
        text = re.sub(r'\|[^\n]+\|', '', text)
        
        # 수식 패턴 제거 (간단한 LaTeX 형태)
        text = re.sub(r'\$[^\$]+\$', '', text)
        text = re.sub(r'\\\[.*?\\\]', '', text, flags=re.DOTALL)
        
        return text
    
    def chunk_text(
        self, 
        text: str, 
        chunk_size: int = 512, 
        overlap: int = 50,
        by_sentence: bool = True
    ) -> List[str]:
        """
        텍스트를 청크로 분할
        
        Args:
            text: 입력 텍스트
            chunk_size: 청크 크기 (문자 수)
            overlap: 청크 간 겹치는 크기
            by_sentence: 문장 단위로 분할 여부
            
        Returns:
            청크 리스트
        """
        if by_sentence:
            return self._chunk_by_sentences(text, chunk_size, overlap)
        else:
            return self._chunk_by_characters(text, chunk_size, overlap)
    
    def _chunk_by_sentences(
        self, 
        text: str, 
        chunk_size: int, 
        overlap: int
    ) -> List[str]:
        """
        문장 단위로 청킹
        
        Args:
            text: 입력 텍스트
            chunk_size: 최대 청크 크기
            overlap: 청크 간 겹치는 크기
            
        Returns:
            청크 리스트
        """
        sentences = self.split_sentences(text)
        chunks = []
        current_chunk = []
        current_size = 0
        
        for sentence in sentences:
            sentence_len = len(sentence)
            
            if current_size + sentence_len > chunk_size and current_chunk:
                # 현재 청크 저장
                chunks.append(' '.join(current_chunk))
                
                # 오버랩을 위해 마지막 몇 문장 유지
                overlap_text = ' '.join(current_chunk)
                if len(overlap_text) > overlap:
                    # 오버랩 크기만큼의 문장들 유지
                    overlap_sentences = []
                    overlap_size = 0
                    for s in reversed(current_chunk):
                        overlap_size += len(s)
                        overlap_sentences.insert(0, s)
                        if overlap_size >= overlap:
                            break
                    current_chunk = overlap_sentences
                    current_size = sum(len(s) for s in current_chunk)
                else:
                    current_chunk = []
                    current_size = 0
            
            current_chunk.append(sentence)
            current_size += sentence_len
        
        # 마지막 청크
        if current_chunk:
            chunks.append(' '.join(current_chunk))
        
        return chunks
    
    def _chunk_by_characters(
        self, 
        text: str, 
        chunk_size: int, 
        overlap: int
    ) -> List[str]:
        """
        문자 단위로 청킹
        
        Args:
            text: 입력 텍스트
            chunk_size: 청크 크기
            overlap: 오버랩 크기
            
        Returns:
            청크 리스트
        """
        chunks = []
        start = 0
        text_len = len(text)
        
        while start < text_len:
            end = start + chunk_size
            chunk = text[start:end]
            chunks.append(chunk)
            start = end - overlap
        
        return chunks
    
    def preprocess_document(
        self, 
        text: str, 
        clean: bool = True,
        remove_tables: bool = True,
        chunk: bool = False,
        chunk_size: int = 512
    ) -> List[str]:
        """
        전체 전처리 파이프라인
        
        Args:
            text: 입력 텍스트
            clean: 텍스트 정제 여부
            remove_tables: 표/수식 제거 여부
            chunk: 청킹 여부
            chunk_size: 청크 크기
            
        Returns:
            전처리된 텍스트 또는 청크 리스트
        """
        if clean:
            text = self.clean_text(text)
        
        if remove_tables:
            text = self.remove_tables_and_formulas(text)
        
        if chunk:
            return self.chunk_text(text, chunk_size=chunk_size)
        else:
            return self.split_sentences(text)


if __name__ == "__main__":
    # 테스트 코드
    processor = TextProcessor()
    
    sample_text = """
    이것은 테스트 문장입니다. 
    KSS를 사용하여 문장을 분리합니다!
    정말 잘 작동하나요? 확인해봅시다.
    """
    
    print("문장 분리 테스트:")
    sentences = processor.split_sentences(sample_text)
    for i, sent in enumerate(sentences, 1):
        print(f"{i}. {sent}")
    
    print("\n정제 테스트:")
    dirty_text = "이것은 <b>HTML</b> 태그가 포함된 텍스트입니다.  공백도  많습니다."
    cleaned = processor.clean_text(dirty_text)
    print(cleaned)
