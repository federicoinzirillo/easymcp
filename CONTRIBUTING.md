# Contributing to Dynamic MCP OpenAPI Server

First off, thank you for considering contributing! 🎉

## 🤝 Code of Conduct

Be respectful, constructive, and professional.

## 🐛 Found a Bug?

- **Check existing issues** first
- **Create an issue** with:
  - Clear description
  - Steps to reproduce
  - Expected vs actual behavior
  - Environment details (Python version, OS, etc.)

## 💡 Feature Requests

- Open an issue with the `enhancement` label
- Describe the use case and benefits
- Discuss before implementing

## 🔧 Pull Requests

### Setup Development Environment

```bash
# Fork and clone
git clone https://github.com/YOUR_USERNAME/fastmcp.git
cd fastmcp

# Install dependencies
uv sync --dev

# Create a branch
git checkout -b feature/my-feature
```

### Development Workflow

```bash
# Make changes

# Format code
python dev.py format

# Run linting
python dev.py lint

# Run tests
python dev.py test

# Type checking
python dev.py typecheck
```

### Commit Guidelines

Use conventional commits:
- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation only
- `refactor:` Code refactoring
- `test:` Adding tests
- `chore:` Maintenance tasks

Example:
```
feat: add support for OpenAPI 3.1

- Parse OpenAPI 3.1 specs
- Handle new webhook syntax
- Update tests
```

### Pull Request Process

1. **Update documentation** if needed
2. **Add tests** for new features
3. **Ensure all checks pass** (lint, test, type check)
4. **Update CHANGELOG** if applicable
5. **Request review** from maintainers

## 📝 Code Style

- Follow **PEP 8** (enforced by ruff)
- Use **type hints** everywhere
- Write **docstrings** for public APIs
- Keep functions **small and focused**
- Use **async/await** where appropriate

Example:
```python
async def load_spec(
    name: str,
    source: str,
    base_url: str | None = None,
) -> OpenAPISpec:
    """Load an OpenAPI specification.
    
    Args:
        name: Unique identifier for the spec
        source: URL or file path to the spec
        base_url: Optional base URL override
        
    Returns:
        Loaded OpenAPI specification
        
    Raises:
        ValueError: If spec cannot be loaded
    """
    # Implementation
```

## 🧪 Testing

- Write tests for **new features**
- Maintain **test coverage** above 80%
- Use **pytest** fixtures
- Test both **success and error** cases

```python
def test_load_spec_from_file(manager: OpenAPIManager) -> None:
    """Test loading spec from local file."""
    spec = manager.load_spec("test", "specs/test.yaml")
    assert spec.name == "test"
    assert "paths" in spec.spec_data
```

## 📚 Documentation

- Update **README** for user-facing changes
- Update **ARCHITECTURE** for design changes
- Add **examples** for new features
- Keep **docstrings** current

## 🎯 Priority Areas

We especially welcome contributions in:

- **🌐 Additional transport protocols**
- **🔐 Authentication/authorization**
- **📊 Observability** (metrics, tracing)
- **🧪 More tests** and examples
- **📖 Documentation** improvements
- **🐛 Bug fixes**

## ❓ Questions?

- Open a **discussion** on GitHub
- Tag with `question` label
- Check **existing documentation** first

## 🙏 Thank You!

Every contribution makes this project better! 🚀

---

**Happy coding!** 💻
