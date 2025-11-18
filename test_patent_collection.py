"""
특허 데이터 수집 테스트 스크립트
"""
import os
import sys
import json
from dotenv import load_dotenv

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.collectors.patent_collector import PatentCollector


def main():
    print("=" * 60)
    print("특허 데이터 수집 테스트")
    print("=" * 60)
    
    # 환경변수 로드
    load_dotenv()
    api_key = os.getenv("KIPRIS_API_KEY")
    
    if not api_key:
        print("❌ KIPRIS_API_KEY가 .env 파일에 설정되지 않았습니다.")
        return
    
    print(f"✅ API 키 로드 완료: {api_key[:10]}...")
    
    # 특허 수집기 초기화
    collector = PatentCollector(api_key)
    
    # 테스트 쿼리
    test_queries = ["스마트시티", "인공지능", "IoT"]
    
    all_patents = []
    
    for query in test_queries:
        print(f"\n🔍 검색 쿼리: '{query}'")
        
        try:
            patents = collector.search_patents(query, limit=3)
            
            if patents:
                print(f"✅ {len(patents)}건 수집 완료")
                for i, patent in enumerate(patents, 1):
                    print(f"\n  {i}. {patent.get('title', 'N/A')}")
                    print(f"     출원번호: {patent.get('id', 'N/A')}")
                    print(f"     출원인: {patent.get('applicant', 'N/A')}")
                    abstract = patent.get('abstract', '')
                    if abstract:
                        print(f"     요약: {abstract[:100]}...")
                
                all_patents.extend(patents)
            else:
                print("⚠️  검색 결과가 없습니다.")
        
        except Exception as e:
            print(f"❌ 오류 발생: {e}")
    
    # 결과 저장
    if all_patents:
        output_file = "data/raw/test_patents.json"
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(all_patents, f, ensure_ascii=False, indent=2)
        
        print(f"\n✅ 총 {len(all_patents)}건의 특허 데이터 저장: {output_file}")
    
    print("\n" + "=" * 60)
    print("테스트 완료!")
    print("=" * 60)


if __name__ == "__main__":
    main()
