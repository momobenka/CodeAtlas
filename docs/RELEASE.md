# Release process

CodeAtlas uses semantic versioning. The 1.0 line keeps Python as its only supported analyzer; JavaScript and TypeScript are deferred until after 1.0.

## Release candidate

Before publishing 0.9.0rc1:

- [x] All CI jobs pass on Linux, macOS and Windows.
- [x] Python 3.10, 3.11, 3.12 and 3.13 pass the test suite.
- [x] Ruff passes.
- [x] Wheel and source distribution pass twine check.
- [x] The built wheel installs in a clean environment and codeatlas --version works.
- [x] README, API, schema, architecture, boundary-rule and performance docs match the implementation.
- [x] Review the release notes and known limitations.
- [ ] Publish a GitHub pre-release tagged v0.9.0rc1 and collect real-repository feedback.

## Stable 1.0.0

After the release candidate is validated:

1. Resolve all release-blocking issues and run the complete CI matrix again.
2. Update the project version and codeatlas.__version__ to 1.0.0.
3. Set the PyPI development-status classifier to Production/Stable.
4. Finalize CHANGELOG.md and mark the Python API and JSON schema v3 as stable.
5. Build wheel and source distribution, run twine check, install the wheel in a clean environment and smoke-test the CLI.
6. Merge the reviewed release branch into main.
7. Create the v1.0.0 Git tag. The tag-triggered release workflow builds and validates the distributions, smoke-tests the wheel and creates the GitHub release with wheel and source-distribution assets attached.
8. If an available PyPI distribution name has been secured, publish through PyPI Trusted Publishing and verify installation from PyPI in a fresh environment. Otherwise, attach the built wheel and source distribution to the GitHub release and defer PyPI publication.

The release notes are maintained in docs/releases/v1.0.0.md. The automated GitHub release workflow is .github/workflows/release.yml and runs only for the v1.0.0 tag.

## PyPI project name

The normalized PyPI distribution name codeatlas is already registered by an unrelated project. Do not attempt to upload this project under that name. Before the first PyPI publication, select and verify an available distribution name, update project.name in pyproject.toml and the installation instructions, then configure that exact project for GitHub Trusted Publishing.

The Python import package and console command can remain named codeatlas even if the PyPI distribution name differs. GitHub Releases are independent of PyPI and can be published with wheel and source-distribution assets while the PyPI name is unresolved.

## Local release checks

```bash
python -m pip install -e ".[dev]"
python -m pytest
ruff check .
python -m build --outdir dist
python -m twine check dist/*
python -m pip install --no-deps --force-reinstall dist/*.whl
python -m codeatlas --version
```

The CI and artifact checks are complete. PyPI publication remains blocked until an available distribution name is selected and its Trusted Publishing project is configured. Do not upload under the existing codeatlas name.
