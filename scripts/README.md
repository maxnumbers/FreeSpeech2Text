# Scripts Directory

Helper scripts for development and testing.

## Available Scripts

### `run_tests.bat`

Runs the test suite locally with coverage reporting.

**Usage:**
```bash
scripts\run_tests.bat
```

**What it does:**
- Activates virtual environment
- Runs pytest with coverage
- Generates HTML coverage report
- Creates JUnit XML for CI

**Output:**
- Console: Test results and coverage summary
- `htmlcov/index.html`: Interactive coverage report
- `test-results.xml`: JUnit format for Jenkins

This script mimics what Jenkins will do, so you can test locally before committing.

## Adding More Scripts

Good candidates for scripts:
- `build_local.bat` - Build .exe locally
- `clean.bat` - Remove build artifacts
- `setup_dev.bat` - Set up development environment
- `format_code.bat` - Auto-format with black
