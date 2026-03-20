"""Unit tests for publisher API routes."""

import json
import unittest
from typing import Any

from flask import Flask, Response

from models import Publisher, db
from routes.publishers import publishers_bp


class TestPublishersRoutes(unittest.TestCase):
    """Test suite for publisher route behavior."""

    TEST_DATA: dict[str, Any] = {
        "publishers": [
            {"name": "DevGames Inc", "description": "Publisher for dev games"},
            {"name": "Scrum Masters", "description": "Publisher for agile games"},
        ]
    }

    PUBLISHERS_API_PATH: str = "/api/publishers"

    def setUp(self) -> None:
        """Set up a fresh in-memory app and seed publisher records."""
        self.app = Flask(__name__)
        self.app.config["TESTING"] = True
        self.app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
        self.app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

        self.app.register_blueprint(publishers_bp)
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
        """Insert publisher fixtures required by route tests."""
        publishers = [Publisher(**publisher_data) for publisher_data in self.TEST_DATA["publishers"]]
        db.session.add_all(publishers)
        db.session.commit()

    def _get_response_data(self, response: Response) -> Any:
        """Parse JSON payload from a Flask response object."""
        return json.loads(response.data)

    def test_get_publishers_success(self) -> None:
        """Return all seeded publishers with status 200."""
        response = self.client.get(self.PUBLISHERS_API_PATH)
        data = self._get_response_data(response)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(data), len(self.TEST_DATA["publishers"]))

        for index, publisher_data in enumerate(data):
            self.assertEqual(publisher_data["name"], self.TEST_DATA["publishers"][index]["name"])
            self.assertIsInstance(publisher_data["id"], int)

    def test_get_publishers_response_structure(self) -> None:
        """Ensure response records only include id and name fields."""
        response = self.client.get(self.PUBLISHERS_API_PATH)
        data = self._get_response_data(response)

        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(data, list)
        self.assertGreater(len(data), 0)

        first_publisher = data[0]
        self.assertIn("id", first_publisher)
        self.assertIn("name", first_publisher)
        self.assertEqual(sorted(first_publisher.keys()), ["id", "name"])

    def test_get_publishers_empty_database(self) -> None:
        """Return an empty list when there are no publisher records."""
        with self.app.app_context():
            db.session.query(Publisher).delete()
            db.session.commit()

        response = self.client.get(self.PUBLISHERS_API_PATH)
        data = self._get_response_data(response)

        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(data, list)
        self.assertEqual(data, [])


if __name__ == "__main__":
    unittest.main()
