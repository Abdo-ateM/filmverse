def test_admin_requires_login(client):
    r = client.get("/admin/", follow_redirects=True)
    assert r.status_code == 200
    # should land on login page
    assert "login" in r.request.path or "تسجيل" in r.get_data(as_text=True)

def test_admin_access_with_seeded_admin(client):
    # login as seeded admin
    client.post("/login", data={"email":"admin@filmverse.com","password":"admin123"}, follow_redirects=True)
    r = client.get("/admin/", follow_redirects=True)
    assert r.status_code == 200
    assert "لوحة الإدارة" in r.get_data(as_text=True)
