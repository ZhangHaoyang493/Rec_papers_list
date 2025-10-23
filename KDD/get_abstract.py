import requests
import time
import re

def clean_abstract(text):
    """清理摘要中的 HTML 标签或多余空格"""
    if not text:
        return ""
    # 移除 HTML 标签
    text = re.sub(r'<[^>]+>', '', text)
    # 合并多个空格
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def search_paper_by_title(title, max_retries=3):
    """
    通过论文标题搜索摘要，优先使用 Semantic Scholar，其次 OpenAlex
    """
    print(f"🔍 正在搜索论文: '{title}'")

    # ====== 1. 尝试 Semantic Scholar ======
    try:
        print("  → 查询 Semantic Scholar...")
        ss_url = "https://api.semanticscholar.org/graph/v1/paper/search"
        params = {
            "query": title,
            "limit": 1,
            "fields": "title,abstract,doi,url,authors"
        }
        headers = {"User-Agent": "PaperAbstractFetcher (academic use)"}
        
        response = requests.get(ss_url, params=params, headers=headers, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if data.get("data"):
                paper = data["data"][0]
                abstract = clean_abstract(paper.get("abstract"))
                if abstract and len(abstract) > 50:  # 确保不是空或太短
                    return {
                        "source": "Semantic Scholar",
                        "title": paper.get("title", ""),
                        "doi": paper.get("doi", ""),
                        "abstract": abstract
                    }
    except Exception as e:
        print(f"    Semantic Scholar 查询失败: {e}")

    time.sleep(0.5)  # 避免请求过快

    # ====== 2. 尝试 OpenAlex ======
    try:
        print("  → 查询 OpenAlex...")
        # OpenAlex 支持按标题搜索
        oa_url = "https://api.openalex.org/works"
        params = {
            "search": title,
            "per-page": 1
        }
        response = requests.get(oa_url, params=params, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if data.get("results"):
                paper = data["results"][0]
                # OpenAlex 的摘要是 inverted index，需还原
                inv_abstract = paper.get("abstract_inverted_index")
                if inv_abstract:
                    max_pos = max(max(positions) for positions in inv_abstract.values())
                    words = [''] * (max_pos + 1)
                    for word, positions in inv_abstract.items():
                        for pos in positions:
                            words[pos] = word
                    abstract = clean_abstract(' '.join(words))
                    if len(abstract) > 50:
                        return {
                            "source": "OpenAlex",
                            "title": paper.get("title", ""),
                            "doi": paper.get("doi", "").replace("https://doi.org/", "") if paper.get("doi") else "",
                            "abstract": abstract
                        }
                else:
                    # 有些记录直接有 abstract（较新数据）
                    abstract = clean_abstract(paper.get("abstract", ""))
                    if abstract and len(abstract) > 50:
                        return {
                            "source": "OpenAlex",
                            "title": paper.get("title", ""),
                            "doi": paper.get("doi", "").replace("https://doi.org/", "") if paper.get("doi") else "",
                            "abstract": abstract
                        }
    except Exception as e:
        print(f"    OpenAlex 查询失败: {e}")

    return None

def get_abstract(title):
    # if not title:
    #     print("❌ 题目不能为空")
    #     return

    result = search_paper_by_title(title)
    return result
    # print("\n" + "="*60)
    # if result:
    #     print(f"✅ 找到摘要（来源: {result['source']}）")
    #     print(f"📄 标题: {result['title']}")
    #     print(f"🔗 DOI: {result['doi'] or 'N/A'}")
    #     print(f"\n📝 摘要:\n{result['abstract']}")
    # else:
    #     print("❌ 未找到公开可用的摘要。可能原因：")
    #     print("   - 论文未被 Semantic Scholar / OpenAlex 收录")
    #     print("   - 摘要未公开（如 ACM/IEEE 付费墙论文）")
    #     print("   - 标题输入不准确，请尝试更精确的标题")
from tqdm import tqdm
import json
if __name__ == "__main__":
    dic = {}
    with open('./KDD2025_papers.txt', 'r', encoding='utf-8') as f:
        contents = f.readlines()
    for line in tqdm(contents):
        if line.strip() == '':
            continue
        if line.strip().startswith('https://doi.org/'):
            continue
        title = line.strip()
        result = get_abstract(title)
        dic[title] = result
        with open('./KDD2025_abstracts.json', 'w', encoding='utf-8') as f:
            json.dump(dic, f, ensure_ascii=False, indent=4)
    
    

