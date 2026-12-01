import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import collaboration_agents as agents


class AuthTests(unittest.TestCase):
    def test_subscription_default_drops_only_child_api_overrides(self):
        with patch.dict(os.environ, {'ANTHROPIC_API_KEY': 'private-api-value',
                                     'ANTHROPIC_BASE_URL': 'https://example.invalid',
                                     'CLAUDE_CODE_USE_BEDROCK': '1', 'KEEP_THIS': 'yes'}):
            child = agents.claude_environment({'driver': 'claude'})
            self.assertNotIn('ANTHROPIC_API_KEY', child)
            self.assertNotIn('ANTHROPIC_BASE_URL', child)
            self.assertNotIn('CLAUDE_CODE_USE_BEDROCK', child)
            self.assertEqual(child['KEEP_THIS'], 'yes')
            self.assertEqual(os.environ['ANTHROPIC_API_KEY'], 'private-api-value')
            self.assertEqual(agents.claude_environment({'driver': 'claude', 'auth_mode': 'api'})['ANTHROPIC_API_KEY'], 'private-api-value')

    def test_missing_subscription_stops_before_prompt(self):
        help_text = '--tools --strict-mcp-config --no-session-persistence --safe-mode'
        for status in ({'loggedIn': False, 'authMethod': 'none'}, {'loggedIn': True, 'authMethod': 'api_key'}):
            with patch.object(agents.shutil, 'which', return_value=sys.executable), patch.object(
                agents, '_process', side_effect=[(0, help_text), (0, '2.1.330'), (0, json.dumps(status))]) as process:
                result = agents.request({'driver': 'claude'}, 'synthetic advice', 5)
            self.assertFalse(result['success'])
            self.assertIn('subscription', result['error'])
            self.assertEqual(process.call_count, 3)
            self.assertEqual(process.call_args.args[0][-3:], ['auth', 'status', '--json'])

    def test_inference_uses_same_subscription_environment_as_preflight(self):
        help_text = '--tools --strict-mcp-config --no-session-persistence --safe-mode'
        with patch.dict(os.environ, {'ANTHROPIC_API_KEY': 'do-not-use'}), patch.object(
            agents.shutil, 'which', return_value=sys.executable), patch.object(agents, '_process', side_effect=[
            (0, help_text), (0, '2.1.330'), (0, '{"loggedIn":true,"authMethod":"claude.ai","subscriptionType":"team"}'),
            (0, '{"type":"result","subtype":"success","result":"Consider duplicate delivery."}')]) as process:
            result = agents.request({'driver': 'claude'}, 'synthetic advice', 5)
        self.assertTrue(result['success'], result)
        self.assertEqual(result['authentication'], 'subscription')
        for call in process.call_args_list:
            self.assertNotIn('ANTHROPIC_API_KEY', call.kwargs['env'])

    def test_auth_mode_is_claude_only_and_explicit(self):
        agents.validate_profile({'driver': 'claude', 'auth_mode': 'subscription'})
        for profile in ({'driver': 'claude', 'auth_mode': 'silent-fallback'}, {'driver': 'codex', 'auth_mode': 'api'}):
            with self.assertRaises(ValueError):
                agents.validate_profile(profile)
