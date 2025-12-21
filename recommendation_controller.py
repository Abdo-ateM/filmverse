# recommendation_controller.py
from flask import Blueprint, render_template, request, session
from models import Film
from recommendation_service import RecommendationService

rec_bp = Blueprint("rec", __name__)


@rec_bp.route("/recommendations")
def recommendations():
    # Optional: filter by genre from query param
    selected_genre = request.args.get("genre", "").strip() or None

    top_rated = RecommendationService.top_rated(limit=10)

    # For genre dropdown (dynamic from DB)
    genres = [g[0] for g in Film.query.with_entities(Film.genre).distinct().order_by(Film.genre.asc()).all()]

    by_genre = RecommendationService.by_genre(selected_genre, limit=12) if selected_genre else []

    # Personalized (only when logged in)
    user_id = session.get("user_id")
    personal_genre = None
    personalized = []
    if user_id:
        personal_genre, personalized = RecommendationService.personalized_for_user(user_id, limit=12)

    return render_template(
        "recommendations.html",
        top_rated=top_rated,
        genres=genres,
        selected_genre=selected_genre,
        by_genre=by_genre,
        personal_genre=personal_genre,
        personalized=personalized,
    )
