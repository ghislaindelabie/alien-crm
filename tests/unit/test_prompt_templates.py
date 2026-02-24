"""Unit tests: validate prompt-templates.md has real DB IDs, not placeholders.

Session E tests — verify that all {{*_DB_ID}} placeholders have been replaced
with the actual Notion database IDs (32-char hex, no dashes).
"""

import re

import pytest

pytestmark = [pytest.mark.unit, pytest.mark.notion]

# The 4 real database IDs (hex format, no dashes)
DB_IDS = {
    "Contacts": "1c2d577aa98046a5848287505e8a8757",
    "Companies": "090be07e34f74c30a16af4a737182fa7",
    "Deals": "219c802cbf014d92871bdcf0127acc35",
    "Interactions": "da15b9bbdf064e678dc08c35416f0ec3",
}


@pytest.fixture(scope="module")
def prompt_content(prompt_templates_path):
    """Read prompt-templates.md once, shared across all tests in this module."""
    with open(prompt_templates_path) as f:
        return f.read()


class TestNoPlaceholders:
    """Ensure prompt-templates.md contains no leftover placeholder strings."""

    def test_no_double_curly_open(self, prompt_content):
        """No {{ should remain in the file."""
        matches = re.findall(r"\{\{", prompt_content)
        assert len(matches) == 0, (
            f"Found {len(matches)} occurrences of '{{{{' in prompt-templates.md — "
            "placeholders not fully replaced"
        )

    def test_no_double_curly_close(self, prompt_content):
        """No }} should remain in the file."""
        matches = re.findall(r"\}\}", prompt_content)
        assert len(matches) == 0, (
            f"Found {len(matches)} occurrences of '}}}}' in prompt-templates.md — "
            "placeholders not fully replaced"
        )


class TestRealDbIdsPresent:
    """Ensure all 4 real DB IDs appear in prompt-templates.md."""

    @pytest.mark.parametrize("db_name,db_id", DB_IDS.items())
    def test_db_id_present(self, prompt_content, db_name, db_id):
        assert db_id in prompt_content, (
            f"{db_name} DB ID ({db_id}) not found in prompt-templates.md"
        )

    @pytest.mark.parametrize("db_id", DB_IDS.values())
    def test_db_id_format_is_valid_hex(self, db_id):
        """All DB IDs should be 32-char lowercase hex (no dashes)."""
        assert re.fullmatch(r"[0-9a-f]{32}", db_id), (
            f"DB ID '{db_id}' is not valid 32-char hex"
        )

    def test_all_db_ids_are_unique(self):
        """No duplicate DB IDs across the 4 databases."""
        ids = list(DB_IDS.values())
        assert len(ids) == len(set(ids)), "Duplicate DB IDs found"


class TestPlaceholderTableRemoved:
    """Ensure the placeholder instruction table at the top is removed."""

    @pytest.mark.parametrize("placeholder", [
        "{{CONTACTS_DB_ID}}",
        "{{COMPANIES_DB_ID}}",
        "{{DEALS_DB_ID}}",
        "{{INTERACTIONS_DB_ID}}",
    ])
    def test_no_named_placeholder(self, prompt_content, placeholder):
        assert placeholder not in prompt_content, (
            f"Placeholder {placeholder} still present"
        )

    def test_no_before_use_instruction(self, prompt_content):
        """The 'Before use: Replace the ...' instruction should be removed."""
        assert "Before use" not in prompt_content, (
            "'Before use' instruction still present — placeholder table not removed"
        )
