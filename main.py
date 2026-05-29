import sys
from fetch_pr import get_pr_diff
from ai_reviewer import review_code

def main():
    print("=======================================")
    print("       🚀 欢迎使用 AI PR Review 助手      ")
    print("=======================================\n")

    # 1. 获取用户输入
    pr_url = input("👉 请输入需要审查的 GitHub PR 链接: ").strip()
    if not pr_url:
        print("❌ 错误：PR 链接不能为空！")
        sys.exit(1)
        
    api_key = input("👉 请输入你的 DeepSeek API Key: ").strip()
    if not api_key:
        print("❌ 错误：API Key 不能为空！")
        sys.exit(1)

    # 2. 抓取 PR 代码差异
    print("\n[1/2] 正在向 GitHub 请求代码变更数据...")
    diff_text = get_pr_diff(pr_url)
    
    if diff_text.startswith("❌"):
        print(diff_text)
        sys.exit(1)
        
    if not diff_text.strip():
        print("⚠️ 该 PR 没有实质性的代码更改。")
        sys.exit(0)

    # 3. 提交给 AI 进行审查
    print("[2/2] 获取成功！正在发送至 DeepSeek 引擎进行智能分析...")
    print("\n" + "-"*40)
    print("💡 AI 审查报告生成中，请稍候...\n")
    
    review_result = review_code(diff_text, api_key)
    
    # 4. 完美输出结果
    print(review_result)
    print("\n" + "-"*40)
    print("✅ 审查完毕，感谢使用！")

if __name__ == "__main__":
    main()