# pages/2_🧮_투찰금액_시뮬레이터.py
import streamlit as st
from utils import calculate_bidding_range # utils.py에서 함수 임포트

st.header("🧮 투찰금액 시뮬레이터")
st.markdown("입찰 공고의 주요 값들을 입력하면, 가능한 모든 시나리오를 계산하여 유효 투찰 금액의 전체 범위를 예측합니다.")
    
with st.expander("입력값 설명 보기"):
    st.info(
        """
        - **기초금액**: 예비가격 작성의 기준이 되는 금액입니다.
        - **A값**: 국민연금, 건강보험료 등 고정적으로 반영되는 비용입니다. (0일 수 있습니다)
        - **순공사원가**: 재료비, 노무비, 경비 등 실제 공사에 투입되는 원가입니다. (0일 수 있습니다)
        - **낙찰하한율**: 적격심사 통과를 위한 최소 투찰률입니다. (예: 86.745)
        - **산정범위**: 기초금액을 기준으로 복수예비가격이 생성되는 범위입니다. (예: ±2%)
        """
    )

col1, col2 = st.columns(2)
with col1:
    base_amount = st.number_input("기초금액 (원)", min_value=0, step=1000000, value=1_000_000_000)
    a_value = st.number_input("A값 (원)", min_value=0, step=1000000, value=50_000_000)
    net_cost = st.number_input("순공사원가 (원)", min_value=0, step=1000000, value=600_000_000)
    
with col2:
    lower_limit_rate = st.number_input("낙찰하한율 (%)", min_value=0.0, step=0.001, value=86.745, format="%.3f")
    range_percent = st.selectbox("산정범위", options=[2, 3], format_func=lambda x: f"±{x}%")

if st.button("예상 투찰 금액 범위 계산", use_container_width=True):
    if base_amount > 0:
        results = calculate_bidding_range(base_amount, a_value, net_cost, lower_limit_rate, range_percent)
        
        st.success("✅ 시뮬레이션 완료!")
        st.markdown("---")
        
        res_col1, res_col2 = st.columns(2)
        with res_col1:
            st.metric(label="📈 최저 예상 투찰금액", value=f"₩ {results['min_bid']:,.0f}")
        with res_col2:
            st.metric(label="📉 최고 예상 투찰금액", value=f"₩ {results['max_bid']:,.0f}")
            
        with st.expander("자세한 시뮬레이션 정보 보기"):
            st.write(f"- **분석 시나리오**: {results['combinations_count']:,} 가지")
            st.write(f"- **예상 예정가격 범위**: ₩ {results['min_prearranged_price']:,.0f} ~ ₩ {results['max_prearranged_price']:,.0f}")
    else:
        st.error("계산에 필요한 기초금액은 0보다 커야 합니다.")