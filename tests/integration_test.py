"""Integration tests: web app + MySQL db working together."""
import requests

BASE_URL = "https://localhost"
requests.packages.urllib3.disable_warnings()  # self-signed cert


def post(path, data):
    return requests.post(f"{BASE_URL}{path}", data=data, verify=False, timeout=10)


def test_weak_password_rejected():
    r = post("/", {"username": "itest", "password": "abc"})
    assert "does not meet requirements" in r.text


def test_strong_password_accepted():
    r = post("/", {"username": "itest", "password": "Zq7wNpX3vKtR"})
    assert "Welcome" in r.text


def test_registration_logs_user():
    r = post("/register", {"username": "itest_user", "password": "Zq7wNpX3vKtR"})
    assert "Account created" in r.text
