import requests
import re

def parse_pr_url(pr_url):
    """提取 URL 中的作者、仓库名和 PR 编号"""
    match = re.search(r'github\.com/([^/]+)/([^/]+)/pull/(\d+)', pr_url)
    if not match:
        return None
    return match.group(1), match.group(2), match.group(3)

def get_pr_diff(pr_url):
    """获取 PR 的代码差异 (Diff)"""
    parsed = parse_pr_url(pr_url)
    if not parsed:
        return "❌ 错误: 无法解析 GitHub PR 链接。"
    owner, repo, pr_number = parsed
    
    api_url = f"https://api.github.com/repos/{owner}/{repo}/pulls/{pr_number}"
    headers = {"Accept": "application/vnd.github.v3.diff"}
    
    try:
        response = requests.get(api_url, headers=headers)
        if response.status_code == 200:
            return response.text
        return f"❌ 获取 Diff 失败。状态码: {response.status_code}"
    except Exception as e:
        return f"❌ 网络异常: {e}"

def get_pr_full_files(pr_url):
    """
    【Level 1 优化】：获取该 PR 中所有被修改文件的完整上下文内容
    """
    parsed = parse_pr_url(pr_url)
    if not parsed:
        return "❌ 错误: 无法解析 GitHub PR 链接。"
    owner, repo, pr_number = parsed
    
    # 1. 调用获取 PR 文件列表的 API
    files_api_url = f"https://api.github.com/repos/{owner}/{repo}/pulls/{pr_number}/files"
    
    try:
        response = requests.get(files_api_url)
        if response.status_code != 200:
            return f"❌ 获取文件列表失败。状态码: {response.status_code}"
            
        files_data = response.json()
        full_context_text = ""
        
        # 2. 遍历所有发生变更的文件（为防大项目 Token 撑爆，这里限制最多读取前 3 个文件）
        for file_info in files_data[:3]:
            filename = file_info.get("filename")
            status = file_info.get("status") # added, modified, renamed 等
            raw_url = file_info.get("raw_url") # 该文件在当前 PR 分支的完整代码下载链接
            
            # 如果文件被删除，无需读取完整内容
            if status == "removed" or not raw_url:
                continue
                
            # 3. 请求该文件的原始完整文本
            file_response = requests.get(raw_url)
            if file_response.status_code == 200:
                full_context_text += f"\n\n==== 📄 完整文件内容: {filename} (状态: {status}) ====\n"
                full_context_text += file_response.text
                
        return full_context_text
        
    except Exception as e:
        return f"❌ 获取完整文件上下文发生异常: {e}"

if __name__ == "__main__":
    # 本地测试
    test_url = "https://github.com/microsoft/vscode/pull/129284"
    print("测试获取完整文件上下文...")
    print(get_pr_full_files(test_url)[:1000]) # 先打印前 1000 个字符看效果