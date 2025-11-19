import urllib.request
import xml.etree.ElementTree as ET
import csv
import time

NUM_PAPERS_TO_FETCH = 500  # 抓取论文数量
# ArXiv API 接口：搜索关键词 "Big Data" 和 "Machine Learning"，获取 500 篇
url = f'http://export.arxiv.org/api/query?search_query=all:big+data+OR+all:machine+learning&start=0&max_results={NUM_PAPERS_TO_FETCH}'

print("正在从 ArXiv 下载真实论文数据，请稍候...")
data = urllib.request.urlopen(url).read()

# 解析 XML 数据
root = ET.fromstring(data)
namespace = {'atom': 'http://www.w3.org/2005/Atom'}

papers = []
for entry in root.findall('atom:entry', namespace):
    title = entry.find('atom:title', namespace).text.replace('\n', ' ').strip()
    summary = entry.find('atom:summary', namespace).text.replace('\n', ' ').strip()
    # 只要标题和摘要
    papers.append([title, summary])

# 存入 CSV 文件 (这就是你的“大数据湖”)
with open('data/real_papers.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(['title', 'abstract']) # 表头
    writer.writerows(papers)

print(f"成功抓取 {len(papers)} 篇真实文献！已保存为 data/real_papers.csv")