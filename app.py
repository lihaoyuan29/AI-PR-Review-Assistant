import streamlit as st
from fetch_pr import get_pr_diff, get_pr_full_files
from ai_reviewer import review_code_with_context

# 1. 页面基础配置：改为 wide 模式，让代码展示更宽敞
st.set_page_config(page_title="AI PR Review 助手", page_icon="💻", layout="wide")

st.title("💻 AI PR Review 助手")
st.caption("搭载 Level 1 全文件上下文补全，已启用专业对话式 UI。")

# 2. 侧边栏：保留配置中心
with st.sidebar:
    st.header("⚙️ 配置中心")
    api_key = st.text_input("请输入 DeepSeek API Key:", type="password", help="Key 仅在本地运行，不会泄露")
    st.markdown("---")
    st.markdown("### 💡 使用提示\n请在右侧底部的聊天框中输入您的 PR 链接。")

# 3. 初始化会话状态，用于保存历史聊天记录
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "您好！我是您的专属 AI 代码审查助手。请在下方输入 GitHub PR 链接，我将为您进行深度分析。"}
    ]

# 4. 渲染历史聊天记录
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 5. 核心聊天交互区
if pr_url := st.chat_input("🔗 请输入 GitHub PR 链接 (例如: https://github.com/.../pull/123)"):
    
    # 前置拦截：检查 Key
    if not api_key:
        st.error("❌ 请先在左侧配置中心输入您的 DeepSeek API Key！")
        st.stop()

    # 步骤 A：显示用户的请求
    st.session_state.messages.append({"role": "user", "content": f"请帮我审查这个 PR: {pr_url}"})
    with st.chat_message("user"):
        st.markdown(f"请帮我审查这个 PR: `{pr_url}`")

    # 步骤 B：AI 助手的处理与回复区
    with st.chat_message("assistant"):
        # 将原本暴露在外的进度条收纳进 status 展开器中，界面更整洁
        with st.status("🔍 正在深度解析代码上下文...", expanded=True) as status:
            
            st.write("1. 正在拉取代码变更差异 (Diff)...")
            diff_text = get_pr_diff(pr_url)
            if diff_text.startswith("❌"):
                status.update(label="拉取失败", state="error")
                st.error(diff_text)
                st.stop()
                
            st.write("2. 🚀 正在补全涉及文件的全文本上下文...")
            full_files_text = get_pr_full_files(pr_url)
            if full_files_text.startswith("❌"):
                status.update(label="拉取失败", state="error")
                st.error(full_files_text)
                st.stop()
                
            st.write("3. 🧠 正在联合数据进行大模型推理...")
            review_result = review_code_with_context(diff_text, full_files_text, api_key)
            
            status.update(label="审查完成！", state="complete", expanded=False)
        
        # 将生成的 Markdown 报告优雅地输出在对话流中，完美解决之前的排版溢出问题
        st.markdown(review_result)
        
        # 将 AI 的回复追加到历史记录中
        st.session_state.messages.append({"role": "assistant", "content": review_result})