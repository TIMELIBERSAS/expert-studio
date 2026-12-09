import csv
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AGENT_NAME = re.compile(r"^[a-z][a-z0-9_-]{0,31}$")  # regla de nombres de agente de Herdr
SECTIONS = (
    "Identidad y misión", "Responsabilidades y límites", "Competencias", "Skills disponibles", "Herramientas",
    "Metodología", "Entradas y entregables", "Criterios de calidad", "Evaluación",
    "Contexto dinámico del proyecto", "Configuración por proveedor",
)
WRITERS = {
    "design-engineer", "creative-developer", "concept-artist", "cinematic-designer",
    "modeling-artist", "lookdev-artist", "technical-artist",
}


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
                self.assertRegex(sid, AGENT_NAME, f"ID no válido como nombre de agente: {sid}")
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
                    self.assertIn(sid, WRITERS)
                    self.assertEqual(spec.get("write_scope"), "lab_or_authorized_worktree")

        for reviewer in ("design-reviewer", "accessibility-expert", "cognitive-science-expert", "performance-expert", "research-specialist"):
            qr = json.loads((ROOT / "departments" / "quality-research.json").read_text(encoding="utf-8"))
            match = [s for s in qr["specialists"]["initial"] if s["id"] == reviewer]
            self.assertEqual(len(match), 1)
            self.assertFalse(match[0]["write_access"])

    def test_creative_wave_contract(self) -> None:
        ce = json.loads((ROOT / "departments" / "creative-engineering.json").read_text(encoding="utf-8"))
        with (ROOT / "registry" / "skills.tsv").open(encoding="utf-8") as f:
            reg = {row["id"] for row in csv.DictReader(f, delimiter="\t")}
        wave = ce["specialists"]["initial"]  # ES-0010: ya sin excepciones
        for spec in wave:
            sid = spec["id"]
            lines = (ROOT / "specialists" / f"{sid}.md").read_text(encoding="utf-8").splitlines()
            self.assertNotIn("Especialización delimitada en", "\n".join(lines), f"{sid}: competencias de plantilla")
            for n, title in enumerate(SECTIONS, start=1):
                hits = [i for i, ln in enumerate(lines) if ln.startswith(f"{n}. **{title}:**")]
                self.assertEqual(len(hits), 1, f"{sid}: sección {n} «{title}» ausente o repetida")
                # El contenido puede ir en la misma línea o en una lista bajo el encabezado.
                # La sección termina en el siguiente encabezado numerado, título o línea en blanco:
                # así la última no absorbe las notas ni las fuentes que siguen al contrato.
                fin = next((i for i in range(hits[0] + 1, len(lines))
                            if re.match(r"\d+\. \*\*", lines[i]) or lines[i].startswith("#") or not lines[i].strip()), len(lines))
                cuerpo = " ".join(lines[hits[0]:fin])
                self.assertGreater(len(cuerpo), len(title) + 60, f"{sid}: sección {n} sin contenido")
            limits = next(ln for ln in lines if ln.startswith("2. **"))
            if spec.get("write_access"):
                self.assertIn(sid, WRITERS)
                self.assertRegex(limits, r"[Ee]scritura (solo|\*\*únicamente\*\*)", f"{sid}: el JSON permite escribir y el perfil no lo dice")
                self.assertNotIn("Solo lectura** (", limits)
            else:
                self.assertIn("Solo lectura", limits, f"{sid}: el JSON es de solo lectura y el perfil no lo dice")
                config = next(ln for ln in lines if ln.startswith("11. **"))
                self.assertNotIn("workspace-write", config, f"{sid}: solo lectura con configuración de escritura")
            planned = spec.get("planned_skills", [])
            self.assertIsInstance(planned, list)
            self.assertFalse(set(planned) & set(spec.get("skills", [])), f"{sid}: skill planificada y declarada a la vez")
            self.assertFalse(set(planned) & reg, f"{sid}: una skill planificada ya está en el registro")
        for cid in ce.get("collaborators", []):
            self.assertTrue((ROOT / "specialists" / f"{cid}.md").is_file(), f"colaborador sin perfil: {cid}")
            self.assertNotIn(cid, {s["id"] for s in ce["specialists"]["initial"]})
        for p in ce["specialists"]["planned"]:
            self.assertFalse((ROOT / "specialists" / f"{p['id']}.md").exists(), f"{p['id']} está planificado pero ya tiene perfil")
        ad = (ROOT / "specialists" / "art-director.md").read_text(encoding="utf-8")
        self.assertNotIn("Especialización delimitada en", ad)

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
