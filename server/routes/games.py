from flask import jsonify, Response, Blueprint, request
from models import db, Game, Publisher, Category
from sqlalchemy.orm import Query

# Create a Blueprint for games routes
games_bp = Blueprint('games', __name__)

def get_games_base_query() -> Query:
    return db.session.query(Game).join(
        Publisher, 
        Game.publisher_id == Publisher.id, 
        isouter=True
    ).join(
        Category, 
        Game.category_id == Category.id, 
        isouter=True
    )

@games_bp.route('/api/games', methods=['GET'])
def get_games() -> tuple[Response, int] | Response:
    category_filter = request.args.get('categoryId')
    publisher_filter = request.args.get('publisherId')

    if category_filter and not category_filter.isdigit():
        return jsonify({"error": "Invalid categoryId query parameter"}), 400

    if publisher_filter and not publisher_filter.isdigit():
        return jsonify({"error": "Invalid publisherId query parameter"}), 400

    games_query = get_games_base_query()

    if category_filter:
        games_query = games_query.filter(Game.category_id == int(category_filter))

    if publisher_filter:
        games_query = games_query.filter(Game.publisher_id == int(publisher_filter))

    games = games_query.all()
    
    # Convert the results using the model's to_dict method
    games_list = [game.to_dict() for game in games]
    
    return jsonify(games_list)

@games_bp.route('/api/games/<int:id>', methods=['GET'])
def get_game(id: int) -> tuple[Response, int] | Response:
    # Use the base query and add filter for specific game
    game_query = get_games_base_query().filter(Game.id == id).first()
    
    # Return 404 if game not found
    if not game_query: 
        return jsonify({"error": "Game not found"}), 404
    
    # Convert the result using the model's to_dict method
    game = game_query.to_dict()
    
    return jsonify(game)
