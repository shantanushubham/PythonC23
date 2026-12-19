from rest_framework.test import APITestCase


class HealthAndMiddlewareTests(APITestCase):
    def test_health_check_is_public(self):
        response = self.client.get("/api/health-check/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, {"status": "ok"})

    def test_middleware_adds_header(self):
        response = self.client.get("/api/health-check/")
        self.assertEqual(response["MyHeader"], "Shantanu")

    def test_copy_requests_are_blocked(self):
        response = self.client.generic("COPY", "/api/health-check/")
        self.assertEqual(response.status_code, 405)
        self.assertEqual(response.content, b"Not allowed")
