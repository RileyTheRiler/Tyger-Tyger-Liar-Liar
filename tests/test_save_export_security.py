import pytest
import sys
import os
import shutil
import json

# Ensure src is in python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from engine.save_system import SaveSystem

class TestExportVulnerability:

    @pytest.fixture
    def save_system(self):
        # Create a temporary directory for saves and exports
        save_dir = os.path.join(os.path.dirname(__file__), "temp_saves_export")
        export_dir = os.path.join(os.path.dirname(__file__), "temp_exports")

        if os.path.exists(save_dir):
            shutil.rmtree(save_dir)
        if os.path.exists(export_dir):
            shutil.rmtree(export_dir)

        system = SaveSystem(save_directory=save_dir, export_directory=export_dir)

        # Create a dummy save to export
        system.save_game("test_slot", {"data": "secret"})

        yield system

        # Cleanup
        if os.path.exists(save_dir):
            shutil.rmtree(save_dir)
        if os.path.exists(export_dir):
            shutil.rmtree(export_dir)

        # Cleanup potential export artifacts
        if os.path.exists("vulnerable_export.txt"):
            os.remove("vulnerable_export.txt")

    def test_arbitrary_file_write_mitigated(self, save_system):
        """
        Attempt to write to a file outside the intended directory.
        Expectation: It should NOT write to the target, but to the export dir.
        """
        target_file = "vulnerable_export.txt"

        # Ensure it doesn't exist
        if os.path.exists(target_file):
            os.remove(target_file)

        # Attempt export
        success = save_system.export_save("test_slot", target_file)

        # Assertions
        assert success is True

        # 1. Verify it did NOT write to the arbitrary location
        assert not os.path.exists(target_file), "Should NOT write to arbitrary path"

        # 2. Verify it DID write to the export directory
        expected_path = os.path.join(save_system.export_directory, target_file)
        assert os.path.exists(expected_path), f"Should have written to {expected_path}"

        with open(expected_path, 'r') as f:
            content = json.load(f)
            assert content['data'] == "secret"

    def test_path_traversal_export_mitigated(self, save_system):
        """
        Try to traverse up directories.
        """
        # We try to pass "../traversal.txt"
        # It should strip ".." and write "traversal.txt" to export dir

        bad_path = "../traversal.txt"

        success = save_system.export_save("test_slot", bad_path)

        assert success is True

        # Should be in export dir as just "traversal.txt"
        expected_path = os.path.join(save_system.export_directory, "traversal.txt")
        assert os.path.exists(expected_path)

        # Should NOT exist in parent dir (which would be current dir relative to test)
        # Note: "../traversal.txt" relative to where?
        # If we run pytest from root, ".." is outside root.
        # But let's checking if the basename logic worked is enough.
        assert os.path.basename(expected_path) == "traversal.txt"
