import pytest
import sys
import os
import shutil
import json

# Ensure src is in python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from engine.save_system import SaveSystem

class TestSaveSecurity:

    @pytest.fixture
    def save_system(self):
        # Create a temporary directory for saves and exports
        save_dir = os.path.join(os.path.dirname(__file__), "temp_saves_security")
        export_dir = os.path.join(os.path.dirname(__file__), "temp_exports_security")

        if os.path.exists(save_dir):
            shutil.rmtree(save_dir)
        if os.path.exists(export_dir):
            shutil.rmtree(export_dir)

        system = SaveSystem(save_directory=save_dir, export_directory=export_dir)
        yield system

        # Cleanup
        if os.path.exists(save_dir):
            shutil.rmtree(save_dir)
        if os.path.exists(export_dir):
            shutil.rmtree(export_dir)

    def test_path_traversal_prevention(self, save_system):
        """Test that path traversal characters and invalid filenames are rejected."""
        payloads = [
            "../outside",
            "../../etc/passwd",
            "foo/bar",
            "foo\\bar",
            ".hidden",
            "with.dot",
            "null\0byte"
        ]

        data = {"test": "data"}

        for payload in payloads:
            # save_game catches exceptions and returns False
            success = save_system.save_game(payload, data)
            assert success is False, f"Should reject invalid payload: {payload}"

    def test_valid_save_slots(self, save_system):
        """Test that valid slots work correctly."""
        valid_slots = [
            "save1",
            "my_save",
            "save-game-2",
            "Level 5",
            "Session_ABC-123"
        ]

        data = {"test": "data"}

        for slot in valid_slots:
            success = save_system.save_game(slot, data)
            assert success is True, f"Should accept valid slot: {slot}"
            expected_path = os.path.join(save_system.save_directory, f"{slot}.json")
            assert os.path.exists(expected_path), f"File should exist: {expected_path}"

    def test_load_traversal_prevention(self, save_system):
        """Test that loading with traversal path fails safely."""
        # load_game should return None if file invalid or not found
        result = save_system.load_game("../outside")
        assert result is None

    def test_delete_traversal_prevention(self, save_system):
        """Test that delete with traversal path fails safely."""
        result = save_system.delete_save("../outside")
        assert result is False

    def test_export_path_traversal(self, save_system):
        """Test that export_save sanitizes filenames and prevents path traversal."""
        # Create a save to export
        save_system.save_game("export_test", {"data": "secret"})

        # Malicious filename attempting to write to parent directory
        malicious_name = "../vulnerability.txt"

        # Should succeed but write to sanitized path
        success = save_system.export_save("export_test", malicious_name)
        assert success is True

        # Verify file is NOT in parent/CWD (relative to exports dir)
        # The test runner's CWD might vary, but we can check if it IS in the export dir
        # And specifically check it's named 'vulnerability.txt' in export dir

        expected_path = os.path.join(save_system.export_directory, "vulnerability.txt")
        assert os.path.exists(expected_path), f"Sanitized file should exist at {expected_path}"

        # Optional: ensure we didn't write to the literal path relative to CWD if possible
        # But asserting positive behavior (sanitization) is usually sufficient.

    def test_save_json_validity(self, save_system):
        """Test that saved files contain valid JSON (double-dump regression check)."""
        data = {"player": "hero", "level": 1}
        save_system.save_game("valid_json_test", data)

        save_path = os.path.join(save_system.save_directory, "valid_json_test.json")

        with open(save_path, 'r', encoding='utf-8') as f:
            try:
                content = json.load(f)
                assert content["player"] == "hero"
            except json.JSONDecodeError as e:
                pytest.fail(f"Save file contains invalid JSON: {e}")
