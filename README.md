# zip-ci-2

A Python shopping cart module with a full CI pipeline built for the Zip QA take-home assignment.

## Structure

```
zip-ci-2/
├── .github/workflows/ci.yml   # GitHub Actions CI pipeline
├── src/
│   ├── __init__.py
│   └── shopping_cart.py       # ShoppingCart and Item classes
├── tests/
│   ├── __init__.py
│   └── test_shopping_cart.py  # 34 unit tests
├── conftest.py
├── requirements.txt
├── .flake8
└── .gitignore
```

## Running locally

```bash
pip install -r requirements.txt
pytest tests/ -v --cov=src
```

## CI Pipeline

- **Lint** — flake8 (PEP 8, max line length 100)
- **Test** — pytest with coverage (runs only if Lint passes)
- Triggers on every push and pull request to `main`
