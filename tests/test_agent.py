import os
import unittest
from unittest.mock import patch

import agent


class AgentTests(unittest.TestCase):
    def test_unknown_provider_is_rejected(self):
        with self.assertRaises(agent.ProviderError):
            agent.generate("unknown", "hello")

    def test_openai_requires_api_key(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(agent.ProviderError):
                agent.chat_openai("hello")

    def test_anthropic_requires_api_key(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(agent.ProviderError):
                agent.chat_anthropic("hello")

    def test_openai_rejects_malformed_provider_response(self):
        with patch.dict(os.environ, {"OPENAI_API_KEY": "test"}):
            with patch.object(agent, "_post_json", return_value={"choices": []}):
                with self.assertRaises(agent.ProviderError):
                    agent.chat_openai("hello")

    def test_github_requires_token(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(agent.ProviderError):
                agent.chat_github("hello")

    def test_resilient_generation_falls_back_to_next_provider(self):
        with patch.dict(os.environ, {"OPENAI_API_KEY": "test", "ANTHROPIC_API_KEY": "test"}):
            with patch.object(agent, "PROVIDERS", {
                "openai": lambda message, model=None, history=None: (_ for _ in ()).throw(
                    agent.ProviderError("offline")
                ),
                "claude": lambda message, model=None, history=None: "fallback response",
            }):
                result = agent.generate_resilient("openai", "hello")
        self.assertEqual(result["provider"], "claude")
        self.assertEqual(result["response"], "fallback response")

    def test_smart_router_uses_openai_for_code(self):
        with patch.dict(os.environ, {"DEFAULT_PROVIDER": "openai"}, clear=False):
            self.assertEqual(agent.route_provider("Fix this Python API bug"), "openai")

    def test_smart_router_uses_claude_for_analysis(self):
        with patch.dict(os.environ, {"DEFAULT_PROVIDER": "openai"}, clear=False):
            self.assertEqual(agent.route_provider("Analyze the architecture and plan"), "claude")

    def test_smart_router_recognizes_arabic_code_requests(self):
        self.assertEqual(agent.route_provider("ساعدني في كود بايثون"), "openai")

    def test_smart_router_recognizes_arabic_analysis(self):
        self.assertEqual(agent.route_provider("حلل المعمارية وخطط"), "claude")


if __name__ == "__main__":
    unittest.main()
