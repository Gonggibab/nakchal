import requests
import pandas as pd
import os
from datetime import datetime, timedelta
import time

# config.py 파일에서 API 키를 직접 불러옵니다.
from config import API_KEY

# '입찰공고 정보'를 위한 API 정보
BASE_URL = "http://apis.data.go.kr/1230000/ao/PubDataOpnStdService"
OPERATION = "getDataSetOpnStdBidPblancInfo" 

def run_collection(year: int):
    """'입찰공고 정보'를 연도별로 수집하여 저장합니다."""
    
    print(f"🚀 {year}년 입찰공고 정보 수집을 시작합니다.")
    all_items = []
    
    # 1. 1년치 날짜 범위를 하루 단위로 생성
    start_date = datetime(year, 1, 1)
    end_date = datetime(year, 12, 31)
    total_days = (end_date - start_date).days + 1
    
    # 2. 하루씩 순차적으로 API 요청
    for i in range(total_days):
        current_date = start_date + timedelta(days=i)
        date_str_start = current_date.strftime('%Y%m%d0000')
        date_str_end = current_date.strftime('%Y%m%d2359')
        
        print(f"[{i+1}/{total_days}] {current_date.strftime('%Y-%m-%d')} 데이터 요청 중...")
        
        # '입찰공고 정보' API에 맞는 파라미터 사용
        params = {
            'ServiceKey': API_KEY, 'pageNo': 1, 'numOfRows': 100, 'type': 'json',
            'bidNtceBgnDt': date_str_start, 
            'bidNtceEndDt': date_str_end,
        }
        
        try:
            response = requests.get(f"{BASE_URL}/{OPERATION}", params=params, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                header = data.get('response', {}).get('header', {})
                if header.get('resultCode') == '00':
                    body = data.get('response', {}).get('body', {})
                    items_data = body.get('items', [])
                    if items_data:
                        # API 응답을 받은 후 '공사' 데이터만 리스트에 추가
                        construction_items = [item for item in items_data if item.get('bsnsDivNm') == '공사']
                        all_items.extend(construction_items)

        except Exception:
            print(f"  -> {current_date.strftime('%Y-%m-%d')} 처리 중 문제 발생. 건너뜁니다.")
            time.sleep(1)
            continue
            
    # 3. 모든 요청 완료 후 데이터 저장
    if not all_items:
        print("\n최종적으로 수집된 공사 공고 데이터가 없습니다.")
        return

    print(f"\n📊 총 {len(all_items)}건의 공사 공고 데이터를 수집했습니다. 제주 지역 정보를 필터링합니다.")
    df = pd.DataFrame(all_items)
    # '수요기관명'에 '제주'가 포함된 공고만 필터링
    jeju_df = df[df['dmndInsttNm'].str.contains('제주', na=False)].copy()

    if jeju_df.empty:
        print("⚠️ 수집된 데이터 중 제주 지역에 해당하는 공고를 찾지 못했습니다.")
        return

    print(f"💾 필터링된 {len(jeju_df)}건의 제주 지역 공고를 파일로 저장합니다.")
    os.makedirs('data', exist_ok=True)
    # 파일 이름을 'announcements'로 변경하여 저장
    file_path = os.path.join('data', f'jeju_announcements_{year}_filtered.csv')
    
    # 필터링된 jeju_df를 저장
    jeju_df.to_csv(file_path, index=False, encoding='utf-8-sig')
    print(f"✅ 저장 완료: {file_path}")


# --- 메인 실행 부분 ---
if __name__ == "__main__":
    print("="*50)
    print("나라장터 '입찰공고 정보' 수집 (안정-단순 버전)")
    print("="*50)
    
    try:
        year_input = input("수집할 연도를 입력하세요: ")
        target_year = int(year_input)
        run_collection(target_year)
    except ValueError:
        print("❗️ 숫자 연도를 입력해야 합니다.")
    
    print("\n프로그램을 종료합니다.")