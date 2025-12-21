# review_controller.py
from flask import Blueprint, request, redirect, url_for, flash, session
from models import db, Review

review_bp = Blueprint("review", __name__)


@review_bp.route("/films/<int:film_id>/review", methods=["POST"])
def add_review(film_id):
    user_id = session.get("user_id")
    if not user_id:
        flash("You must be logged in to add a review.", "error")
        return redirect(url_for("auth.login"))

    rating_raw = request.form.get("rating")
    comment = request.form.get("comment", "").strip()

    if not comment:
        flash("Review text cannot be empty.", "error")
        return redirect(url_for("film.film_detail", film_id=film_id))

    try:
        rating = int(rating_raw)
    except (TypeError, ValueError):
        flash("Invalid rating value.", "error")
        return redirect(url_for("film.film_detail", film_id=film_id))

    if rating < 1 or rating > 5:
        flash("Rating must be between 1 and 5.", "error")
        return redirect(url_for("film.film_detail", film_id=film_id))

    # If the user already reviewed this film, update the existing review instead of creating duplicates
    existing = Review.query.filter_by(user_id=user_id, film_id=film_id).first()
    if existing:
        existing.rating = rating
        existing.comment = comment
        db.session.commit()
        Review.recalc_avg_rating(film_id)
        flash("Your review was updated.", "success")
        return redirect(url_for("film.film_detail", film_id=film_id))

    review = Review(user_id=user_id, film_id=film_id, rating=rating, comment=comment)
    db.session.add(review)
    db.session.commit()

    # Recalculate avg rating
    Review.recalc_avg_rating(film_id)

    flash("Review added successfully.", "success")
    return redirect(url_for("film.film_detail", film_id=film_id))
