import streamlit as st

st.set_page_config(page_title="メルカリ専用 利益シミュレーター", layout="wide")

def check_password():
    if "password_correct" not in st.session_state:
        st.session_state.password_correct = False
    if st.session_state.password_correct:
        return True
    st.title("🔒 パスワード保護")
    st.write("このアプリは関係者専用です。")
    correct_password = "buppan2026"
    user_password = st.text_input("パスワードを入力してください", type="password")
    if st.button("ログイン"):
        if user_password == correct_password:
            st.session_state.password_correct = True
            st.rerun()
        else:
            st.error("❌ パスワードが正しくありません")
    return False

if check_password():
    st.title("🤝 メルカリ・メルカリShops専用 利益シミュレーター")
    st.write("仕入れは日本円のみ！送料を選んで販売価格を入力するだけで、手数料（10%）を自動計算して利益を出します。")

    st.sidebar.header("📥 ① コスト（原価）設定")
    cost_jpy = st.sidebar.number_input("仕入れ原価 (円)", min_value=0, value=1000, step=100)

    shipping_methods = {
        "ネコポス（らくらくメルカリ便：210円）": 210,
        "ゆうパケット（ゆうゆうメルカリ便：230円）": 230,
        "ゆうパケットポスト（ゆうゆうメルカリ便：215円）": 215,
        "宅急便コンパクト（箱代70円込み：520円）": 520,
        "ゆうパケットプラス（箱代100円込み：555円）": 555,
        "宅急便 60サイズ（750円）": 750,
        "宅急便 80サイズ（850円）": 850,
        "ゆうパック 60サイズ（750円）": 750,
        "その他（下の箱で手入力する）": 0
    }

    selected_shipping = st.sidebar.selectbox("発送方法を選択してください", list(shipping_methods.keys()))

    if selected_shipping == "その他（下の箱で手入力する）":
        dom_shipping = st.sidebar.number_input("送料を手入力 (円)", min_value=0, value=0, step=10)
    else:
        dom_shipping = shipping_methods[selected_shipping]

    other_cost = st.sidebar.number_input("その他経費（袋・箱代・梱包材など）(円)", min_value=0, value=30, step=5)
    total_cost = cost_jpy + dom_shipping + other_cost

    st.subheader("📊 現在の総コスト（原価合計）")
    st.info(f"仕入れ原価: {cost_jpy:,} 円 + 送料: {dom_shipping:,} 円 + その他経費: {other_cost:,} 円 ＝ **総コスト: {total_cost:,} 円**")

    st.write("---")
    st.subheader("⚙️ 販売設定")

    col_plat, col_mode = st.columns(2)

    with col_plat:
        platform = st.selectbox("販売先を選択してください", ["メルカリ (手数料10%)", "メルカリShops (手数料10%)"])
        fee_rate = 0.10

    with col_mode:
        mode = st.radio("計算モードを選んでください", ["① 販売価格から利益を計算する", "② 目標利益率から販売価格を逆算する"])

    st.write("---")

    if mode == "① 販売価格から利益を計算する":
        st.subheader("🧮 販売価格から利益を計算")
        sell_price = st.number_input("販売予定の価格を入力してください (円)", min_value=0, value=total_cost * 2, step=100)
        
        if sell_price > 0:
            fee = int(sell_price * fee_rate)
            profit = int(sell_price - fee - total_cost)
            profit_margin = (profit / sell_price) * 100
            
            c1, c2, c3 = st.columns(3)
            c1.metric("販売手数料 (10%)", f"{fee:,} 円")
            c2.metric("純利益（手元に残るお金）", f"{profit:,} 円")
            c3.metric("利益率", f"{profit_margin:.1f} %")
            
            if profit < 0:
                st.error("⚠️ 赤字になっています！販売価格を上げるか、送料・原価を見直してください。")
            else:
                st.success("✅ 黒字です！利益がしっかり出ています。")
    else:
        st.subheader("🧮 目標利益率から販売価格を自動逆算")
        target_margin = st.number_input("目標とする利益率を入力してください (%)", min_value=0.0, max_value=85.0, value=30.0, step=5.0)
        
        denom = 1 - fee_rate - (target_margin / 100.0)
        
        if denom <= 0:
            st.error("❌ 目標利益率が高すぎます。数値を下げてください。")
        else:
            suggested_price = int(total_cost / denom)
            fee = int(suggested_price * fee_rate)
            profit = int(suggested_price - fee - total_cost)
            
            c1, c2, c3 = st.columns(3)
            c1.metric("推奨販売価格（この価格で出品する）", f"{suggested_price:,} 円")
            c2.metric("その時の販売手数料 (10%)", f"{fee:,} 円")
            c3.metric("見込み純利益", f"{profit:,} 円")
