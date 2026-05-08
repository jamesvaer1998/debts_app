import streamlit as st
import json
import datetime

# ========== 数据管理 ==========
DATA_FILE = 'debts.json'


def load_data():
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return []


def save_data(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False)


# ========== 页面设置 ==========
st.set_page_config(page_title="赊账管理系统", page_icon="📝")
st.title("📝 摊位赊账管理系统")

# 初始化数据
if 'debts' not in st.session_state:
    st.session_state.debts = load_data()

# ========== 侧边栏菜单 ==========
menu = st.sidebar.radio("菜单", ["➕ 添加赊账", "💰 赊账付款", "📋 查看赊账", "✏️ 更改数据"])

# ========== 1. 添加赊账 ==========
if menu == "➕ 添加赊账":
    st.subheader("➕ 添加赊账")

    with st.form("add_form"):
        name = st.text_input("赊账人姓名")
        thing = st.text_input("物品名称")
        amount = st.number_input("欠款金额", step=1.0, format="%.2f")
        submitted = st.form_submit_button("添加")

        if submitted and name and thing and amount > 0:
            now = datetime.datetime.now().strftime('%Y:%m:%d %H:%M')
            record = {
                'name': name,
                'thing': thing,
                'amount': amount,
                'balance': amount,
                'datetime': now,
                'paid': False,
                'paynow': 0
            }
            st.session_state.debts.append(record)
            save_data(st.session_state.debts)
            st.success(f"✅ 已添加：{name} - ¥{amount}")
        elif submitted:
            st.error("❌ 请填写完整信息")

# ========== 2. 赊账付款 ==========
elif menu == "💰 赊账付款":
    st.subheader("💰 赊账付款")

    # 找出未还清的
    unpaid = [d for d in st.session_state.debts if not d.get('paid', False)]

    if len(unpaid) == 0:
        st.info("暂无未还清的赊账")
    else:
        # 显示选项
        options = {f"{d['name']} - {d['thing']} (欠 ¥{d['balance']:.2f})": i
                   for i, d in enumerate(unpaid)}
        selected = st.selectbox("选择要付款的赊账", list(options.keys()))

        pay_amount = st.number_input("付款金额", step=1.0, format="%.2f")

        if st.button("确认付款"):
            idx = options[selected]
            old = unpaid[idx]

            new_balance = old['balance'] - pay_amount

            old['paynow'] = old.get('paynow', 0) + pay_amount
            old['balance'] = new_balance
            old['paid'] = (new_balance == 0)
            old['datetime'] = datetime.datetime.now().strftime('%Y:%m:%d %H:%M')

            save_data(st.session_state.debts)
            st.success(f"✅ 已收款：{old['name']} - ¥{pay_amount}")
            if new_balance == 0:
                st.balloons()
                st.success("🎉 已结清！")
            else:
                st.info(f"剩余欠款：¥{new_balance:.2f}")

# ========== 3. 查看赊账 ==========
elif menu == "📋 查看赊账":
    st.subheader("📋 查看赊账")

    tab1, tab2 = st.tabs(["❌ 未还清", "✅ 已结清"])

    with tab1:
        unpaid = [d for d in st.session_state.debts if not d.get('paid', False)]
        if len(unpaid) == 0:
            st.info("暂无未还清的赊账")
        else:
            for d in unpaid:
                st.write(f"**{d['name']}** - {d['thing']}")
                st.write(f"欠款：¥{d['balance']:.2f} (原 ¥{d['amount']:.2f})")
                st.write(f"时间：{d.get('datetime', '未知')}")
                st.divider()

    with tab2:
        paid = [d for d in st.session_state.debts if d.get('paid', False)]
        if len(paid) == 0:
            st.info("暂无已结清的记录")
        else:
            for d in paid:
                st.write(f"**{d['name']}** - {d['thing']}")
                st.write(f"原欠款：¥{d['amount']:.2f}")
                st.write(f"时间：{d.get('datetime', '未知')}")
                st.divider()

# ========== 4. 更改数据 ==========
elif menu == "✏️ 更改数据":
    st.subheader("✏️ 更改数据")

    # 选择要改哪条
    options = {f"{d['name']} - {d['thing']} (欠 ¥{d['balance']:.2f})": i
               for i, d in enumerate(st.session_state.debts)}
    selected = st.selectbox("选择要修改的记录", list(options.keys()))

    idx = options[selected]
    old = st.session_state.debts[idx]

    col1, col2 = st.columns(2)
    with col1:
        new_name = st.text_input("新姓名", value=old['name'])
    with col2:
        new_thing = st.text_input("新物品", value=old['thing'])

    new_balance = st.number_input("新欠款金额", value=float(old['balance']), step=1.0)

    if st.button("保存修改"):
        old['name'] = new_name
        old['thing'] = new_thing
        old['balance'] = new_balance
        old['amount'] = new_balance  # 同步原金额
        old['paid'] = (new_balance == 0)
        save_data(st.session_state.debts)
        st.success("✅ 修改成功")
        st.rerun()

# ========== 保存 ==========
# 每次修改后自动保存