"""
K-Startup, NTIS 등 정부 사업공고 크롤링
"""
import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
from datetime import datetime
import time


class AnnouncementCollector:
    """사업공고 데이터 수집기"""
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    def collect_kstartup(self, page: int = 1, limit: int = 10) -> List[Dict]:
        """
        K-Startup 사업공고 수집
        
        Args:
            page: 페이지 번호
            limit: 최대 수집 개수
            
        Returns:
            사업공고 정보 리스트
        """
        url = "https://www.k-startup.go.kr/web/contents/bizpbanc-ongoing.do"
        
        announcements = []
        
        try:
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 실제 사이트 구조에 맞게 선택자 수정 필요
            items = soup.select('.list-item')[:limit]
            
            for item in items:
                announcement = {
                    'id': item.get('data-id', ''),
                    'title': item.select_one('.tit').text.strip() if item.select_one('.tit') else '',
                    'organization': item.select_one('.org').text.strip() if item.select_one('.org') else '',
                    'start_date': item.select_one('.date-start').text.strip() if item.select_one('.date-start') else '',
                    'end_date': item.select_one('.date-end').text.strip() if item.select_one('.date-end') else '',
                    'link': item.select_one('a')['href'] if item.select_one('a') else '',
                    'type': 'announcement',
                    'source': 'K-Startup',
                    'collected_at': datetime.now().isoformat()
                }
                
                # 상세 정보 수집 (optional)
                if announcement['link']:
                    detail = self._get_announcement_detail(announcement['link'])
                    announcement['content'] = detail
                
                announcements.append(announcement)
                time.sleep(0.5)  # 서버 부하 방지
            
        except requests.exceptions.RequestException as e:
            print(f"K-Startup 수집 오류: {e}")
        
        return announcements
    
    def collect_ntis(self, keyword: str = "", limit: int = 10) -> List[Dict]:
        """
        NTIS 사업공고 수집
        
        Args:
            keyword: 검색 키워드
            limit: 최대 수집 개수
            
        Returns:
            사업공고 정보 리스트
        """
        url = "https://www.ntis.go.kr/rndsts/announce/searchAnnounce.do"
        
        announcements = []
        
        params = {
            'searchWord': keyword,
            'pageSize': limit
        }
        
        try:
            response = requests.get(url, params=params, headers=self.headers, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 실제 사이트 구조에 맞게 선택자 수정 필요
            items = soup.select('.announcement-item')[:limit]
            
            for item in items:
                announcement = {
                    'id': item.get('data-id', ''),
                    'title': item.select_one('.title').text.strip() if item.select_one('.title') else '',
                    'organization': item.select_one('.organization').text.strip() if item.select_one('.organization') else '',
                    'period': item.select_one('.period').text.strip() if item.select_one('.period') else '',
                    'type': 'announcement',
                    'source': 'NTIS',
                    'collected_at': datetime.now().isoformat()
                }
                announcements.append(announcement)
            
        except requests.exceptions.RequestException as e:
            print(f"NTIS 수집 오류: {e}")
        
        return announcements
    
    def _get_announcement_detail(self, url: str) -> str:
        """
        공고 상세 내용 수집
        
        Args:
            url: 공고 상세 페이지 URL
            
        Returns:
            공고 상세 내용
        """
        try:
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 본문 추출 (실제 구조에 맞게 수정 필요)
            content = soup.select_one('.content-body')
            if content:
                return content.get_text(strip=True)
            
        except Exception as e:
            print(f"상세 정보 수집 오류: {e}")
        
        return ""


if __name__ == "__main__":
    # 테스트 코드
    collector = AnnouncementCollector()
    
    print("K-Startup 공고 수집 중...")
    kstartup_data = collector.collect_kstartup(limit=5)
    print(f"수집 완료: {len(kstartup_data)}건")
    
    print("\nNTIS 공고 수집 중...")
    ntis_data = collector.collect_ntis(keyword="AI", limit=5)
    print(f"수집 완료: {len(ntis_data)}건")
