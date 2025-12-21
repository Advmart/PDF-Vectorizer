# CurvePDF

Convert PDF text to vector curves for seamless editing in Adobe Illustrator.

## Overview

CurvePDF is a tool designed for designers who need to edit PDFs (especially from Canva) in Adobe Illustrator without font compatibility issues. It converts embedded fonts to vector curves/outlines, eliminating font dependencies.

## Problem

When you export a PDF from Canva with custom fonts and try to edit it in Illustrator, you often encounter:
- Missing font warnings
- Text rendering incorrectly
- Need to install specific fonts

## Solution

CurvePDF converts all text to vector curves (outlines), so the PDF can be edited in Illustrator without any font dependencies. The visual appearance remains identical, but the text is now made of editable vector paths.

## Features

- **Font to Curves Conversion**: Converts embedded fonts to vector outlines
- **Illustrator Compatible**: Output PDFs work seamlessly in Adobe Illustrator
- **Clean Architecture**: Built with hexagonal architecture for maintainability
- **Test-Driven Development**: 92% test coverage, 69+ passing tests
- **Formal Specification**: Based on rigorous mathematical axioms

## Requirements

- Python 3.11+
- Ghostscript (must be installed and available in PATH)

### Installing Ghostscript

**Windows:**
```bash
# Download from: https://www.ghostscript.com/download/gsdnld.html
# Or use Chocolatey:
choco install ghostscript
```

**Linux:**
```bash
sudo apt-get install ghostscript  # Debian/Ubuntu
sudo yum install ghostscript      # RedHat/CentOS
```

**macOS:**
```bash
brew install ghostscript
```

## Installation

```bash
# Clone the repository
git clone https://github.com/sergioatanacio/CurvePDF.git
cd CurvePDF

# Install dependencies
pip install -r requirements.txt

# For development (includes testing tools)
pip install -r requirements-dev.txt
```

## Usage

### Command Line (coming soon)

```bash
python -m src.main input.pdf output.pdf
```

### Python API

```python
from pathlib import Path
from src.application.use_cases.outline_pdf import OutlinePDFUseCase
from src.application.dto.outline_request import OutlineRequest
from src.domain.services.outline_service import OutlineService
from src.infrastructure.ghostscript.adapter import GhostscriptAdapter
from src.infrastructure.repositories.in_memory_job_repo import InMemoryJobRepository

# Set up the system
adapter = GhostscriptAdapter()
service = OutlineService(pdf_processor=adapter)
repository = InMemoryJobRepository()
use_case = OutlinePDFUseCase(service, repository)

# Execute outline operation
request = OutlineRequest(
    input_path="canva_design.pdf",
    output_path="canva_outlined.pdf"
)

response = use_case.execute(request)

if response.success:
    print(f"Success! Output: {response.output_path}")
else:
    print(f"Error: {response.error_message}")
```

## Architecture

CurvePDF follows **Hexagonal Architecture** (Ports and Adapters):

```
┌─────────────────────────────────────────────┐
│           Presentation Layer                │
│         (tkinter UI - coming soon)          │
└─────────────────┬───────────────────────────┘
                  │
┌─────────────────▼───────────────────────────┐
│          Application Layer                  │
│    (Use Cases, DTOs, Orchestration)         │
│  - OutlinePDFUseCase                        │
│  - OutlineRequest/Response                  │
└─────────────────┬───────────────────────────┘
                  │
┌─────────────────▼───────────────────────────┐
│            Domain Layer                     │
│      (Business Logic, Entities)             │
│  - Job (state machine)                      │
│  - PDF (properties)                         │
│  - OutlineService (orchestration)           │
│  - Ports (interfaces)                       │
└─────────────────┬───────────────────────────┘
                  │
┌─────────────────▼───────────────────────────┐
│        Infrastructure Layer                 │
│    (External Dependencies, Adapters)        │
│  - GhostscriptAdapter                       │
│  - InMemoryJobRepository                    │
└─────────────────────────────────────────────┘
```

### Key Design Principles

1. **Dependency Inversion**: Domain defines interfaces (ports), infrastructure implements them
2. **Single Responsibility**: Each layer has one clear purpose
3. **Testability**: All components are unit-testable with mocks
4. **Clean Separation**: Business logic is independent of external tools

## Testing

CurvePDF has comprehensive test coverage:

```bash
# Run all tests
pytest

# Run with coverage report
pytest --cov=src --cov-report=html

# Run only unit tests
pytest tests/unit/

# Run acceptance tests (requires Ghostscript + sample PDF)
pytest tests/acceptance/ -m acceptance

# Run specific test file
pytest tests/unit/domain/test_job_model.py -v
```

### Test Statistics

- **Total Tests**: 69+
- **Coverage**: 92%
- **Test Types**:
  - Unit tests (domain, application, infrastructure)
  - Integration tests (with real Ghostscript)
  - Acceptance tests (formal axiom validation)

## Formal Specification

CurvePDF is built on a formal mathematical specification (see `prompt.qmd`). Key axioms:

### Axiom A7: Outline Operation
```
∀j,t: (op(j)=Outline ∧ σ(j,t)=Completed) →
      (TextOutlined(output) ∧ IllustratorEditable(output))
```
*"When an outline operation completes, the output has text as curves and is Illustrator-editable"*

### Axiom A8: Font Elimination
```
∀j,t: (op(j)=Outline ∧ σ(j,t)=Completed) →
      (EmbedsFonts(input) → TextOutlined(output))
```
*"If the input has embedded fonts, the output converts them to curves"*

## Development

### Project Structure

```
CurvePDF/
├── src/
│   ├── domain/           # Business logic
│   ├── application/      # Use cases
│   ├── infrastructure/   # External adapters
│   └── presentation/     # UI (coming soon)
├── tests/
│   ├── unit/            # Unit tests
│   ├── integration/     # Integration tests
│   └── acceptance/      # Axiom validation
├── docs/                # GitHub Pages (coming soon)
└── scripts/             # Build scripts
```

### Running Tests During Development

```bash
# Watch mode (run tests on file change)
pytest-watch

# Run tests in parallel
pytest -n auto

# Run only failed tests
pytest --lf
```

### Code Quality

```bash
# Format code
black src/ tests/

# Lint
flake8 src/ tests/

# Type checking
mypy src/
```

## Roadmap

- [x] Domain models (PDF, Job, Result)
- [x] Domain services (OutlineService)
- [x] Ghostscript adapter
- [x] Application use cases
- [x] Formal axiom validation
- [ ] tkinter GUI
- [ ] Windows .exe packaging
- [ ] GitHub Pages documentation
- [ ] Additional operations (Merge, Split, Reorder)

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Write tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## License

MIT License - See LICENSE file for details

## Credits

Built with Test-Driven Development (TDD) and hexagonal architecture principles.

Powered by [Ghostscript](https://www.ghostscript.com/).

## Support

For issues or questions:
- GitHub Issues: https://github.com/sergioatanacio/CurvePDF/issues
- Documentation: Coming soon on GitHub Pages

---

**Note**: This project was developed following rigorous TDD methodology with 100% Red-Green-Refactor cycles.
