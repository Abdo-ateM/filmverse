from models import User

def test_register_and_login(client):
    # register
    r = client.post("/register", data={
        "username": "u1",
        "email": "u1@test.com",
        "password": "pass123"
    }, follow_redirects=True)
    assert r.status_code == 200

    # login
    r = client.post("/login", data={
        "email": "u1@test.com",
        "password": "pass123"
    }, follow_redirects=True)
    assert r.status_code == 200
    assert "Welcome" in r.get_data(as_text=True) or "الرئيسية" in r.get_data(as_text=True)

def test_admin_seed_exists(client, app):
    with app.app_context():
        admin = User.query.filter_by(email="admin@filmverse.com").first()
        assert admin is not None
        assert admin.is_admin is True
