import unittest
import json
from typing import Dict, Any
from flask import Flask, Response
from models import Game, Publisher, Category, db
from routes.games import games_bp

class TestGamesRoutes(unittest.TestCase):
    # Test data as complete objects
    TEST_DATA: Dict[str, Any] = {
        "publishers": [
            {"name": "DevGames Inc"},
            {"name": "Scrum Masters"}
        ],
        "categories": [
            {"name": "Strategy"},
            {"name": "Card Game"}
        ],
        "games": [
            {
                "title": "Pipeline Panic",
                "description": "Build your DevOps pipeline before chaos ensues",
                "publisher_index": 0,
                "category_index": 0,
                "star_rating": 4.5
            },
            {
                "title": "Agile Adventures",
                "description": "Navigate your team through sprints and releases",
                "publisher_index": 1,
                "category_index": 1,
                "star_rating": 4.2
            }
        ]
    }
    
    # API paths
    GAMES_API_PATH: str = '/api/games'

    def setUp(self) -> None:
        """Set up test database and seed data"""
        # Create a fresh Flask app for testing
        self.app = Flask(__name__)
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
        
        # Register the games blueprint
        self.app.register_blueprint(games_bp)
        
        # Initialize the test client
        self.client = self.app.test_client()
        
        # Initialize in-memory database for testing
        db.init_app(self.app)
        
        # Create tables and seed data
        with self.app.app_context():
            db.create_all()
            self._seed_test_data()

    def tearDown(self) -> None:
        """Clean up test database and ensure proper connection closure"""
        with self.app.app_context():
            db.session.remove()
            db.drop_all()
            db.engine.dispose()

    def _seed_test_data(self) -> None:
        """Helper method to seed test data"""
        # Create test publishers
        publishers = [
            Publisher(**publisher_data) for publisher_data in self.TEST_DATA["publishers"]
        ]
        db.session.add_all(publishers)
        
        # Create test categories
        categories = [
            Category(**category_data) for category_data in self.TEST_DATA["categories"]
        ]
        db.session.add_all(categories)
        
        # Commit to get IDs
        db.session.commit()
        
        # Create test games
        games = []
        for game_data in self.TEST_DATA["games"]:
            game_dict = game_data.copy()
            publisher_index = game_dict.pop("publisher_index")
            category_index = game_dict.pop("category_index")
            
            games.append(Game(
                **game_dict,
                publisher=publishers[publisher_index],
                category=categories[category_index]
            ))
            
        db.session.add_all(games)
        db.session.commit()

    def _get_response_data(self, response: Response) -> Any:
        """Helper method to parse response data"""
        return json.loads(response.data)

    def _get_category_id(self, category_name: str) -> int:
        """Return category ID for a given category name."""
        with self.app.app_context():
            category_id = db.session.query(Category.id).filter(Category.name == category_name).scalar()
        assert category_id is not None
        return category_id

    def _get_publisher_id(self, publisher_name: str) -> int:
        """Return publisher ID for a given publisher name."""
        with self.app.app_context():
            publisher_id = db.session.query(Publisher.id).filter(Publisher.name == publisher_name).scalar()
        assert publisher_id is not None
        return publisher_id

    def test_get_games_success(self) -> None:
        """Test successful retrieval of multiple games"""
        # Act
        response = self.client.get(self.GAMES_API_PATH)
        data = self._get_response_data(response)
        
        # Assert
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(data), len(self.TEST_DATA["games"]))
        
        # Verify all games using loop instead of manual testing
        for i, game_data in enumerate(data):
            test_game = self.TEST_DATA["games"][i]
            test_publisher = self.TEST_DATA["publishers"][test_game["publisher_index"]]
            test_category = self.TEST_DATA["categories"][test_game["category_index"]]
            
            self.assertEqual(game_data['title'], test_game["title"])
            self.assertEqual(game_data['publisher']['name'], test_publisher["name"])
            self.assertEqual(game_data['category']['name'], test_category["name"])
            self.assertEqual(game_data['starRating'], test_game["star_rating"])

    def test_get_games_structure(self) -> None:
        """Test the response structure for games"""
        # Act
        response = self.client.get(self.GAMES_API_PATH)
        data = self._get_response_data(response)
        
        # Assert
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(data, list)
        self.assertEqual(len(data), len(self.TEST_DATA["games"]))
        
        required_fields = ['id', 'title', 'description', 'publisher', 'category', 'starRating']
        for field in required_fields:
            self.assertIn(field, data[0])

    def test_get_game_by_id_success(self) -> None:
        """Test successful retrieval of a single game by ID"""
        # Get the first game's ID from the list endpoint
        response = self.client.get(self.GAMES_API_PATH)
        games = self._get_response_data(response)
        game_id = games[0]['id']
        
        # Act
        response = self.client.get(f'{self.GAMES_API_PATH}/{game_id}')
        data = self._get_response_data(response)
        
        # Assert
        first_game = self.TEST_DATA["games"][0]
        first_publisher = self.TEST_DATA["publishers"][first_game["publisher_index"]]
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(data['title'], first_game["title"])
        self.assertEqual(data['publisher']['name'], first_publisher["name"])
        
    def test_get_game_by_id_not_found(self) -> None:
        """Test retrieval of a non-existent game by ID"""
        # Act
        response = self.client.get(f'{self.GAMES_API_PATH}/999')
        data = self._get_response_data(response)
        
        # Assert
        self.assertEqual(response.status_code, 404)
        self.assertEqual(data['error'], "Game not found")

    def test_get_games_empty_database(self) -> None:
        """Test retrieval of games when database is empty"""
        # Clear all games from the database
        with self.app.app_context():
            db.session.query(Game).delete()
            db.session.commit()
        
        # Act
        response = self.client.get(self.GAMES_API_PATH)
        data = self._get_response_data(response)
        
        # Assert
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(data, list)
        self.assertEqual(len(data), 0)

    def test_get_game_by_invalid_id_type(self) -> None:
        """Test retrieval of a game with invalid ID type"""
        # Act
        response = self.client.get(f'{self.GAMES_API_PATH}/invalid-id')
        
        # Assert
        # Flask should return 404 for routes that don't match the <int:id> pattern
        self.assertEqual(response.status_code, 404)

    def test_get_games_filter_by_category(self) -> None:
        """Test filtering games by category ID."""
        category_id = self._get_category_id("Strategy")
        response = self.client.get(f'{self.GAMES_API_PATH}?categoryId={category_id}')
        data = self._get_response_data(response)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["category"]["name"], "Strategy")

    def test_get_games_filter_by_publisher(self) -> None:
        """Test filtering games by publisher ID."""
        publisher_id = self._get_publisher_id("Scrum Masters")
        response = self.client.get(f'{self.GAMES_API_PATH}?publisherId={publisher_id}')
        data = self._get_response_data(response)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["publisher"]["name"], "Scrum Masters")

    def test_get_games_filter_combined(self) -> None:
        """Test combined category and publisher filters."""
        category_id = self._get_category_id("Strategy")
        publisher_id = self._get_publisher_id("DevGames Inc")
        response = self.client.get(
            f'{self.GAMES_API_PATH}?categoryId={category_id}&publisherId={publisher_id}'
        )
        data = self._get_response_data(response)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["category"]["name"], "Strategy")
        self.assertEqual(data[0]["publisher"]["name"], "DevGames Inc")

    def test_get_games_clear_filters_returns_all(self) -> None:
        """Test that no filters returns the full list after filtered request."""
        category_id = self._get_category_id("Strategy")
        filtered_response = self.client.get(f'{self.GAMES_API_PATH}?categoryId={category_id}')
        filtered_data = self._get_response_data(filtered_response)

        all_response = self.client.get(self.GAMES_API_PATH)
        all_data = self._get_response_data(all_response)

        self.assertEqual(filtered_response.status_code, 200)
        self.assertEqual(all_response.status_code, 200)
        self.assertLess(len(filtered_data), len(all_data))
        self.assertEqual(len(all_data), len(self.TEST_DATA["games"]))

    def test_get_games_filter_invalid_category_id(self) -> None:
        """Test invalid categoryId filter value returns 400."""
        response = self.client.get(f'{self.GAMES_API_PATH}?categoryId=invalid')
        data = self._get_response_data(response)

        self.assertEqual(response.status_code, 400)
        self.assertEqual(data["error"], "Invalid categoryId query parameter")

    def test_get_games_filter_invalid_publisher_id(self) -> None:
        """Test invalid publisherId filter value returns 400."""
        response = self.client.get(f'{self.GAMES_API_PATH}?publisherId=invalid')
        data = self._get_response_data(response)

        self.assertEqual(response.status_code, 400)
        self.assertEqual(data["error"], "Invalid publisherId query parameter")

if __name__ == '__main__':
    unittest.main()
