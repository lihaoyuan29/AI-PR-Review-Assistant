import streamlit as st
from fetch_pr import get_pr_diff, get_pr_full_files
from ai_reviewer import review_code_with_context

st.set_page_config(page_title="AI PR Review 助手 (高级版)", page_icon="🤖", layout="centered")

st.title("🤖 AI PR Review 助手 ")
st.caption("已启用全文件上下文补全，有效控制漏报与误报。")
st.markdown("---")

with st.sidebar:
    st.header("⚙️ 配置中心")
    api_key = st.text_input("请输入 DeepSeek API Key:", type="password")
    st.markdown("""
    ### 🧠 已启用高级特性
    - **全文件上下文 **：AI 可自动通读变更文件的全貌，防止断章取义产生的误报。
    """)

pr_url = st.text_input("🔗 GitHub PR 链接:", placeholder="例如: https://github.com/microsoft/vscode/pull/129284")

if st.button("🚀 开始智能审查", type="primary"):
    if not api_key:
        st.error("❌ 请先输入你的 DeepSeek API Key！")
    elif not pr_url:
        st.warning("⚠️ 请输入有效的 GitHub PR 链接！")
    else:
        with st.status("🔍 深度分析中...", expanded=True) as status:
            
            st.write("1. 正在拉取代码变更差异 (Diff)...")
            diff_text = get_pr_diff(pr_url)
            if diff_text.startswith("❌"):
                st.error(diff_text); status.update(state="error"); st.stop()
                
            st.write("2. 🚀 正在补全涉及文件的全文本上下文...")
            full_files_text = get_pr_full_files(pr_url)
            if full_files_text.startswith("❌"):
                st.error(full_files_text); status.update(state="error"); st.stop()
                
            st.write("3. 正在联合数据进行 AI 推理分析...")
            review_result = review_code_with_context(diff_text, full_files_text, api_key)
            
            status.update(label="💥 智能上下文评审报告生成成功！", state="complete", expanded=False)
        
        st.markdown("### 📋 AI 深度评审报告 (结合全文件上下文)")
        st.info(review_result)
        st.balloons()