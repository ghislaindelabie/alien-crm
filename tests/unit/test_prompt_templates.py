"""Unit tests: validate prompt-templates.md has real DB IDs, not placeholders.

Session E tests — verify that all {{*_DB_ID}} placeholders have been replaced
with the actual Notion database IDs (32-char hex, no dashes).
"""

import os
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


class TestNoPlaceholders:
    """Ensure prompt-templates.md contains no leftover placeholder strings."""

    def test_no_double_curly_open(self, prompt_templates_path):
        """No {{ should remain in the file."""
        content = open(prompt_templates_path).read()
        matches = re.findall(r"\{\{", content)
        assert len(matches) == 0, (
            f"Found {len(matches)} occurrences of '{{{{' in prompt-templates.md — "
            "placeholders not fully replaced"
        )

    def test_no_double_curly_close(self, prompt_templates_path):
        """No }} should remain in the file."""
        content = open(prompt_templates_path).read()
        matches = re.findall(r"\}\}", content)
        assert len(matches) == 0, (
            f"Found {len(matches)} occurrences of '}}}}' in prompt-templates.md — "
            "placeholders not fully replaced"
        )


class TestRealDbIdsPresent:
    """Ensure all 4 real DB IDs appear in prompt-templates.md."""

    def test_contacts_db_id_present(self, prompt_templates_path):
        content = open(prompt_templates_path).read()
        assert DB_IDS["Contacts"] in content, (
            f"Contacts DB ID ({DB_IDS['Contacts']}) not found in prompt-templates.md"
        )

    def test_companies_db_id_present(self, prompt_templates_path):
        content = open(prompt_templates_path).read()
        assert DB_IDS["Companies"] in content, (
            f"Companies DB ID ({DB_IDS['Companies']}) not found in prompt-templates.md"
        )

    def test_deals_db_id_present(self, prompt_templates_path):
        content = open(prompt_templates_path).read()
        assert DB_IDS["Deals"] in content, (
            f"Deals DB ID ({DB_IDS['Deals']}) not found in prompt-templates.md"
        )

    def test_interactions_db_id_present(self, prompt_templates_path):
        content = open(prompt_templates_path).read()
        assert DB_IDS["Interactions"] in content, (
            f"Interactions DB ID ({DB_IDS['Interactions']}) not found in prompt-templates.md"
        )


class TestPlaceholderTableRemoved:
    """Ensure the placeholder instruction table at the top is removed."""

    def test_no_placeholder_table(self, prompt_templates_path):
        content = open(prompt_templates_path).read()
        assert "{{CONTACTS_DB_ID}}" not in content, (
            "Placeholder {{CONTACTS_DB_ID}} still present"
        )
        assert "{{COMPANIES_DB_ID}}" not in content, (
            "Placeholder {{COMPANIES_DB_ID}} still present"
        )
        assert "{{DEALS_DB_ID}}" not in content, (
            "Placeholder {{DEALS_DB_ID}} still present"
        )
        assert "{{INTERACTIONS_DB_ID}}" not in content, (
            "Placeholder {{INTERACTIONS_DB_ID}} still present"
        )

    def test_no_before_use_instruction(self, prompt_templates_path):
        """The 'Before use: Replace the ...' instruction should be removed."""
        content = open(prompt_templates_path).read()
        assert "Before use" not in content, (
            "'Before use' instruction still present — placeholder table not removed"
        )
