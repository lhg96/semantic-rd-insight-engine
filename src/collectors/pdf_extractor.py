"""
PDF 문서에서 텍스트 추출
"""
import os
from typing import Optional, Dict
import PyPDF2
try:
    import fitz  # PyMuPDF
    PYMUPDF_AVAILABLE = True
except ImportError:
    PYMUPDF_AVAILABLE = False


class PDFExtractor:
    """PDF 텍스트 추출기"""
    
    def __init__(self, use_pymupdf: bool = True):
        """
        Args:
            use_pymupdf: PyMuPDF 사용 여부 (더 정확한 추출)
        """
        self.use_pymupdf = use_pymupdf and PYMUPDF_AVAILABLE
        
        if use_pymupdf and not PYMUPDF_AVAILABLE:
            print("Warning: PyMuPDF not available, falling back to PyPDF2")
    
    def extract_text(self, pdf_path: str) -> Dict[str, any]:
        """
        PDF에서 텍스트 추출
        
        Args:
            pdf_path: PDF 파일 경로
            
        Returns:
            추출된 텍스트와 메타데이터
        """
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF 파일을 찾을 수 없습니다: {pdf_path}")
        
        if self.use_pymupdf:
            return self._extract_with_pymupdf(pdf_path)
        else:
            return self._extract_with_pypdf2(pdf_path)
    
    def _extract_with_pymupdf(self, pdf_path: str) -> Dict[str, any]:
        """
        PyMuPDF를 사용한 텍스트 추출
        
        Args:
            pdf_path: PDF 파일 경로
            
        Returns:
            추출된 데이터
        """
        doc = fitz.open(pdf_path)
        
        text_parts = []
        for page_num in range(len(doc)):
            page = doc[page_num]
            text = page.get_text()
            text_parts.append(text)
        
        full_text = "\n\n".join(text_parts)
        
        # 메타데이터 추출
        metadata = doc.metadata
        
        doc.close()
        
        return {
            'text': full_text,
            'num_pages': len(doc),
            'metadata': metadata,
            'filename': os.path.basename(pdf_path)
        }
    
    def _extract_with_pypdf2(self, pdf_path: str) -> Dict[str, any]:
        """
        PyPDF2를 사용한 텍스트 추출
        
        Args:
            pdf_path: PDF 파일 경로
            
        Returns:
            추출된 데이터
        """
        text_parts = []
        
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            
            num_pages = len(pdf_reader.pages)
            
            for page_num in range(num_pages):
                page = pdf_reader.pages[page_num]
                text = page.extract_text()
                text_parts.append(text)
            
            metadata = pdf_reader.metadata
        
        full_text = "\n\n".join(text_parts)
        
        return {
            'text': full_text,
            'num_pages': num_pages,
            'metadata': metadata if metadata else {},
            'filename': os.path.basename(pdf_path)
        }
    
    def extract_text_by_pages(self, pdf_path: str) -> list:
        """
        페이지별로 텍스트 추출
        
        Args:
            pdf_path: PDF 파일 경로
            
        Returns:
            페이지별 텍스트 리스트
        """
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF 파일을 찾을 수 없습니다: {pdf_path}")
        
        if self.use_pymupdf:
            doc = fitz.open(pdf_path)
            pages = [page.get_text() for page in doc]
            doc.close()
        else:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                pages = [page.extract_text() for page in pdf_reader.pages]
        
        return pages


if __name__ == "__main__":
    # 테스트 코드
    extractor = PDFExtractor()
    
    # 테스트 PDF 파일 경로
    test_pdf = "sample.pdf"
    
    if os.path.exists(test_pdf):
        result = extractor.extract_text(test_pdf)
        print(f"페이지 수: {result['num_pages']}")
        print(f"텍스트 길이: {len(result['text'])} 문자")
        print(f"첫 200자:\n{result['text'][:200]}")
    else:
        print(f"테스트 파일이 없습니다: {test_pdf}")
