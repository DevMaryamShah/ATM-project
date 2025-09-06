from flask import Flask, render_template, request, redirect, url_for, session#It generates the URL of a route by using the function name of that route
import sqlite3

app = Flask(__name__)
app.secret_key = "your_secret_key_here"  # required for session


#  Database Setup 
def init_db():
    conn = sqlite3.connect("atm.db")
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY AUTOINCREMENT,username TEXT NOT NULL ,password TEXT NOT NULL, balance REAL )")
    conn.commit()
    conn.close()

# Routes 
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        conn = sqlite3.connect("atm.db")
        c = conn.cursor()
        try:
            c.execute("INSERT INTO users(username,password,balance) VALUES(?,?,?)",
                      (username, password, 0.0))
            conn.commit()
            conn.close()
            return redirect(url_for("login"))
        except:
            conn.close()
            return "Username already exists!"
    return render_template("register.html")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        conn = sqlite3.connect("atm.db")
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = c.fetchone()
        conn.close()

        if user:
            session["user_id"] = user[0]
            session["username"] = user[1]
            return redirect(url_for("dashboard"))
        else:
            return "Invalid Information!"
    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect("atm.db")
    c = conn.cursor()
    c.execute("SELECT balance FROM users WHERE id=?", (session["user_id"],))
    balance = c.fetchone()[0]
    conn.close()
    return render_template("dashboard.html", username=session["username"], balance=balance)

@app.route("/deposit", methods=["POST"])
def deposit():
    amount = float(request.form.get("amount"))
    conn = sqlite3.connect("atm.db")
    c = conn.cursor()
    c.execute("UPDATE users SET balance = balance + ? WHERE id=?", (amount, session["user_id"]))
    conn.commit()
    conn.close()
    return redirect(url_for("dashboard"))

@app.route("/withdraw", methods=["POST"])
def withdraw():
    amount = float(request.form.get("amount"))
    conn = sqlite3.connect("atm.db")
    c = conn.cursor()
    c.execute("SELECT balance FROM users WHERE id=?", (session["user_id"],))
    balance = c.fetchone()[0]

    if amount <= balance:
        c.execute("UPDATE users SET balance = balance - ? WHERE id=?", (amount, session["user_id"]))
        conn.commit()
    conn.close()
    return redirect(url_for("dashboard"))

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# ---- Run App ----
if __name__ == "__main__":
    init_db()
    app.run(debug=True)
