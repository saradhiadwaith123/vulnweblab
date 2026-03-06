from flask import Flask,request,render_template,redirect,make_response
import sqlite3
import os
import requests

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


def db():
    return sqlite3.connect("database.db")


# -------------------------
# HOME
# -------------------------

@app.route("/")
def home():
    return render_template("login.html")


# -------------------------
# 1. SQL Injection
# -------------------------

@app.route("/login",methods=["POST"])
def login():

    username=request.form["username"]
    password=request.form["password"]

    conn=db()
    cur=conn.cursor()

    query=f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
    user=cur.execute(query).fetchone()

    if user:

        resp=make_response(redirect(f"/dashboard?id={user[0]}"))

        # 11. Insecure Cookie
        resp.set_cookie("role","user")

        return resp

    return "Login Failed"


# -------------------------
# 7. IDOR
# -------------------------

@app.route("/dashboard")
def dashboard():

    uid=request.args.get("id")

    conn=db()
    cur=conn.cursor()

    user=cur.execute(f"SELECT * FROM users WHERE id={uid}").fetchone()

    return render_template("dashboard.html",user=user)


# -------------------------
# 2. Reflected XSS
# -------------------------

@app.route("/search")
def search():

    q=request.args.get("q")

    return f"Results for {q}"


# -------------------------
# 3. Stored XSS
# -------------------------

@app.route("/comment",methods=["GET","POST"])
def comment():

    conn=db()
    cur=conn.cursor()

    if request.method=="POST":

        c=request.form["comment"]

        cur.execute(f"INSERT INTO comments(comment) VALUES('{c}')")
        conn.commit()

    comments=cur.execute("SELECT comment FROM comments").fetchall()

    return render_template("comments.html",comments=comments)


# -------------------------
# 4. Command Injection
# -------------------------

@app.route("/ping")
def ping():

    host=request.args.get("host")

    result=os.popen("ping -c 1 "+host).read()

    return "<pre>"+result+"</pre>"


# -------------------------
# 5. File Upload
# -------------------------

@app.route("/upload",methods=["GET","POST"])
def upload():

    if request.method=="POST":

        f=request.files["file"]

        path=os.path.join(app.config["UPLOAD_FOLDER"],f.filename)

        f.save(path)

        return "File uploaded to /uploads/"+f.filename

    return render_template("upload.html")


# -------------------------
# 6. LFI
# -------------------------

@app.route("/page")
def page():

    name=request.args.get("file")

    with open(name,"r") as f:

        data=f.read()

    return "<pre>"+data+"</pre>"


# -------------------------
# 9. Open Redirect
# -------------------------

@app.route("/redirect")
def redir():

    url=request.args.get("url")

    return redirect(url)


# -------------------------
# 10. SSRF
# -------------------------

@app.route("/fetch")
def fetch():

    url=request.args.get("url")

    r=requests.get(url)

    return r.text


# -------------------------
# 12. Sensitive Data Exposure
# -------------------------

@app.route("/backup")
def backup():

    return open("database.db","rb").read()


app.run(host="0.0.0.0",port=5000)


@app.route("/register", methods=["GET","POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = db()
        cur = conn.cursor()

        cur.execute(f"INSERT INTO users(username,password) VALUES('{username}','{password}')")
        conn.commit()

        return "User created"

    return '''
    <form method="POST">
    username <input name="username"><br>
    password <input name="password"><br>
    <button>Create</button>
    </form>
    '''
