import unittest
from intelligence import Router, Request, Message, TestProvider, ProviderUnavailable

class Offline:
    id = "offline"
    capabilities = frozenset({"text"})
    def generate(self, request):
        raise ProviderUnavailable("offline")

class RouterTest(unittest.TestCase):
    def setUp(self):
        self.router = Router()
        self.router.register(TestProvider())
        self.router.register(Offline())
        self.request = Request((Message("user","hello"),),"test-v1")
    def test_primary(self):
        result = self.router.generate(self.request,"test")
        self.assertTrue(result.simulated)
        self.assertEqual(result.cost_usd,"0")
    def test_fallback(self):
        result = self.router.generate(self.request,"offline",(("test","backup-v1"),))
        self.assertEqual(result.model,"backup-v1")
    def test_no_implicit_fallback(self):
        with self.assertRaises(ProviderUnavailable):
            self.router.generate(self.request,"offline")
    def test_capability(self):
        with self.assertRaises(ProviderUnavailable):
            self.router.generate(Request(self.request.messages,"test-v1",capability="image"),"test")
    def test_duplicate(self):
        with self.assertRaises(ValueError):
            self.router.register(TestProvider())
