import json
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLI = str(ROOT / "bin" / "expert-studio")


class ExpertStudioCLITest(unittest.TestCase):
    def run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run([CLI, *args], capture_output=True, text=True, check=False)

    def test_verify_and_list(self) -> None:
        self.assertEqual(self.run_cli("list").returncode, 0)
        self.assertEqual(self.run_cli("verify").returncode, 0)

    def test_install_idempotent_conflict_uninstall_rollback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            # 1. Dry-run
            r = self.run_cli("install", "-d", "product-design", "--dry-run", "--home", str(home))
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("[DRY-RUN]", r.stdout)
            self.assertFalse((home / ".agents" / "skills" / "refactoring-ui").exists())

            # 2. Real install in isolated HOME
            r = self.run_cli("install", "-d", "product-design", "--home", str(home))
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            rui_link = home / ".agents" / "skills" / "refactoring-ui"
            self.assertTrue(rui_link.is_symlink())
            self.assertIn(".local/share/expert-studio/skills/refactoring-ui/1.5.0", str(rui_link.resolve()))
            self.assertTrue((home / ".claude" / "skills" / "ux-heuristics").is_symlink())

            # 3. Idempotency
            r2 = self.run_cli("install", "-d", "product-design", "--home", str(home))
            self.assertEqual(r2.returncode, 0)
            self.assertIn("idempotente", r2.stdout)

            # 4. Status
            rs = self.run_cli("status", "--home", str(home))
            self.assertEqual(rs.returncode, 0)
            self.assertIn("[OK     ]", rs.stdout)

            # 5. Uninstall only managed links, preserving foreign skill
            foreign = home / ".agents" / "skills" / "foreign-skill"
            foreign.mkdir(parents=True)
            ru = self.run_cli("uninstall", "-d", "product-design", "--home", str(home))
            self.assertEqual(ru.returncode, 0)
            self.assertFalse((home / ".agents" / "skills" / "refactoring-ui").exists())
            self.assertTrue(foreign.is_dir())

            # 6. Rollback restores managed links
            rb = self.run_cli("rollback", "--home", str(home))
            self.assertEqual(rb.returncode, 0)
            self.assertTrue((home / ".agents" / "skills" / "refactoring-ui").is_symlink())

    def test_conflict_blocks_overwrite_of_foreign_skill(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            foreign_rui = home / ".agents" / "skills" / "refactoring-ui"
            foreign_rui.mkdir(parents=True)
            (foreign_rui / "SKILL.md").write_text("custom", encoding="utf-8")
            r = self.run_cli("install", "-s", "refactoring-ui", "--home", str(home))
            self.assertEqual(r.returncode, 1)
            self.assertIn("Conflicto con instalación ajena", r.stdout)
            self.assertEqual((foreign_rui / "SKILL.md").read_text(encoding="utf-8"), "custom")


if __name__ == "__main__":
    unittest.main()
