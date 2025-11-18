"""
KIPRIS 특허 Open API를 통한 특허 데이터 수집
"""
import requests
import json
from typing import List, Dict, Optional
from datetime import datetime


class PatentCollector:
    """특허 데이터 수집기"""
    
    def __init__(self, api_key: str):
        """
        Args:
            api_key: KIPRIS Open API 키
        """
        self.api_key = api_key
        self.base_url = "http://plus.kipris.or.kr/kipo-api/kipi/patUtiModInfoSearchSevice"
        
    def search_patents(
        self, 
        keyword: str, 
        start: int = 1, 
        limit: int = 100
    ) -> List[Dict]:
        """
        특허 검색
        
        Args:
            keyword: 검색 키워드
            start: 시작 번호
            limit: 최대 결과 수
            
        Returns:
            특허 정보 리스트
        """
        endpoint = f"{self.base_url}/inventionSearchInfo"
        
        params = {
            "inventionTitle": keyword,
            "numOfRows": limit,
            "pageNo": start,
            "ServiceKey": self.api_key
        }
        
        try:
            response = requests.get(endpoint, params=params, timeout=30)
            response.raise_for_status()
            
            # 응답 확인
            print(f"API 응답 상태: {response.status_code}")
            print(f"응답 내용 (처음 500자): {response.text[:500]}")
            
            data = response.json()
            patents = self._parse_patent_data(data)
            
            return patents
            
        except requests.exceptions.RequestException as e:
            print(f"특허 검색 오류: {e}")
            print(f"응답 내용: {response.text if 'response' in locals() else 'N/A'}")
            return []
        except Exception as e:
            print(f"데이터 파싱 오류: {e}")
            return []
    
    def _parse_patent_data(self, raw_data: Dict) -> List[Dict]:
        """
        특허 데이터 파싱
        
        Args:
            raw_data: API 응답 원본 데이터
            
        Returns:
            파싱된 특허 정보 리스트
        """
        patents = []
        
        # API 응답 구조에 맞게 데이터 추출
        items = raw_data.get("response", {}).get("body", {}).get("items", {}).get("item", [])
        
        if not isinstance(items, list):
            items = [items]
        
        for item in items:
            patent = {
                "id": item.get("applicationNumber", ""),
                "title": item.get("inventionTitle", ""),
                "abstract": item.get("astrtCont", ""),
                "applicant": item.get("applicantName", ""),
                "application_date": item.get("applicationDate", ""),
                "registration_number": item.get("registrationNumber", ""),
                "type": "patent",
                "source": "KIPRIS",
                "collected_at": datetime.now().isoformat()
            }
            patents.append(patent)
        
        return patents
    
    def save_to_file(self, patents: List[Dict], filename: str):
        """
        특허 데이터를 JSON 파일로 저장
        
        Args:
            patents: 특허 정보 리스트
            filename: 저장할 파일명
        """
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(patents, f, ensure_ascii=False, indent=2)
        
        print(f"특허 {len(patents)}건 저장 완료: {filename}")


if __name__ == "__main__":
    # 테스트 코드
    API_KEY = "your_api_key_here"
    
    collector = PatentCollector(API_KEY)
    results = collector.search_patents("스마트시티", limit=10)
    
    print(f"검색 결과: {len(results)}건")
    if results:
        print(f"첫 번째 특허: {results[0]['title']}")
