import requests
from bs4 import BeautifulSoup

response = requests.get("https://kdd2025.kdd.org/research-track-papers-2/")
soup = BeautifulSoup(response.text, 'html.parser')

# 获取class='has-fixed-layout'的table
table = soup.find('table', class_='has-fixed-layout')

# 获取table中所有的tr行，有些tr行里面有strong标签，保留这些行，保存在一个列表中
paper_list = {}
for row in table.find_all('tr'):
    if row.find('strong'):
        # 获取strong标签内的文本
        strong_text = row.find('strong').text
        # 获取DOI: 后，<br/>标签前的链接
        doi_link = row.find(text=lambda x: x and 'DOI:' in x)
        if doi_link:
            doi_link = doi_link.split('DOI:')[1].split('<br/>')[0].strip()
        paper_list[strong_text] = doi_link

# 打印包含strong标签的行
for title, doi in paper_list.items():
    print(f"{title}\n{doi}\n")
