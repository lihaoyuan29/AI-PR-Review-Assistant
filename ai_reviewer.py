import os
from openai import OpenAI

def review_code_with_context(diff_text, full_files_text, api_key):
    """
    【升级版】：结合代码差异与全文件上下文进行更精准的评审
    """
    client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")

    # 升级提示词：指导 AI 如何利用上下文规避误报
    system_prompt = """你是一个顶尖的架构师和代码审查专家。
现在同时为你提供本次 PR 的【代码差异 (Diff)】以及这些涉及文件的【修改后完整代码 (Full Context)】。

请利用完整代码作为上下文背景，对照 Diff 中的修改行进行深度审查。
你的任务是：
1. 【变更总结】：概括本次修改的核心业务逻辑。
2. 【风险识别】：审查修改行是否会引发全局 Bug（例如：修改了某个函数签名是否导致同文件其他地方调用报错、是否产生死循环、空指针等）。请利用全文件上下文来核实，如果该风险在完整代码上下文中被妥善处理了，请勿误报。
3. 【审查建议】：给出精炼、可落地的修改意见。

请保持格式清晰，重点突出，切勿提出无关痛痒的排版建议。"""

    user_content = f"""
【1. 代码差异 (Diff)】：
{diff_text}

【2. 涉及文件的完整上下文 (Full Context)】：
{full_files_text}
"""

    print("🤖 正在呼叫 DeepSeek 深度审查引擎（结合全文件上下文），请稍候...\n")

    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content}
            ],
            temperature=0.2 # 进一步降低随机性，提升准确度
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"❌ 大模型接口调用失败: {e}"