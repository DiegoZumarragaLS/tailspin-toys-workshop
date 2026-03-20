"""Unit tests for category API routes."""

import json
import unittest
from typing import Any

from flask import Flask, Response

from models import Category, db
from routes.categories import categories_bp


class TestCategoriesRoutes(unittest.TestCase):
    """Test suite for category route behavior."""

    TEST_DATA: dict[str, Any] = {
        "categories": [
            {"name": "Strategy", "description": "Category for strategy games"},
            {"name": "Card Game", "description": "Category for card games"},
        ]
    }

    CATEGORIES_API_PATH: str = "/api/categories"

    def setUp(self) -> None:
        """Set up a fresh in-memory app and seed category records."""
        self.app = Flask(__name__)
        self.app.config["TESTING"] = True
        self.app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
        self.app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

        self.app.register_blueprint(categories_bp)
        self.client = self.app.test_client()

        db.init_app(self.app)

        with self.app.app_context():
            db.create_all()
            self._seed_test_data()

    def tearDown(self) -> None:
        """Clean up the test database and close active connections."""
        with self.app.app_context():
            db.session.remove()
            db.drop_all()
            db.engine.dispose()

    def _seed_test_data(self) -> None:
        """Insert category fixtures required by route tests."""
        categories = [Category(**category_data) for category_data in self.TEST_DATA["categories"]]
        db.session.add_all(categories)
        db.session.commit()

    def _get_response_data(self, response: Response) -> Any:
        """Parse JSON payload from a Flask response object."""
        return json.loads(response.data)

    def test_get_categories_success(self) -> None:
        """Return all seeded categories with status 200."""
        response = self.client.get(self.CATEGORIES_API_PATH)
        data = self._get_response_data(response)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(data), len(self.TEST_DATA["categories"]))

        for index, category_data in enumerate(data):
            self.assertEqual(category_data["name"], self.TEST_DATA["categories"][index]["name"])
            self.assertIsInstance(category_data["id"], int)

    def test_get_categories_response_structure(self) -> None:
        """Ensure response records only include id and name fields."""
        response = self.client.get(self.CATEGORIES_API_PATH)
        data = self._get_response_data(response)

        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(data, list)
        self.assertGreater(len(data), 0)

        first_category = data[0]
        self.assertIn("id", first_category)
        self.assertIn("name", first_category)
        self.assertEqual(sorted(first_category.keys()), ["id", "name"])

    def test_get_categories_empty_database(self) -> None:
        """Return an empty list when there are no category records."""
        with self.app.app_context():
            db.session.query(Category).delete()
            db.session.commit()

        response = self.client.get(self.CATEGORIES_API_PATH)
        data = self._get_response_data(response)

        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(data, list)
        self.assertEqual(data, [])


if __name__ == "__main__":
    unittest.main()
