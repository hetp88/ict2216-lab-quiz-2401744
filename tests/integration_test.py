"""Integration tests: web app + MySQL db working together."""
import re
import uuid
import requests

BASE_URL = "https://localhost"
requests.packages.urllib3.disable_warnings()  # self-signed cert

session = requests.Session()


def get_csrf_token(path):
    r = session.get(f"{BASE_URL}{path}", verify=False, timeout=10)
    match = re.search(r'name="csrf_token" value="([^"]+)"', r.text)
    return match.group(1)


def post(path, data):
    data = {**data, "csrf_token": get_csrf_token(path)}
    headers = {"Referer": f"{BASE_URL}{path}"}
    return session.post(f"{BASE_URL}{path}", data=data, headers=headers, verify=False, timeout=10)


def test_weak_password_rejected():
    r = post("/", {"username": "itest", "password": "abc"})
    assert "does not meet requirements" in r.text


def test_strong_password_accepted():
    r = post("/", {"username": "itest", "password": "Zq7wNpX3vKtR"})
    assert "Welcome" in r.text


def test_registration_logs_user():
    unique_username = f"itest_user_{uuid.uuid4().hex[:8]}"
    r = post("/register", {"username": unique_username, "password": "Zq7wNpX3vKtR"})
    assert "Account created" in r.text
