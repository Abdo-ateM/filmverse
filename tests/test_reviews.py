from models import Film, Review, User, db

def _login(client, email, password):
    return client.post("/login", data={"email": email, "password": password}, follow_redirects=True)

def test_add_review_updates_avg_rating(client, app):
    # Create user
    client.post("/register", data={"username":"u2","email":"u2@test.com","password":"pass123"}, follow_redirects=True)
    _login(client, "u2@test.com", "pass123")

    with app.app_context():
        film = Film.query.first()
        film_id = film.id

    # add review
    r = client.post(f"/films/{film_id}/review", data={"rating":"5","comment":"Great!"}, follow_redirects=True)
    assert r.status_code == 200

    with app.app_context():
        film = Film.query.get(film_id)
        assert film.avg_rating == 5.0

def test_update_review_no_duplicates(client, app):
    client.post("/register", data={"username":"u3","email":"u3@test.com","password":"pass123"}, follow_redirects=True)
    _login(client, "u3@test.com", "pass123")

    with app.app_context():
        film_id = Film.query.first().id

    client.post(f"/films/{film_id}/review", data={"rating":"4","comment":"Nice"}, follow_redirects=True)
    client.post(f"/films/{film_id}/review", data={"rating":"2","comment":"Changed mind"}, follow_redirects=True)

    with app.app_context():
        count = Review.query.filter_by(film_id=film_id).count()
        # only 1 review from this user
        assert count == 1
        film = Film.query.get(film_id)
        assert film.avg_rating == 2.0
