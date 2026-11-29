import os
from pathlib import Path

os.environ["FLASK_SECRET_KEY"] = "test-secret-key-for-local-testing-only"

from app import app, db


def client():
    app.config.update(TESTING=True, WTF_CSRF_ENABLED=True)
    return app.test_client()


def test_home_is_public():
    response = client().get("/")
    assert response.status_code == 200
    assert b"IND-04" in response.data


def test_protected_dashboard_requires_login():
    response = client().get("/dashboard", follow_redirects=False)
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_register_login_logout_flow():
    test_client = client()
    with test_client.session_transaction():
        pass

    register_page = test_client.get("/register")
    assert register_page.status_code == 200
    csrf = register_page.data.decode("utf-8").split('name="csrf_token" type="hidden" value="', 1)[1].split('"', 1)[0]

    response = test_client.post(
        "/register",
        data={
            "csrf_token": csrf,
            "email": "test@tup.edu.ph",
            "password": "testing123",
            "confirm_password": "testing123",
        },
        follow_redirects=False,
    )
    assert response.status_code == 302

    login_page = test_client.get("/login")
    csrf = login_page.data.decode("utf-8").split('name="csrf_token" type="hidden" value="', 1)[1].split('"', 1)[0]
    response = test_client.post(
        "/login",
        data={
            "csrf_token": csrf,
            "email": "test@tup.edu.ph",
            "password": "testing123",
        },
        follow_redirects=False,
    )
    assert response.status_code == 302
    assert "/dashboard" in response.headers["Location"]

    logout_page = test_client.get("/dashboard")
    assert logout_page.status_code == 200


def test_logout_is_post_only():
    test_client = client()
    assert test_client.get("/logout").status_code == 405
