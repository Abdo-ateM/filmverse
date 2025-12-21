from models import Film

def test_recommendations_page(client):
    r = client.get("/recommendations")
    assert r.status_code == 200
    text = r.get_data(as_text=True)
    assert "التوصيات" in text

def test_genre_filter(client, app):
    with app.app_context():
        genre = Film.query.first().genre
    r = client.get(f"/recommendations?genre={genre}")
    assert r.status_code == 200
