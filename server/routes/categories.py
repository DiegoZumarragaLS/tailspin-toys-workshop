"""Category API routes for listing category records."""

from flask import jsonify, Response, Blueprint
from models import db, Category
from sqlalchemy.orm import Query


categories_bp = Blueprint('categories', __name__)


def get_categories_base_query() -> Query:
    """Return the base query used by category endpoints."""
    return db.session.query(Category)


@categories_bp.route('/api/categories', methods=['GET'])
def get_categories() -> Response:
    """Return all categories with only id and name fields."""
    categories = get_categories_base_query().all()
    categories_list = [{'id': category.id, 'name': category.name} for category in categories]
    return jsonify(categories_list)
