import csv
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class DepartmentsAndSpecialistsTest(unittest.TestCase):
    def test_all_department_skills_and_profiles_exist(self) -> None:
        with (ROOT / "registry" / "skills.tsv").open(encoding="utf-8") as f:
            reg = {row["id"]: row for row in csv.DictReader(f, delimiter="\t")}

        depts = sorted((ROOT / "departments").glob("*.json"))
        self.assertEqual(len(depts), 4)
        for dept_path in depts:
            data = json.loads(dept_path.read_text(encoding="utf-8"))
            for spec in data["specialists"]["initial"]:
                sid = spec["id"]
                self.assertTrue(
                    (ROOT / "specialists" / f"{sid}.md").is_file(),
                    f"Falta perfil specialists/{sid}.md para {dept_path.name}",
                )
                for skill_id in spec.get("skills", []):
                    self.assertIn(skill_id, reg, f"Skill desconocida {skill_id} en {sid}")
                    self.assertTrue(
                        reg[skill_id]["audit_status"].startswith("audited"),
                        f"Skill no auditada {skill_id} declarada en {sid}",
                    )
                if spec.get("write_access"):
                    self.assertIn(sid, {"design-engineer", "creative-developer"})
                    self.assertEqual(spec.get("write_scope"), "lab_or_authorized_worktree")

        for reviewer in ("design-reviewer", "accessibility-expert", "cognitive-science-expert", "performance-expert", "research-specialist"):
            qr = json.loads((ROOT / "departments" / "quality-research.json").read_text(encoding="utf-8"))
            match = [s for s in qr["specialists"]["initial"] if s["id"] == reviewer]
            self.assertEqual(len(match), 1)
            self.assertFalse(match[0]["write_access"])

    def test_lab_structural_gates(self) -> None:
        lab_a = (ROOT / "lab" / "a-admin-panel" / "index.html").read_text(encoding="utf-8")
        self.assertIn('role="dialog"', lab_a)
        self.assertIn('aria-modal="true"', lab_a)
        self.assertIn('role="switch"', lab_a)
        self.assertIn("mainEl.inert = true", lab_a)
        self.assertIn("passesFilter(p)", lab_a)

        lab_b = (ROOT / "lab" / "b-landing-page" / "index.html").read_text(encoding="utf-8")
        self.assertIn('<main id="contenido" tabindex="-1">', lab_b)
        self.assertIn('href="#departamentos"', lab_b)
        self.assertIn('href="#evidencia"', lab_b)

        lab_c = (ROOT / "lab" / "c-creative-system" / "index.html").read_text(encoding="utf-8")
        self.assertIn("prefers-reduced-motion: reduce", lab_c)
        self.assertIn('aria-live="polite"', lab_c)
        self.assertIn("cancelAnimationFrame(rafId)", lab_c)
        self.assertEqual(lab_c.count('class="node-btn"'), 4)


if __name__ == "__main__":
    unittest.main()
