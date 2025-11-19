from flask import Flask, render_template_string, request
import mysql.connector

app = Flask(__name__)


# change to your local settings
USER='root'
PASSWORD='123456'
HOST='localhost'
DATABASE='bigdata_project'

def search_papers(keyword):
    conn = mysql.connector.connect(user=USER, password=PASSWORD, host=HOST, database=DATABASE)
    cursor = conn.cursor()
    # 简单的模糊查询，模拟"内容推荐"
    sql = f"SELECT title, abstract FROM paper_content WHERE abstract LIKE '%{keyword}%' LIMIT 5"
    cursor.execute(sql)
    results = cursor.fetchall()
    conn.close()
    return results

html = """
<!DOCTYPE html>
<head><title>文献推荐引擎</title></head>
<body style="padding: 40px; font-family: sans-serif;">
    <h1>📚 大数据文献内容推荐系统</h1>
    <p>基于 Spark TF-IDF 文本分析技术</p>
    <form method="post">
        <input type="text" name="keyword" placeholder="输入兴趣关键词 (如: data, neural)" required>
        <button type="submit">分析并推荐</button>
    </form>
    <hr>
    {% if papers %}
    <h3>为您匹配到的相关文献：</h3>
    <ul>
        {% for p in papers %}
        <li style="margin-bottom: 20px; background: #f9f9f9; padding: 15px;">
            <b>{{ p[0] }}</b><br>
            <span style="color: gray; font-size: 12px;">{{ p[1][:200] }}...</span>
        </li>
        {% endfor %}
    </ul>
    {% endif %}
</body>
</html>
"""

@app.route('/', methods=['GET', 'POST'])
def home():
    papers = []
    if request.method == 'POST':
        kw = request.form.get('keyword')
        papers = search_papers(kw)
    return render_template_string(html, papers=papers)

if __name__ == '__main__':
    app.run(port=5000)