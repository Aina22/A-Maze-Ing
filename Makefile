PYTHON = python3
PACKAGE_MANAGER = pip
VENV_DIR = .venv
VENV_PYTHON = $(VENV_DIR)/bin/python
VENV_PIP = $(VENV_DIR)/bin/pip

DEPENDENCIES = requirements.txt
MAIN = a_maze_ing.py

install:
	$(PYTHON) -m venv $(VENV_DIR)
	$(VENV_PIP) install --upgrade pip
	$(VENV_PIP) install -r $(DEPENDENCIES)
	$(VENV_PIP) install lib/mlx-2.2-py3-ubuntu-any.whl --force-reinstall

run:
	$(VENV_PYTHON) $(MAIN)

debug:
	$(VENV_PYTHON) -m pdb $(MAIN)

clean:
	$(RM) -r $(VENV_DIR)
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".coverage" -delete 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type f -name ".coverage" -delete 2>/dev/null || true
	$(RM) -r $(VENV_DIR)
	$(RM) maze.txt

lint:
	$(PYTHON) -m flake8 . --exclude=$(VENV_DIR)
	$(PYTHON) -m mypy . --exclude=$(VENV_DIR) --warn-return-any --warn-unused-ignores --ignore-missing-imports

lint-strict:
	$(PYTHON) -m flake8 . --exclude=$(VENV_DIR)
	$(PYTHON) -m mypy . --exclude=$(VENV_DIR) --strict

freeze:
	$(PACKAGE_MANAGER) freeze > requirements.txt

.PHONY: install run debug clean lint lint-strict freeze