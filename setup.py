"""Copy the framework rule files into the built package.

The linter reads its contracts, schemas and guidelines from the repository root. An
installed package has no repository, so the build puts a copy in `engine/_framework`,
where `engine.control.config.constants.FRAMEWORK_ROOT` finds it. Metadata stays in
pyproject.toml.
"""

from pathlib import Path
import shutil

from setuptools import setup
from setuptools.command.build_py import build_py


ROOT = Path(__file__).resolve().parent
FRAMEWORK_FILES = (
    "governance/GDC-*.md",
    "governance/bootstrap-manifest.yaml",
    "governance/framework/**/*.yaml",
    "governance/normative-control-registry.yaml",
    "governance/scm/enforcement-policy.yaml",
    "governance/severity-enforcement-registry.yaml",
    "schemas/*.json",
)


def framework_files() -> list[str]:
    files = []
    for pattern in FRAMEWORK_FILES:
        matches = sorted(path for path in ROOT.glob(pattern) if path.is_file())
        if not matches:
            raise SystemExit(f"framework files missing from the source tree: {pattern}")
        files.extend(path.relative_to(ROOT).as_posix() for path in matches)
    return files


class BuildWithFramework(build_py):
    def _targets(self) -> dict[str, Path]:
        base = Path(self.build_lib) / "engine" / "_framework"
        return {name: base / name for name in framework_files()}

    def run(self) -> None:
        super().run()
        if self.editable_mode:
            return
        for name, target in self._targets().items():
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, target)

    def get_outputs(self, include_bytecode: bool = True) -> list[str]:
        outputs = super().get_outputs(include_bytecode)
        if self.editable_mode:
            return outputs
        return [*outputs, *(str(target) for target in self._targets().values())]

    def get_source_files(self) -> list[str]:
        return [*super().get_source_files(), *framework_files()]


if __name__ == "__main__":
    setup(cmdclass={"build_py": BuildWithFramework})
