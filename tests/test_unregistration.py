import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.app import activities, app


class UnregistrationTests(unittest.TestCase):
    def setUp(self):
        self.activities_patch = patch.dict(
            activities,
            {"Art Club": {"participants": ["student@example.com", "other@example.com"]}},
            clear=True,
        )
        self.activities_patch.start()
        self.addCleanup(self.activities_patch.stop)
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def test_unregisters_only_the_requested_participant(self):
        response = self.client.delete(
            "/activities/Art%20Club/signup", params={"email": "student@example.com"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(activities["Art Club"]["participants"], ["other@example.com"])

    def test_rejects_missing_activity_or_participant(self):
        for activity, email in (
            ("Missing Club", "student@example.com"),
            ("Art Club", "missing@example.com"),
        ):
            with self.subTest(activity=activity, email=email):
                response = self.client.delete(
                    f"/activities/{activity}/signup", params={"email": email}
                )
                self.assertEqual(response.status_code, 404)
        self.assertEqual(
            activities["Art Club"]["participants"], ["student@example.com", "other@example.com"]
        )

    def test_removes_existing_duplicate_registrations(self):
        activities["Art Club"]["participants"].append("student@example.com")

        response = self.client.delete(
            "/activities/Art%20Club/signup", params={"email": "student@example.com"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(activities["Art Club"]["participants"], ["other@example.com"])


if __name__ == "__main__":
    unittest.main()
