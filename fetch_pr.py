import requests
import re

def get_pr_diff(pr_url):
    """
    通过 GitHub 公开 API 获取 PR 的代码变更 (Diff)
    """
    print(f"正在分析 PR 链接: {pr_url}")
    
    # 1. 使用正则表达式从 URL 中提取作者、仓库名和 PR 编号
    # 例如：https://github.com/microsoft/vscode/pull/123456
    match = re.search(r'github\.com/([^/]+)/([^/]+)/pull/(\d+)', pr_url)
    if not match:
        return "❌ 错误: 无法解析 GitHub PR 链接，请检查格式。"
    
    owner = match.group(1)
    repo = match.group(2)
    pr_number = match.group(3)
    
    # 2. 拼接 GitHub 官方 API 地址
    api_url = f"https://api.github.com/repos/{owner}/{repo}/pulls/{pr_number}"
    
    # 3. 这里的 Header 是关键！告诉 GitHub 我们需要的是 Diff 格式（代码差异），而不是 JSON
    headers = {
        "Accept": "application/vnd.github.v3.diff"
    }
    
    try:
        # 发送 GET 请求
        response = requests.get(api_url, headers=headers)
        
        # 检查请求是否成功 (状态码 200)
        if response.status_code == 200:
            print("✅ 成功获取 PR 代码变更！\n")
            return response.text
        else:
            return f"❌ 获取失败。状态码: {response.status_code}, 信息: {response.text}"
            
    except Exception as e:
        return f"❌ 网络请求发生异常: {e}"

# 测试代码
if __name__ == "__main__":
    # 我们用微软 VS Code 开源仓库的一个真实 PR 来做测试
    test_url = "https://github.com/microsoft/vscode/pull/129284"
    
    # 调用函数并打印结果
    diff_result = get_pr_diff(test_url)
    print(diff_result)