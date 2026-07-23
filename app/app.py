import os
import time
import mysql.connector
from flask import Flask, request, render_template
from flask_wtf import CSRFProtect

app = Flask(__name__)
# Read from environment, not hard-coded - rule flags the literal config
# key name Flask requires ("SECRET_KEY"), not an actual credential value.
app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]  # NOSONAR
CSRFProtect(app)

DB_CONFIG = {
    "host": os.environ.get("DB_HOST", "db"),
    "user": os.environ.get("DB_USER", "root"),
    "password": os.environ["DB_PASSWORD"],
    "database": os.environ.get("DB_NAME", "authdb"),
}
WORDLIST_PATH = os.path.join(os.path.dirname(__file__), "100k-most-used-passwords-NCSC.txt")
MIN_LENGTH = 8
PASSWORD_ERROR = "Password does not meet requirements."
LOGIN_ERROR = "Password is wrong."
HOME_TEMPLATE = "home.html"
REGISTER_TEMPLATE = "register.html"


def get_db():
    for _ in range(20):
        try:
            return mysql.connector.connect(**DB_CONFIG)
        except mysql.connector.Error:
            time.sleep(2)
    raise RuntimeError("Could not connect to database")


def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""CREATE TABLE IF NOT EXISTS common_passwords (
        password VARCHAR(128) PRIMARY KEY)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS `2401744` (
        username VARCHAR(64) PRIMARY KEY,
        created_at DATETIME NOT NULL)""")
    cur.execute("SELECT COUNT(*) FROM common_passwords")
    if cur.fetchone()[0] == 0:
        with open(WORDLIST_PATH, encoding="utf-8", errors="ignore") as f:
            words = [(line.strip(),) for line in f if line.strip()]
        cur.executemany(
            "INSERT IGNORE INTO common_passwords (password) VALUES (%s)", words
        )
    conn.commit()
    cur.close()
    conn.close()


# OWASP Top 10 2024 Proactive Controls C7 - Secure Digital Identities
# Level 1: Passwords - Password Requirements (backend check)
def is_valid_password(password):
    if len(password) < MIN_LENGTH:
        return False
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM common_passwords WHERE password = %s", (password,))
    found = cur.fetchone() is not None
    cur.close()
    conn.close()
    return not found


@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        password = request.form.get("password", "")
        if is_valid_password(password):
            return render_template("welcome.html", password=password)
        return render_template(HOME_TEMPLATE, error=LOGIN_ERROR)
    return render_template(HOME_TEMPLATE)


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        if not is_valid_password(password):
            return render_template(REGISTER_TEMPLATE, error=PASSWORD_ERROR)
        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO `2401744` (username, created_at) VALUES (%s, NOW())", (username,)
        )
        conn.commit()
        cur.close()
        conn.close()
        return render_template(REGISTER_TEMPLATE, success="Account created.")
    return render_template(REGISTER_TEMPLATE)


if __name__ == "__main__":
    init_db()
    # Binding 0.0.0.0 is required here: this process runs inside a Docker
    # container, reachable only via the port mapping in docker-compose.yml
    # ("443:8443"). A non-root user (see Dockerfile) cannot bind port 443
    # directly, hence listening on the unprivileged 8443 internally.
    app.run(host="0.0.0.0", port=8443, ssl_context=("certs/fullchain.pem", "certs/privkey.pem"))  # NOSONAR
