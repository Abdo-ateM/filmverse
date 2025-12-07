# recommendation_controller.py
from flask import Blueprint, render_template
from models import Film

rec_bp = Blueprint("rec", __name__)


@rec_bp.route("/recommendations")
def recommendations():
    films = Film.top_rated(limit=10)
    return render_template("recommendations.html", films=films)
