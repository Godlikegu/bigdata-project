from pyspark.sql import SparkSession
from pyspark.ml.feature import Tokenizer, HashingTF, IDF
from pyspark.ml.linalg import Vectors
import pyspark.sql.functions as F
from mysql.connector import Error
import os

# change to your local settings
os.environ['JAVA_HOME'] = r'D:\software\\java'
USER='root'
PASSWORD='123456'
HOST='localhost'
DATABASE='bigdata_project'
#hyperparameters
NUM_PAPERS=100  # 为了演示，只处理前100篇论文，防止太慢


def create_and_connect(host, user, password, database_name):
    """创建数据库（如果不存在）并返回连接对象"""
    try:
        # 先创建数据库
        temp_conn = mysql.connector.connect(
            host=host,
            user=user,
            password=password
        )
        cursor = temp_conn.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {database_name}")
        print(f"✅ 数据库 {database_name} 已就绪")
        cursor.close()
        temp_conn.close()
        
        # 然后连接目标数据库
        conn = mysql.connector.connect(
            host=host,
            user=user,
            password=password,
            database=database_name
        )
        print(f"✅ 成功连接到数据库 {database_name}")
        return conn
        
    except Error as e:
        print(f"❌ 操作失败: {e}")
        return None



# 1. 启动 Spark
spark = SparkSession.builder \
    .appName("ContentBasedRec") \
    .master("local[*]") \
    .getOrCreate()

# 2. 读取刚才下载的真实数据
df = spark.read.csv("data/real_papers.csv", header=True, inferSchema=True)
# 过滤掉空数据
df = df.na.drop()

print("正在进行大数据文本处理...")

# 3. 文本处理流水线 (Pipeline)
# A. 分词：把长句子切成单词 (Abstract -> [words])
tokenizer = Tokenizer(inputCol="abstract", outputCol="words")
wordsData = tokenizer.transform(df)

# B. 计算词频 (TF): 统计每个词出现的次数
hashingTF = HashingTF(inputCol="words", outputCol="rawFeatures", numFeatures=1000)
featurizedData = hashingTF.transform(wordsData)

# C. 计算权重 (IDF): 如果一个词在所有文章都出现(如 "the", "is")，权重降低；由 Spark 自动计算
idf = IDF(inputCol="rawFeatures", outputCol="features")
idfModel = idf.fit(featurizedData)
rescaledData = idfModel.transform(featurizedData)

# 4. 只是为了演示，我们把计算好的“特征向量”存入数据库
# 真实场景会在这里计算相似度矩阵，但为了简化，我们把处理后的数据存起来
# 提取 title 和 features (转成字符串方便存储)
final_data = rescaledData.select("title", "abstract")

# 转成 Pandas 方便存 MySQL
pdf = final_data.limit(NUM_PAPERS).toPandas() 



####################
# 存入 MySQL 数据库
####################
import mysql.connector
conn = create_and_connect(HOST, USER, PASSWORD, DATABASE)
cursor = conn.cursor()

# 建表：存储论文及其摘要
cursor.execute("DROP TABLE IF EXISTS paper_content")
cursor.execute("CREATE TABLE paper_content (id INT AUTO_INCREMENT PRIMARY KEY, title TEXT, abstract TEXT)")

# 存入
data_to_insert = []
for index, row in pdf.iterrows():
    data_to_insert.append((row['title'], row['abstract']))

cursor.executemany("INSERT INTO paper_content (title, abstract) VALUES (%s, %s)", data_to_insert)
conn.commit()
conn.close()

print("文本特征提取完成，已存入数据库！")
spark.stop()