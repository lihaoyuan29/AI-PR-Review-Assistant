import streamlit as st
from fetch_pr import get_pr_diff
from ai_reviewer import review_code

# 1. 网页页面基本配置
st.set_page_config(
    page_title="AI PR Review 助手",
    page_icon="🤖",
    layout="centered"
)

# 2. 网页顶部的标题和介绍
st.title("🤖 AI PR Review 助手")
st.caption("基于大模型的自动化代码审查工具，助你轻松把控代码质量。")

st.markdown("---")

# 3. 侧边栏：用于输入敏感的 API Key
with st.sidebar:
    st.header("⚙️ 配置中心")
    api_key = st.text_input("请输入 DeepSeek API Key:", type="password", help="你的 Key 会在本地运行，不会被泄露")
    st.markdown("""
    ### 使用说明
    1. 在上方填入你的 DeepSeek API Key。
    2. 在右侧主界面输入想要审查的 GitHub 公开 PR 链接。
    3. 点击‘开始智能审查’按钮。
    """)

# 4. 主界面输入框
pr_url = st.text_input(
    "🔗 GitHub PR 链接:", 
    placeholder="例如: https://github.com/microsoft/vscode/pull/129284"
)

# 5. 核心触发按钮
if st.button("🚀 开始智能审查", type="primary"):
    # 基础校验
    if not api_key:
        st.error("❌ 请先在左侧配置中心输入你的 DeepSeek API Key！")
    elif not pr_url:
        st.warning("⚠️ 请输入有效的 GitHub PR 链接！")
    else:
        # 创建一个优雅的加载动画状态
        with st.status("🔍 正在处理中...", expanded=True) as status:
            
            st.write("正在向 GitHub 请求代码变更数据 (Diff)...")
            diff_text = get_pr_diff(pr_url)
            
            if diff_text.startswith("❌"):
                st.error(diff_text)
                status.update(label="处理失败", state="error")
                st.stop()
                
            if not diff_text.strip():
                st.warning("该 PR 没有实质性的代码更改。")
                status.update(label="处理完毕", state="complete")
                st.stop()
                
            st.write("数据获取成功！正在呼叫 DeepSeek 引擎进行智能分析...")
            review_result = review_code(diff_text, api_key)
            
            status.update(label="💥 智能审查报告生成成功！", state="complete", expanded=False)
        
        # 将 AI 返回的 Markdown 报告优雅地渲染在网页上
        st.markdown("### 📋 AI 评审报告")
        st.info(review_result)
        st.balloons() 