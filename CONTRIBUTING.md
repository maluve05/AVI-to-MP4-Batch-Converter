# Contributing to AVI-to-MP4 Batch Converter

Thank you for your interest in contributing to **AVI-to-MP4-Batch-Converter**! We welcome bug reports, feature suggestions, documentation enhancements, and code contributions.

---

## 📜 Code of Conduct

All contributors and participants are expected to adhere to our [Code of Conduct](CODE_OF_CONDUCT.md). Please read it to ensure a collaborative, respectful, and welcoming environment for everyone.

---

## 🛠️ Getting Started

### 1. Fork and Clone

1. Fork the repository on GitHub: `https://github.com/maluve05/AVI-to-MP4-Batch-Converter`
2. Clone your fork locally:
   ```bash
   git clone https://github.com/<your-username>/AVI-to-MP4-Batch-Converter.git
   cd AVI-to-MP4-Batch-Converter
   ```

### 2. Set Up a Virtual Environment

```bash
python -m venv .venv

# On Windows:
.venv\Scripts\activate

# On macOS / Linux:
source .venv/bin/activate
```

### 3. Install Development Dependencies

```bash
pip install -e ".[dev]"
```

---

## 🧪 Testing

We value high code quality and test coverage. Before submitting a pull request, ensure all tests pass:

### Run unit tests
```bash
python -m unittest discover tests -v
```

### Run tests with Pytest and Coverage
```bash
pytest --cov=src/avi_to_mp4 --cov-report=term-missing
```

### Linting and Type Checking
```bash
ruff check src/ tests/
mypy src/
```

---

## ✍️ Coding Standards

- **Python Version**: Ensure code is compatible with Python 3.8 through 3.14+.
- **Zero Mandatory Dependencies**: The core package must remain operable with standard library Python and FFmpeg. Optional features can use standard library or lazy imports.
- **Type Annotations**: All new functions, methods, and classes should include accurate type hints (`typing` / `dataclasses`).
- **Docstrings**: Use clear Google-style or standard Python docstrings for public APIs.
- **Formatting**: Lines should be formatted cleanly within a 100-character line length limit.

---

## 🔄 Pull Request Process

1. Create a descriptive feature branch:
   ```bash
   git checkout -b feature/my-awesome-improvement
   ```
2. Commit your changes with clear, concise commit messages following conventional standards:
   - `feat: add hardware acceleration support (NVENC/VAAPI)`
   - `fix: handle edge case with unicode file paths`
   - `docs: improve CLI recipe examples`
   - `test: add tests for nested subfolder mirroring`
3. Ensure all tests pass.
4. Push your branch to GitHub:
   ```bash
   git push origin feature/my-awesome-improvement
   ```
5. Open a Pull Request on the main repository against the `main` branch.
6. Fill out the [Pull Request Template](.github/PULL_REQUEST_TEMPLATE.md) with details of what changed and how it was tested.

---

## 💡 Submitting Issues

- **Bug Reports**: Use the [Bug Report Template](.github/ISSUE_TEMPLATE/bug_report.md). Include OS, Python version, FFmpeg version, and reproducible steps or logs.
- **Feature Requests**: Use the [Feature Request Template](.github/ISSUE_TEMPLATE/feature_request.md). Describe the use case and proposed solution.

Thank you for helping make AVI-to-MP4 Batch Converter better!
