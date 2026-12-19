import unittest
from intelligence import Request, Message, ProviderUnavailable
from openai_provider import OpenAIProvider

class AdapterTest(unittest.TestCase):
    def test_mapping(self):
        def fake(payload):
            self.assertEqual(payload["model"],"test-model")
            self.assertEqual(payload["instructions"],"test instruction")
            self.assertEqual(payload["input"],[{"role":"user","content":"hello"}])
            self.assertFalse(payload["store"])
            self.assertEqual(payload["max_output_tokens"],1000)
            return {"status":"completed","output":[{"type":"message","content":[{"type":"output_text","text":"hello"}]}],"usage":{"input_tokens":10,"output_tokens":2}}
        result = OpenAIProvider("fake-key",fake).generate(Request((Message("user","hello"),),"test-model","test instruction"))
        self.assertEqual(result.text,"hello")
        self.assertEqual(result.input_tokens,10)
        self.assertIsNone(result.cost_usd)
    def test_incomplete(self):
        with self.assertRaises(ProviderUnavailable):
            OpenAIProvider("fake",lambda p:{"status":"incomplete"}).generate(Request((Message("user","hello"),),"test-model"))
