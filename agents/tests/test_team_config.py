"""
Test suite for agent team configuration.

Following TDD approach: Write tests first, then implement.
"""

import pytest
import os
from unittest.mock import patch
from agents.team_config import (
    get_llm_config,
    ALICE_CONFIG,
    BOB_CONFIG,
    CHARLIE_CONFIG,
    GROUP_CHAT_CONFIG
)


class TestLLMConfiguration:
    """Test LLM configuration loading from environment."""

    @patch.dict(os.environ, {
        "MODEL_PROVIDER": "openrouter",
        "DEFAULT_MODEL": "qwen/qwen-2.5-72b-instruct",
        "OPENROUTER_API_KEY": "test-key-123"
    })
    def test_openrouter_config_loads_correctly(self):
        """Test OpenRouter configuration is loaded with correct structure."""
        config = get_llm_config()

        assert "config_list" in config
        assert len(config["config_list"]) == 1
        assert config["config_list"][0]["model"] == "qwen/qwen-2.5-72b-instruct"
        assert config["config_list"][0]["api_key"] == "test-key-123"
        assert config["config_list"][0]["base_url"] == "https://openrouter.ai/api/v1"
        assert config["temperature"] == 0.7

    @patch.dict(os.environ, {"MODEL_PROVIDER": "openrouter", "OPENROUTER_API_KEY": ""})
    def test_missing_api_key_returns_empty_string(self):
        """Test that missing API key is handled (not our responsibility to validate)."""
        config = get_llm_config()
        # Should still return config structure, even with empty key
        assert "config_list" in config
        assert config["config_list"][0]["api_key"] == ""


class TestAgentConfigurations:
    """Test individual agent configurations."""

    def test_alice_has_required_fields(self):
        """Test Alice config has name, system_message, and llm_config."""
        assert "name" in ALICE_CONFIG
        assert ALICE_CONFIG["name"] == "Alice"
        assert "system_message" in ALICE_CONFIG
        assert "llm_config" in ALICE_CONFIG

    def test_alice_system_message_includes_terminate_instruction(self):
        """Test Alice is instructed to use TERMINATE signal."""
        message = ALICE_CONFIG["system_message"]
        assert "TERMINATE" in message
        assert "consensus" in message.lower() or "agree" in message.lower()

    def test_bob_has_required_fields(self):
        """Test Bob config has name, system_message, and llm_config."""
        assert "name" in BOB_CONFIG
        assert BOB_CONFIG["name"] == "Bob"
        assert "system_message" in BOB_CONFIG
        assert "llm_config" in BOB_CONFIG

    def test_bob_system_message_includes_terminate_instruction(self):
        """Test Bob is instructed to use TERMINATE signal."""
        message = BOB_CONFIG["system_message"]
        assert "TERMINATE" in message

    def test_charlie_has_required_fields(self):
        """Test Charlie config has name, system_message, and llm_config."""
        assert "name" in CHARLIE_CONFIG
        assert CHARLIE_CONFIG["name"] == "Charlie"
        assert "system_message" in CHARLIE_CONFIG
        assert "llm_config" in CHARLIE_CONFIG

    def test_charlie_system_message_includes_terminate_instruction(self):
        """Test Charlie is instructed to use TERMINATE signal."""
        message = CHARLIE_CONFIG["system_message"]
        assert "TERMINATE" in message

    def test_all_agents_have_unique_names(self):
        """Test that all agents have different names."""
        names = {ALICE_CONFIG["name"], BOB_CONFIG["name"], CHARLIE_CONFIG["name"]}
        assert len(names) == 3  # No duplicates

    def test_all_agents_reference_middling_company(self):
        """Test all agents know about Middling Company context."""
        for config in [ALICE_CONFIG, BOB_CONFIG, CHARLIE_CONFIG]:
            message = config["system_message"]
            assert "Middling" in message or "middling" in message


class TestGroupChatConfiguration:
    """Test GroupChat settings."""

    def test_max_round_is_reasonable(self):
        """Test max_round prevents infinite loops but allows discussion."""
        assert "max_round" in GROUP_CHAT_CONFIG
        # Should be enough for discussion but not excessive
        assert 5 <= GROUP_CHAT_CONFIG["max_round"] <= 20

    def test_admin_name_matches_founder(self):
        """Test admin is set to Roland (the founder)."""
        assert "admin_name" in GROUP_CHAT_CONFIG
        assert GROUP_CHAT_CONFIG["admin_name"] == "Roland"

    def test_speaker_selection_method_is_auto(self):
        """Test speaker selection uses LLM (not round-robin)."""
        assert "speaker_selection_method" in GROUP_CHAT_CONFIG
        assert GROUP_CHAT_CONFIG["speaker_selection_method"] == "auto"
