# pages/1_📊_분석_대시보드.py
import streamlit as st
import pandas as pd
import plotly.express as px
from utils import load_and_merge_data  # utils.py에서 함수 임포트

st.header("📊 과거 데이터 분석 대시보드")

# --- 사이드바 UI ---
with st.sidebar:
    st.header("🔍 분석 조건 설정")
    selected_years = st.multiselect('분석 연도', options=list(range(2020, 2026)), default=list(range(2020, 2026)))
    region_filter = st.radio("참가제한지역", ('전체', '제주 제한'), horizontal=True)
    st.subheader("추가 필터")
    # 세션 상태 초기화
    if 'contract_method_filter' not in st.session_state:
        st.session_state.contract_method_filter = ['전체']

# --- 메인 페이지 UI ---
if not selected_years:
    st.warning("사이드바에서 분석할 연도를 선택해주세요.")
else:
    data, status = load_and_merge_data(selected_years)

    if status != "success":
        st.error(f"데이터 로딩 실패: {status}")
    elif data.empty:
        st.error("분석할 데이터가 없습니다.")
    else:
        # 계약 방식 필터 옵션을 동적으로 생성
        contract_methods = ['전체'] + sorted(data['cntrctCnclsMthdNm'].unique().tolist())
        st.session_state.contract_method_filter = st.sidebar.multiselect('계약 방식', contract_methods, default=['전체'])
        
        # 데이터 필터링 로직
        filtered_data = data.copy()
        if region_filter == '제주 제한':
            filtered_data = data[(data['rgnLmtYn'] == 'Y') & (data['prtcptPsblRgnNm'].str.contains('제주', na=False))].copy()
        if '전체' not in st.session_state.contract_method_filter and st.session_state.contract_method_filter:
            filtered_data = filtered_data[filtered_data['cntrctCnclsMthdNm'].isin(st.session_state.contract_method_filter)]
        
        st.header(f"📅 분석 기간: {', '.join(map(str, sorted(selected_years)))}")

        if filtered_data.empty:
            st.info("현재 필터 조건에 맞는 데이터가 없습니다.")
        else:
            avg_rate = filtered_data['calculatedRate'].mean()
            median_rate = filtered_data['calculatedRate'].median()
            kpi1, kpi2, kpi3 = st.columns(3)
            kpi1.metric(label="✔️ 필터링된 공고 건수", value=f"{len(filtered_data)} 건")
            kpi2.metric(label="📈 평균 투찰률", value=f"{avg_rate:.2f} %")
            kpi3.metric(label="🎯 중앙값 투찰률", value=f"{median_rate:.2f} %")
            st.markdown("---")
            
            st.subheader("투찰률 분포 및 계약방식별 비교")
            col1, col2 = st.columns((6, 4), gap="large")
            with col1:
                fig1 = px.histogram(filtered_data, x='calculatedRate', nbins=80, title="필터된 공고의 투찰률 분포")
                st.plotly_chart(fig1, use_container_width=True)
            with col2:
                avg_rate_by_method = filtered_data.groupby('cntrctCnclsMthdNm')['calculatedRate'].mean().sort_values().reset_index()
                fig2 = px.bar(avg_rate_by_method, y='cntrctCnclsMthdNm', x='calculatedRate', title="계약 방식별 평균 투찰률", text_auto='.2f')
                fig2.update_layout(yaxis_title=None)
                st.plotly_chart(fig2, use_container_width=True)

            st.markdown("---")
            st.subheader("사업 규모(추정가격)와 투찰률의 관계")
            fig3 = px.scatter(filtered_data, x='presmptPrce', y='calculatedRate',
                               color='cntrctCnclsMthdNm',
                               hover_name='bidNtceNm',
                               labels={'presmptPrce': '추정가격', 'calculatedRate': '투찰률'},
                               title="추정가격이 높을수록 투찰률도 높아질까?")
            fig3.update_xaxes(type='log')
            st.plotly_chart(fig3, use_container_width=True)