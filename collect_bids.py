import requests
import pandas as pd
import os
from datetime import datetime, timedelta
import time
import json

# config.py 파일에서 API 키를 직접 불러옵니다.
from config import API_KEY

# API 서비스 및 오퍼레이션 정보
BASE_URL = "http://apis.data.go.kr/1230000/ao/PubDataOpnStdService"
OPERATION = "getDataSetOpnStdScsbidInfo"

def run_collection(year: int):
    """가장 단순한 방식으로 연간 데이터를 수집하고 저장합니다."""
    
    print(f"🚀 {year}년 데이터 수집을 가장 기본적인 방식으로 시작합니다.")
    all_items = []
    
    # 1. 날짜 범위 생성 (pandas 없이 기본 라이브러리만 사용)
    start_date = datetime(year, 1, 1)
    end_date = datetime(year, 12, 31)
    total_days = (end_date - start_date).days + 1
    
    # 2. 하루씩 순차적으로 API 요청
    for i in range(total_days):
        current_date = start_date + timedelta(days=i)
        date_str_start = current_date.strftime('%Y%m%d0000')
        date_str_end = current_date.strftime('%Y%m%d2359')
        
        # 진행 상황을 단순 텍스트로 출력
        print(f"[{i+1}/{total_days}] {current_date.strftime('%Y-%m-%d')} 데이터 요청 중...")
        
        params = {
            'ServiceKey': API_KEY, 'pageNo': 1, 'numOfRows': 100, 'type': 'json',
            'bsnsDivCd': '3', 'opengBgnDt': date_str_start, 'opengEndDt': date_str_end,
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
                        all_items.extend(items_data)
            # 200 성공이 아니거나, JSON 파싱 실패 등 모든 예외는 그냥 지나가고 다음 날짜로 넘어감
        except Exception:
            # 문제가 발생한 날짜는 건너뛰고 계속 진행
            print(f"  -> {current_date.strftime('%Y-%m-%d')} 처리 중 문제 발생. 건너뜁니다.")
            time.sleep(1) # 오류 발생 시 잠시 대기
            continue
            
    # 3. 모든 요청 완료 후 데이터 저장
    if not all_items:
        print("\n최종적으로 수집된 데이터가 없습니다.")
        return

    print(f"\n📊 총 {len(all_items)}건의 데이터를 수집했습니다. 제주 지역 정보를 필터링합니다.")
    df = pd.DataFrame(all_items)
    jeju_df = df[df['dmndInsttNm'].str.contains('제주', na=False)].copy()

    if jeju_df.empty:
        print("⚠️ 수집된 데이터 중 제주 지역에 해당하는 정보를 찾지 못했습니다.")
        return

    print(f"💾 필터링된 {len(jeju_df)}건의 제주 지역 데이터를 파일로 저장합니다.")
    os.makedirs('data', exist_ok=True)
    file_path = os.path.join('data', f'jeju_construction_bids_{year}_filtered.csv')
    
    df.to_csv(file_path, index=False, encoding='utf-8-sig')
    print(f"✅ 저장 완료: {file_path}")


# --- 메인 실행 부분 ---
if __name__ == "__main__":
    print("="*50)
    print("나라장터 공사 낙찰 정보 수집 (최종-단순 버전)")
    print("="*50)
    
    year_input = input("수집할 연도를 입력하세요: ")
    try:
        target_year = int(year_input)
        run_collection(target_year)
    except ValueError:
        print("❗️ 숫자 연도를 입력해야 합니다.")
    
    print("\n프로그램을 종료합니다.")