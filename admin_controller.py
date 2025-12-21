# admin_controller.py
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models import db, User, Film

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def admin_required():
    user_id = session.get("user_id")
    if not user_id:
        return False
    user = User.query.get(user_id)
    return bool(user and user.is_admin)


@admin_bp.before_request
def _check_admin():
    # Protect all /admin routes
    if not admin_required():
        flash("Admin access required.", "error")
        return redirect(url_for("auth.login"))


@admin_bp.route("/")
def dashboard():
    films_count = Film.query.count()
    return render_template("admin_dashboard.html", films_count=films_count)


@admin_bp.route("/films")
def films():
    films = Film.query.order_by(Film.created_at.desc()).all()
    return render_template("admin_films.html", films=films)


@admin_bp.route("/films/add", methods=["POST"])
def add_film():
    title = request.form.get("title", "").strip()
    genre = request.form.get("genre", "").strip()
    film_type = request.form.get("film_type", "").strip()
    release_year = request.form.get("release_year", "").strip()
    description = request.form.get("description", "").strip()
    poster_url = request.form.get("poster_url", "").strip()
    director = request.form.get("director", "").strip()
    writer = request.form.get("writer", "").strip()
    cast = request.form.get("cast", "").strip()

    if not title or not genre or not film_type:
        flash("Title, genre and type are required.", "error")
        return redirect(url_for("admin.films"))

    year_val = None
    if release_year:
        try:
            year_val = int(release_year)
        except ValueError:
            flash("Release year must be a number.", "error")
            return redirect(url_for("admin.films"))

    film = Film(
        title=title,
        genre=genre,
        film_type=film_type,
        release_year=year_val,
        description=description or None,
        poster_url=poster_url or None,
        director=director or None,
        writer=writer or None,
        cast=cast or None,
        avg_rating=0.0,
    )
    db.session.add(film)
    db.session.commit()

    flash("Film added successfully.", "success")
    return redirect(url_for("admin.films"))


@admin_bp.route("/films/<int:film_id>/delete", methods=["POST"])
def delete_film(film_id):
    film = Film.query.get_or_404(film_id)
    db.session.delete(film)
    db.session.commit()
    flash("Film deleted.", "info")
    return redirect(url_for("admin.films"))
