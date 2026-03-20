"""Publisher API routes for listing publisher records."""

from flask import jsonify, Response, Blueprint
from models import db, Publisher
from sqlalchemy.orm import Query


publishers_bp = Blueprint('publishers', __name__)


def get_publishers_base_query() -> Query:
	"""Return the base query used by publisher endpoints."""
	return db.session.query(Publisher)


@publishers_bp.route('/api/publishers', methods=['GET'])
def get_publishers() -> Response:
	"""Return all publishers with only id and name fields."""
	publishers = get_publishers_base_query().all()
	publishers_list = [{'id': publisher.id, 'name': publisher.name} for publisher in publishers]
	return jsonify(publishers_list)
