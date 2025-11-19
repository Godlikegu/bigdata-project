

# bigdata-project

## 第零步：安装环境

### 软件

1. **Java (JDK 8)**: Spark 运行依赖 Java。
   - *下载*：去 Oracle 官网或 Adoptium 下载 JDK 8。
   - *验证*：命令行输入 `java -version` 有反应即可。
2. **Python (3.8 或以上)**。
3. **MySQL**: 安装一个本地的 MySQL 数据库。

### python 环境

```
conda create -n bigdata python=3.8
conda activate bigdata
pip install pyspark pandas flask mysql-connector-python
```

- `pyspark`: 大数据计算核心。
- `pandas`: 处理小规模数据。
- `flask`: 做网页给别人看。
- `mysql-connector`: 连接数据库。

------



## 第一步：获取真实数据（爬虫/API）

我们直接用 Python 调用 **ArXiv API**（全球最大的论文库，免费公开）。我们抓取几百篇关于 "Big Data" 和 "AI" 的真实论文摘要。

```
python fetch_arxiv.py
```

运行完之后会得到data/real_papers.csv, 如果没有data文件夹手动创建一个

### 第二步：大数据计算+数据库保存（核心技术）

我们要使用 Spark 的 **TF-IDF**（词频-逆文档频率）算法。简单说，就是把文章变成一串数字向量，然后计算它们的相似度。这里需要调整下列参数：

```python
# change to your local settings
os.environ['JAVA_HOME'] = r'D:\software\\java'
USER='root'
PASSWORD='123456'
HOST='localhost'
DATABASE='bigdata_project'
#hyperparameters
NUM_PAPERS=100  # 为了演示，只处理前100篇论文，防止太慢
```

然后运行：

```
python spark_content.py
```

## 第三步：数据可视化（Web展示）

调整下列参数同上

```py
# change to your local settings
USER='root'
PASSWORD='123456'
HOST='localhost'
DATABASE='bigdata_project'
```
然后运行：
```
python visualize.py
```





