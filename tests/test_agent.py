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

    def test_agent_plan_accepts_only_known_tool_names(self):
        valid = agent.parse_agent_plan(
            '{"tool_calls":["github_status"],"answer":""}'
        )
        self.assertEqual(valid["tool_calls"], ["github_status"])
        self.assertIsNone(
            agent.parse_agent_plan(
                '{"tool_calls":["run_shell"],"answer":""}'
            )
        )

    def test_agent_plan_rejects_arguments_duplicates_and_too_many_tools(self):
        self.assertIsNone(
            agent.parse_agent_plan(
                '{"tool_calls":[{"name":"github_status","command":"id"}],"answer":""}'
            )
        )
        self.assertIsNone(
            agent.parse_agent_plan(
                '{"tool_calls":["local_status","local_status"],"answer":""}'
            )
        )
        self.assertIsNone(
            agent.parse_agent_plan(
                '{"tool_calls":["github_status","github_issues","github_prs","local_status"],"answer":""}'
            )
        )

    def test_agent_executes_allowlisted_read_only_tool_and_reports_usage(self):
        with patch.object(agent, "generate_resilient", side_effect=[
            {"response": '{"tool_calls":["github_status"],"answer":""}', "provider": "openai"},
            {"response": "المستودع متاح.", "provider": "openai"},
        ]):
            with patch("tools.execute_agent_tool", return_value=(True, "owner/repo")) as execute:
                result = agent.generate_agent("openai", "اعرض حالة GitHub")
        execute.assert_called_once_with("github_status")
        self.assertEqual(result["response"], "المستودع متاح.")
        self.assertEqual(result["tools_used"], ["github_status"])
        self.assertTrue(result["agent_mode"])

    def test_agent_direct_answer_does_not_execute_tools(self):
        with patch.object(agent, "generate_resilient", return_value={
            "response": '{"tool_calls":[],"answer":"إجابة مباشرة"}',
            "provider": "openai",
        }):
            with patch("tools.execute_agent_tool") as execute:
                result = agent.generate_agent("openai", "مرحبا")
        execute.assert_not_called()
        self.assertEqual(result["response"], "إجابة مباشرة")
        self.assertEqual(result["tools_used"], [])


if __name__ == "__main__":
    unittest.main()
