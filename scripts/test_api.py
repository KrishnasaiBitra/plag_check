import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from backend.app import app,provider
from backend.checks import protected_changes

class APITests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
    def test_unavailable(self):
        with patch.object(provider,'available',return_value=False):
            self.assertEqual(self.client.post('/api/rewrite',json={'text':'Hello world.'}).status_code,503)
    def test_oversized(self):
        self.assertEqual(self.client.post('/api/rewrite',json={'text':'word '*151}).status_code,422)
    def test_empty(self):
        self.assertEqual(self.client.post('/api/rewrite',json={'text':'   '}).status_code,422)
    def test_tone(self):
        self.assertEqual(self.client.post('/api/rewrite',json={'text':'Hello','tone':'bad'}).status_code,422)
    def test_foreign_origin(self):
        self.assertEqual(self.client.post('/api/rewrite',json={'text':'Hello'},headers={'Origin':'https://example.com'}).status_code,403)
    def test_checks(self):
        self.assertTrue(protected_changes('About 15% said "yes" [2].','About 50% said "no" [3].'))
        self.assertFalse(protected_changes('About 15% said "yes" [2].','Roughly 15% said "yes" [2].'))

if __name__ == '__main__':
    unittest.main()
