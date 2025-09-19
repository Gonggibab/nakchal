# utils.py
import pandas as pd
import os
import itertools
import numpy as np

def load_and_merge_data(years):
    """
    선택된 연도의 '낙찰 정보'와 '입찰공고 정보'를 불러와 병합하고 정제합니다.
    """
    data_dir = 'data'
    
    # 입찰공고 정보 불러오기
    announcements_li = []
    for year in years:
        filename = f'jeju_announcements_{year}_filtered.csv'
        file_path = os.path.join(data_dir, filename)
        if os.path.exists(file_path):
            announcements_li.append(pd.read_csv(file_path))
    if not announcements_li: 
        return pd.DataFrame(), f"입찰공고({years}) 파일을 찾을 수 없습니다."

    # 낙찰 정보 불러오기
    bids_li = []
    for year in years:
        filename = f'jeju_construction_bids_{year}_filtered.csv'
        file_path = os.path.join(data_dir, filename)
        if os.path.exists(file_path):
            bids_li.append(pd.read_csv(file_path))
    if not bids_li: 
        return pd.DataFrame(), f"낙찰정보({years}) 파일을 찾을 수 없습니다."
    
    announcements_df = pd.concat(announcements_li, axis=0, ignore_index=True)
    bids_df = pd.concat(bids_li, axis=0, ignore_index=True)
    
    # '입찰공고번호'를 기준으로 두 데이터 병합
    bids_subset = bids_df[['bidNtceNo', 'rsrvtnPrce', 'fnlSucsfAmt']].drop_duplicates(subset=['bidNtceNo'], keep='last')
    merged_df = pd.merge(announcements_df, bids_subset, on='bidNtceNo', how='inner')

    # 데이터 정제 및 '투찰률' 계산
    for col in ['rsrvtnPrce', 'fnlSucsfAmt', 'presmptPrce']:
        merged_df[col] = pd.to_numeric(merged_df[col], errors='coerce')
    
    merged_df.dropna(subset=['rsrvtnPrce', 'fnlSucsfAmt', 'presmptPrce'], inplace=True)
    merged_df = merged_df[merged_df['rsrvtnPrce'] > 0].copy()
    merged_df['calculatedRate'] = (merged_df['fnlSucsfAmt'] / merged_df['rsrvtnPrce']) * 100
    # 이상치 제거 (상식적인 투찰률 범위 70% ~ 110%)
    merged_df = merged_df[merged_df['calculatedRate'].between(70, 110)]
    
    return merged_df, "success"

def calculate_bidding_range(base_amount, a_value, net_cost, lower_limit_rate, range_percent):
    """
    입찰 공고 정보를 바탕으로 가능한 모든 투찰 금액 범위를 시뮬레이션합니다.
    """
    price_range = range_percent / 100.0
    # 복수예비가격 15개 생성 (조달청 표준 방식 근사)
    multiple_prices = np.linspace(base_amount * (1 - price_range), base_amount * (1 + price_range), 15)
    
    # 15개 중 4개를 뽑는 모든 조합 계산
    combinations = list(itertools.combinations(multiple_prices, 4))
    possible_prearranged_prices = [sum(combo) / 4 for combo in combinations]
    
    valid_bid_prices = []
    for prearranged_price in possible_prearranged_prices:
        estimation_rate = prearranged_price / base_amount
        # A값 적용 하한선
        limit_1 = ((prearranged_price - a_value) * (lower_limit_rate / 100)) + a_value
        # 순공사원가 적용 하한선
        limit_2 = net_cost * estimation_rate * 0.98
        # 두 값 중 높은 값을 최종 하한선으로 채택
        valid_bid_prices.append(max(limit_1, limit_2))

    return {
        "combinations_count": len(combinations),
        "min_prearranged_price": min(possible_prearranged_prices),
        "max_prearranged_price": max(possible_prearranged_prices),
        "min_bid": min(valid_bid_prices),
        "max_bid": max(valid_bid_prices)
    }