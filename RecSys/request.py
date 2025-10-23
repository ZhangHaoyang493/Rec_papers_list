

import requests
from bs4 import BeautifulSoup

response = requests.get("https://recsys.acm.org/recsys25/accepted-contributions/")
soup = BeautifulSoup(response.text, 'html.parser')

# 找到一个class=accordion fixed的<ul>
accordion = soup.find('ul', class_='accordion fixed')

# 对于每一个<li>，找到其中的一个</span>标签和<br />标签，这两个标签中间的文本就是这个论文的标题，在找到一个<div>块，这个块里面有一个<p>块，<p>中的文本就是论文的摘要，这两个东西帮我保存在一个字典里面，这个字典的key是论文题目，value是摘要。然后把这个字典保存到一个json文件里面，json文件每一个{}里面有两个key，一个是title，一个是abstract。
