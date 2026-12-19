# Repository notes

- This is a small, dependency-free Python 3.14 project (`.python-version`, `pyproject.toml`); use `uv` to run it.
- Run the interactive game from the repository root with `uv run python src/index.py`. `src/index.py` is the entrypoint; its sibling modules use direct imports.
- Game flow is in `src/kps_peli.py`; scoring is in `src/tuomari.py`; AI strategies are in `src/tekoaly.py` and `src/tekoaly_parannettu.py`.
- No test suite or lint/typecheck configuration is present in this project; don't assume a pytest or lint command is available.
- This project is part of a larger repository containing multiple exercise projects. Do not edit other projects.
- Reuse existing code, do not rewrite game logic.
- Note that names are in Finnish.