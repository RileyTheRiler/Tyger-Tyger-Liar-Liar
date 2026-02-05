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
        # Create temporary directories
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
        """Test that export_save prevents path traversal and writes to export dir."""
        # Create a save first
        save_system.save_game("test_slot", {"data": "secret"})

        # Attempt traversal
        malicious_path = "../escaped_export.json"

        # It should succeed but redirect
        result = save_system.export_save("test_slot", malicious_path)
        assert result is True

        # Verify it did NOT go outside
        escaped_file = os.path.join(os.path.dirname(save_system.export_directory), "escaped_export.json")
        assert not os.path.exists(escaped_file), "Vulnerability: Export file escaped directory"

        # Verify it DID go to export directory (sanitized)
        expected_file = os.path.join(save_system.export_directory, "escaped_export.json")
        assert os.path.exists(expected_file), "Export should be sanitized and placed in export dir"

    def test_save_format_validity(self, save_system):
        """Test that saved files are valid JSON (fix for double-dump bug)."""
        data = {"data": "test", "items": {"a", "b"}} # Use set to test serializer too
        save_system.save_game("format_test", data)

        save_path = os.path.join(save_system.save_directory, "format_test.json")

        with open(save_path, 'r') as f:
            content = f.read()

        # Should be valid JSON
        try:
            loaded_json = json.loads(content)
            assert loaded_json["id"] == "format_test"
            # Set should be converted to list/sorted list
            assert "a" in loaded_json["items"]
        except json.JSONDecodeError:
            pytest.fail("Save file is not valid JSON (likely double-dump bug)")

    def test_hash_consistency(self, save_system):
        """Test that loading validates the hash correctly."""
        data = {"data": "test", "items": {"x", "y"}}
        save_system.save_game("hash_test", data)

        # Load should succeed (return dict, not None)
        loaded = save_system.load_game("hash_test")
        assert loaded is not None
        assert loaded["id"] == "hash_test"
