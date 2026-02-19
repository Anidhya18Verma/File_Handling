from flask import Flask, render_template, request, redirect, session

app = Flask(__name__)
app.secret_key = "myverystrongsecretkey12345"
app.config['SESSION_TYPE'] = 'filesystem'

# ---------- ENCRYPTION ----------
def encrypt(text):
    result = ""
    for ch in text:
        result += chr(ord(ch) + 3)
    return result

def decrypt(text):
    result = ""
    for ch in text:
        result += chr(ord(ch) - 3)
    return result


# ---------- HOME PAGE ----------
@app.route("/")
def home():
    return render_template("index.html")


# ---------- REGISTER ----------
@app.route("/register", methods=["POST"])
def register():
    username = request.form["username"]
    password = encrypt(request.form["password"])

    # check duplicate
    with open("users.txt", "r") as f:
        for line in f:
            u, p = line.strip().split(",")
            if u == username:
                return "Username already exists! Go back."

    with open("users.txt", "a") as f:
        f.write(username + "," + password + "\n")

    return redirect("/login")


# ---------- LOGIN PAGE ----------
@app.route("/login")
def login_page():
    return render_template("login.html")


# ---------- LOGIN CHECK ----------
@app.route("/logincheck", methods=["POST"])
def logincheck():
    username = request.form["username"]
    password = encrypt(request.form["password"])

    with open("users.txt", "r") as f:
        for line in f:
            u, p = line.strip().split(",")
            if u == username and p == password:
                session["user"] = username
                return redirect("/dashboard")

    return "Invalid login"


# ---------- DASHBOARD ----------
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/login")

    notes = []
    with open("notes.txt", "r") as f:
        for line in f:
            u, note = line.strip().split(":")
            if u == session["user"]:
                notes.append(decrypt(note))

    return render_template("dashboard.html", notes=notes)


# ---------- ADD NOTE ----------
@app.route("/addnote", methods=["POST"])
def addnote():
    if "user" not in session:
        return redirect("/login")

    note = encrypt(request.form["note"])

    with open("notes.txt", "a") as f:
        f.write(session["user"] + ":" + note + "\n")

    return redirect("/dashboard")


# ---------- LOGOUT ----------
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/")


# ---------- RUN ----------
if __name__ == "__main__":
    app.run(debug=True)
