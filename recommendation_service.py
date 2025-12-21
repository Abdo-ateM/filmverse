# recommendation_service.py
from __future__ import annotations

from typing import List, Optional, Tuple
from sqlalchemy import func, desc
from models import db, Film, Review


class RecommendationService:
    """
    Simple recommendation logic (no ML) to satisfy FilmVerse requirements:
    - Top rated films overall
    - Films by selected genre
    - Personalized list for a logged-in user (based on their most-reviewed genre)
    """

    @staticmethod
    def top_rated(limit: int = 10) -> List[Film]:
        return Film.query.order_by(desc(Film.avg_rating), Film.title.asc()).limit(limit).all()

    @staticmethod
    def by_genre(genre: str, limit: int = 12) -> List[Film]:
        return (
            Film.query.filter(Film.genre == genre)
            .order_by(desc(Film.avg_rating), Film.title.asc())
            .limit(limit)
            .all()
        )

    @staticmethod
    def user_top_genre(user_id: int) -> Optional[str]:
        # Most frequent genre in the user's reviews
        row = (
            db.session.query(Film.genre, func.count(Review.id).label("cnt"))
            .join(Review, Review.film_id == Film.id)
            .filter(Review.user_id == user_id)
            .group_by(Film.genre)
            .order_by(desc("cnt"))
            .first()
        )
        return row[0] if row else None

    @staticmethod
    def personalized_for_user(user_id: int, limit: int = 12) -> Tuple[Optional[str], List[Film]]:
        genre = RecommendationService.user_top_genre(user_id)
        if not genre:
            return None, []

        reviewed_film_ids = [r.film_id for r in Review.query.filter_by(user_id=user_id).all()]

        films = (
            Film.query.filter(Film.genre == genre, ~Film.id.in_(reviewed_film_ids))
            .order_by(desc(Film.avg_rating), Film.title.asc())
            .limit(limit)
            .all()
        )
        return genre, films
