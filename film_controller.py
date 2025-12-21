# film_controller.py
from flask import Blueprint, render_template, request
from models import Film, Review

film_bp = Blueprint("film", __name__)

@film_bp.route("/about")
def about():
    return render_template("about.html")

@film_bp.route("/")
def home():
    featured = Film.get_featured()
    return render_template("home.html", films=featured)


@film_bp.route("/films")
def films():
    query = request.args.get("q", "").strip()
    genre = request.args.get("genre", "").strip()
    film_type = request.args.get("type", "").strip()

    films = Film.search(
        query=query if query else None,
        genre=genre if genre else None,
        film_type=film_type if film_type else None,
    )

    # For filters (dynamic from DB)
    genres = [g[0] for g in Film.query.with_entities(Film.genre).distinct().order_by(Film.genre.asc()).all()]
    types = [t[0] for t in Film.query.with_entities(Film.film_type).distinct().order_by(Film.film_type.asc()).all()]

    return render_template(
        "films.html",
        films=films,
        current_query=query,
        current_genre=genre,
        current_type=film_type,
        genres=genres,
        types=types,
    )


@film_bp.route("/films/<int:film_id>")
def film_detail(film_id):
    film = Film.query.get_or_404(film_id)
    reviews = Review.query.filter_by(film_id=film_id).order_by(
        Review.created_at.desc()
    ).all()
    return render_template("film_detail.html", film=film, reviews=reviews)
