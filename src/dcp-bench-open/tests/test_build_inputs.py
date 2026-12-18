from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from dcp_bench_open.adapter import pinned_build_inputs, sha256


class TestBuildInputs(unittest.TestCase):
    def test_different_case_contents_select_different_docker_sources(self):
        with TemporaryDirectory() as temp:
            sources = []
            for task in ("alpha", "bravo"):
                context = Path(temp) / task
                context.mkdir()
                case = context / "case.json"
                case.write_text(f'{{"problem": "{task}"}}\n')
                recipe = pinned_build_inputs(context, ("case.json",), "/tests")
                directory = next(context.glob("inputs-*"))
                self.assertEqual((directory / "case.json").read_bytes(), case.read_bytes())
                self.assertIn(f"COPY {directory.name}/ /tests/", recipe)
                self.assertIn(f"{sha256(case)}  /tests/case.json", recipe)
                sources.append(directory.name)
            self.assertNotEqual(*sources)
