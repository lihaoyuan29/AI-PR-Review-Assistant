import os
from openai import OpenAI

def review_code(diff_text, api_key):
    """
    调用 DeepSeek 大模型对代码变更进行审查
    """
    # 初始化 OpenAI 客户端，将其指向 DeepSeek 的官方接口
    client = OpenAI(
        api_key=api_key,
        base_url="https://api.deepseek.com" # DeepSeek 的官方兼容 endpoint
    )

    # System Prompt：给大模型设定专业人设和任务目标
    system_prompt = """你是一个资深的研发工程师和代码审查专家。
请对以下传入的 PR 代码变更（Diff 格式）进行严谨的审查。
你的任务是：
1. 【变更总结】：用一两句话概括这段代码修改了什么。
2. 【风险识别】：指出潜在的 Bug、性能隐患、逻辑漏洞或不规范的地方。
3. 【审查建议】：给出具体的修改建议（如果没有大问题，请予以肯定）。
请保持输出格式清晰，语言精炼专业。"""

    print("🤖 正在呼叫 DeepSeek AI 引擎进行代码分析，请稍候...\n")

    try:
        # 调用大模型对话接口
        response = client.chat.completions.create(
            model="deepseek-chat", # 使用 DeepSeek 核心模型
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"以下是 PR 的代码变更内容：\n{diff_text}"}
            ],
            temperature=0.3 # 审查代码需要严谨，稍微调低随机性（0.0 ~ 1.0）
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"❌ 大模型接口调用失败: {e}"

# 本地测试模块
if __name__ == "__main__":
    # ⚠️ 请在这里填入你的真实 DeepSeek API Key 进行本地测试
    TEST_API_KEY = "your_api_key_here"
    
    # 这是一个伪造的 Diff 数据，模拟一个存在隐患的 Python 函数修改
    mock_diff = """
    @@ -1,4 +1,5 @@
    -def add_numbers(a, b):
    -    return a + b
    +def calculate_total(price, tax_rate):
    +    # 没做类型检查，如果传入字符串会报错
    +    return price + price * tax_rate
    """

    if TEST_API_KEY.startswith("sk-xxxx"):
        print("⚠️ 提示：请先在代码底部填入你的真实 DeepSeek API Key 再运行测试！")
    else:
        review_result = review_code(mock_diff, TEST_API_KEY)
        print("================ AI Review 结果 ================\n")
        print(review_result)
        print("\n=================================================")