# app/app.py 
import os 
import pymysql 
from flask import Flask, request, render_template_string 
  
app = Flask(__name__) 

DB = dict( 
    host=os.environ.get("DB_HOST", "db"),       # имя сервиса из compose! 
    user=os.environ.get("DB_USER", "app"), 
    password=os.environ.get("DB_PASSWORD", ""), 
    database=os.environ.get("DB_NAME", "tasks"), 
    port=int(os.environ.get("DB_PORT", "3306")), 

) 

def get_conn(): 
    return pymysql.connect(**DB, cursorclass=pymysql.cursors.DictCursor, autocommit=True)

def init_db(): 
    conn = get_conn() 
    with conn: 
        with conn.cursor() as cur: 
            cur.execute("""CREATE TABLE IF NOT EXISTS tasks ( 
                id INT AUTO_INCREMENT PRIMARY KEY, 
                title VARCHAR(255) NOT NULL,
                done TINYINT NOT NULL DEFAULT 0)""")  

PAGE = """<h1>Список задач</h1> 
<form method="post" action="/add"> 
  <input name="title" placeholder="Новая задача" required> 
  <button>Добавить</button> 
</form> 
<ul> 
{% for t in tasks %}
  <li>{{ "[v] " if t.done else "" }}{{ t.title }} <a href="/done/{{ t.id }}">[выполнено]</a> <a href="/delete/{{ t.id }}">[x]</a></li>
{% endfor %}
 
</ul>""" 

@app.route("/") 

def index(): 
    conn = get_conn() 
    with conn: 
        with conn.cursor() as cur: 
            cur.execute("SELECT id, title, done FROM tasks ORDER BY id") 
            tasks = cur.fetchall() 
    return render_template_string(PAGE, tasks=tasks) 

@app.route("/add", methods=["POST"]) 
def add(): 
    title = request.form.get("title", "").strip() 
    if title: 
        conn = get_conn() 
        with conn: 
            with conn.cursor() as cur: 
                cur.execute( 
                    "INSERT INTO tasks (title) VALUES (%s)", (title,)) 
    return "/"

@app.route("/done/<int:task_id>", methods=["GET"])
def done(task_id):
    conn = get_conn()
    with conn:
        with conn.cursor() as cur:
            cur.execute("UPDATE tasks SET done = 1 WHERE id = %s", (task_id,))
        conn.commit()
    return "/"


@app.route("/delete/<int:task_id>", methods=["GET"]) 
def delete(task_id): 
    conn = get_conn() 
    with conn: 
        with conn.cursor() as cur: 
            cur.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
    return "/" 

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=8000)