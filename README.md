# get_dist_info
[![coverage](https://img.shields.io/badge/coverage-100%-green)](./coverage_state.json)
![versions](https://img.shields.io/badge/python-3.11+-blue)
[![license](https://img.shields.io/badge/license-MIT-green)](./LICENSE)

Get package distribution information from installed distributions.

This project exposes a simple CLI and Python function to inspect package distribution information.

It returns distribution information for installed packages, and reports a clear error for packages that are not installed. It also rejects standard-library and builtin modules, which do not expose package distribution information.:

## Requirements
- pydantic = "^2.13.4"

## Installation

Clone the repository and install the package:

```bash
pip install .
```
## Usage Examples

### CLI

CLI usage is straightforward. Simply provide the package name as an argument:

```bash
package_metadata pytest
```
Check -h or --help for more options.

### Python API

```python
from get_dist_info import get_dist

result = get_dist("pytest")
if result.success:
    print(result.dist.metadata["Name"])
else:
    print(result.error)
```

Example output includes metadata fields plus:

- `origin`
- `entry_points`

## Notes
The CLI accepts an optional `--export` flag to export the distribution information to a file in the current directory to a md file named
`{package_name}_{package_version}_dist_info.md`. The exported file includes all the metadata fields, origin, and entry points in a markdown format.

## Development
Feel free to contribute! Fork the repository, make your changes, and submit a pull request.

Run the following commands to set up pre-commit hooks for code quality and security checks and to check for any secrets in the codebase before committing.

```bash
pre-commit install
detect-secrets scan > .secrets.baseline
```

### Additional Requirements
- pytest = "^9.0.2"
- detect-secrets = "^1.5.0"
- pytest-cov = "^7.0.0"
- pre-commit = "^4.5.1"

### Running Tests
To run tests, use pytest with coverage:

```bash
pytest --cov --cov-report=html
```
