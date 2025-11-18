"""
arXiv, Semantic Scholar 등의 논문 데이터 수집
"""
import requests
from typing import List, Dict, Optional
from datetime import datetime
import time


class PaperCollector:
    """논문 데이터 수집기"""
    
    def __init__(self):
        self.arxiv_base_url = "http://export.arxiv.org/api/query"
        self.semantic_scholar_url = "https://api.semanticscholar.org/graph/v1/paper/search"
        
    def search_arxiv(
        self, 
        query: str, 
        max_results: int = 10,
        category: Optional[str] = None
    ) -> List[Dict]:
        """
        arXiv 논문 검색
        
        Args:
            query: 검색 키워드
            max_results: 최대 결과 수
            category: arXiv 카테고리 (예: cs.AI, cs.LG)
            
        Returns:
            논문 정보 리스트
        """
        papers = []
        
        search_query = query
        if category:
            search_query = f"cat:{category} AND {query}"
        
        params = {
            'search_query': search_query,
            'start': 0,
            'max_results': max_results,
            'sortBy': 'relevance',
            'sortOrder': 'descending'
        }
        
        try:
            response = requests.get(self.arxiv_base_url, params=params, timeout=30)
            response.raise_for_status()
            
            # XML 파싱 (feedparser 사용 권장)
            import feedparser
            feed = feedparser.parse(response.text)
            
            for entry in feed.entries:
                paper = {
                    'id': entry.id.split('/abs/')[-1],
                    'title': entry.title,
                    'abstract': entry.summary,
                    'authors': [author.name for author in entry.authors],
                    'published': entry.published,
                    'categories': [tag.term for tag in entry.tags],
                    'pdf_url': entry.link.replace('abs', 'pdf'),
                    'type': 'paper',
                    'source': 'arXiv',
                    'collected_at': datetime.now().isoformat()
                }
                papers.append(paper)
                
        except Exception as e:
            print(f"arXiv 검색 오류: {e}")
        
        return papers
    
    def search_semantic_scholar(
        self, 
        query: str, 
        limit: int = 10,
        fields: Optional[List[str]] = None
    ) -> List[Dict]:
        """
        Semantic Scholar API를 통한 논문 검색
        
        Args:
            query: 검색 키워드
            limit: 최대 결과 수
            fields: 요청할 필드 리스트
            
        Returns:
            논문 정보 리스트
        """
        papers = []
        
        if fields is None:
            fields = ['title', 'abstract', 'authors', 'year', 'citationCount', 'url']
        
        params = {
            'query': query,
            'limit': limit,
            'fields': ','.join(fields)
        }
        
        headers = {
            'User-Agent': 'Mozilla/5.0'
        }
        
        try:
            response = requests.get(
                self.semantic_scholar_url, 
                params=params, 
                headers=headers,
                timeout=30
            )
            response.raise_for_status()
            
            data = response.json()
            
            for item in data.get('data', []):
                paper = {
                    'id': item.get('paperId', ''),
                    'title': item.get('title', ''),
                    'abstract': item.get('abstract', ''),
                    'authors': [author.get('name', '') for author in item.get('authors', [])],
                    'year': item.get('year', ''),
                    'citation_count': item.get('citationCount', 0),
                    'url': item.get('url', ''),
                    'type': 'paper',
                    'source': 'Semantic Scholar',
                    'collected_at': datetime.now().isoformat()
                }
                papers.append(paper)
            
            time.sleep(1)  # API rate limit 고려
            
        except Exception as e:
            print(f"Semantic Scholar 검색 오류: {e}")
        
        return papers
    
    def download_pdf(self, pdf_url: str, save_path: str) -> bool:
        """
        논문 PDF 다운로드
        
        Args:
            pdf_url: PDF URL
            save_path: 저장 경로
            
        Returns:
            성공 여부
        """
        try:
            response = requests.get(pdf_url, timeout=60)
            response.raise_for_status()
            
            with open(save_path, 'wb') as f:
                f.write(response.content)
            
            print(f"PDF 다운로드 완료: {save_path}")
            return True
            
        except Exception as e:
            print(f"PDF 다운로드 오류: {e}")
            return False


if __name__ == "__main__":
    # 테스트 코드
    collector = PaperCollector()
    
    print("arXiv 논문 검색 중...")
    arxiv_papers = collector.search_arxiv("machine learning", max_results=5)
    print(f"검색 완료: {len(arxiv_papers)}건")
    if arxiv_papers:
        print(f"첫 번째 논문: {arxiv_papers[0]['title']}")
    
    print("\nSemantic Scholar 검색 중...")
    ss_papers = collector.search_semantic_scholar("deep learning", limit=5)
    print(f"검색 완료: {len(ss_papers)}건")
    if ss_papers:
        print(f"첫 번째 논문: {ss_papers[0]['title']}")
