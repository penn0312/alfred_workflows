import os
import plistlib
import subprocess
import tempfile
import unittest
from pathlib import Path


class InstallTests(unittest.TestCase):
    def test_install_preserves_existing_workflow_api_key(self):
        repo_root = Path(__file__).resolve().parents[2]

        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            installed = home / "Library/Application Support/Alfred/Alfred.alfredpreferences/workflows/user.workflow.translator"
            installed.mkdir(parents=True)
            existing_info = {
                "variables": {
                    "MIMO_API_KEY": "secret-key",
                    "MIMO_MODEL": "old-model",
                }
            }
            with (installed / "info.plist").open("wb") as file:
                plistlib.dump(existing_info, file)

            env = os.environ.copy()
            env["HOME"] = str(home)
            subprocess.run(
                [str(repo_root / "install.sh"), "translator"],
                cwd=repo_root,
                env=env,
                check=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )

            with (installed / "info.plist").open("rb") as file:
                variables = plistlib.load(file)["variables"]

        self.assertEqual(variables["MIMO_API_KEY"], "secret-key")
        self.assertEqual(variables["MIMO_MODEL"], "mimo-v2.5")


if __name__ == "__main__":
    unittest.main()
