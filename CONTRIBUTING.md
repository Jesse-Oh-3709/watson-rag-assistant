# Contributing to Watson RAG Assistant

Thank you for your interest in contributing to the Watson RAG Assistant! This document provides guidelines and information for contributors.

## 🤝 How to Contribute

### Reporting Issues
- Use the GitHub issue tracker to report bugs
- Include detailed steps to reproduce the issue
- Provide system information (OS, Python version, etc.)
- Include relevant log files or error messages

### Suggesting Features
- Check existing issues to avoid duplicates
- Clearly describe the feature and its benefits
- Consider implementation complexity and maintenance

### Code Contributions

#### Getting Started
1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes
4. Add tests if applicable
5. Ensure all tests pass
6. Submit a pull request

#### Development Setup
```bash
# Clone your fork
git clone https://github.com/your-username/Watson-RAG-Assistant.git
cd Watson-RAG-Assistant

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Set up pre-commit hooks
pre-commit install
```

## 📝 Code Standards

### Python Code Style
- Follow PEP 8 guidelines
- Use Black for code formatting: `black app/ tests/`
- Use flake8 for linting: `flake8 app/ tests/`
- Use mypy for type checking: `mypy app/`

### Documentation
- Add docstrings to all functions and classes
- Update README.md for significant changes
- Include inline comments for complex logic
- Update API documentation when changing endpoints

### Testing
- Write unit tests for new functionality
- Maintain test coverage above 80%
- Use pytest for testing framework
- Mock external dependencies (Watson API calls)

```bash
# Run tests
pytest tests/ -v

# Check coverage
pytest tests/ --cov=app --cov-report=html
```

## 🏗️ Architecture Guidelines

### Adding New Features
1. **Document Processors**: Extend `DocumentProcessor` class
2. **API Endpoints**: Add to `flask_app.py` with proper error handling
3. **Frontend**: Update JavaScript and CSS in static files
4. **Configuration**: Add new settings to `config.py`

### Code Organization
- Keep modules focused and cohesive
- Use dependency injection for testability
- Handle errors gracefully with proper logging
- Follow established patterns in the codebase

### Performance Considerations
- Profile code changes for performance impact
- Consider memory usage with large document sets
- Optimize database queries and vector operations
- Use async patterns where beneficial

## 🧪 Testing Guidelines

### Unit Tests
- Test individual functions and methods
- Mock external dependencies
- Test edge cases and error conditions
- Keep tests fast and independent

### Integration Tests
- Test API endpoints end-to-end
- Test document processing pipeline
- Test Watson integration (with mocking)
- Verify database operations

### Example Test Structure
```python
import pytest
from app.document_processor import DocumentProcessor

class TestDocumentProcessor:
    def setup_method(self):
        self.processor = DocumentProcessor()
    
    def test_extract_text_from_pdf(self):
        # Test implementation
        pass
    
    def test_create_embeddings(self):
        # Test implementation
        pass
```

## 📋 Pull Request Process

### Before Submitting
1. Ensure all tests pass
2. Update documentation
3. Add changelog entry if applicable
4. Rebase on latest main branch
5. Use descriptive commit messages

### PR Description Template
```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Unit tests added/updated
- [ ] Integration tests pass
- [ ] Manual testing completed

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] No new warnings introduced
```

### Review Process
1. Automated checks must pass
2. At least one maintainer review required
3. Address all review feedback
4. Maintain clean commit history

## 🐛 Issue Labels

- `bug`: Something isn't working
- `enhancement`: New feature or request
- `documentation`: Improvements or additions to docs
- `good first issue`: Good for newcomers
- `help wanted`: Extra attention is needed
- `question`: Further information is requested

## 🚀 Release Process

### Version Numbering
We follow [Semantic Versioning](https://semver.org/):
- MAJOR.MINOR.PATCH
- Major: Breaking changes
- Minor: New features (backward compatible)
- Patch: Bug fixes (backward compatible)

### Release Checklist
1. Update version numbers
2. Update CHANGELOG.md
3. Create release branch
4. Test thoroughly
5. Create GitHub release
6. Update Docker images
7. Notify stakeholders

## 📚 Resources

### Documentation
- [IBM watsonx.ai Docs](https://www.ibm.com/docs/en/watsonx-as-a-service)
- [LangChain Documentation](https://python.langchain.com/)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [FAISS Documentation](https://faiss.ai/)

### Development Tools
- [Black Code Formatter](https://black.readthedocs.io/)
- [Flake8 Linter](https://flake8.pycqa.org/)
- [MyPy Type Checker](https://mypy.readthedocs.io/)
- [Pytest Testing](https://docs.pytest.org/)

## 💬 Communication

### Channels
- **GitHub Issues**: Bug reports and feature requests
- **GitHub Discussions**: General questions and ideas
- **Slack**: Real-time chat (if applicable)
- **Email**: Direct contact for sensitive issues

### Guidelines
- Be respectful and inclusive
- Provide constructive feedback
- Help others learn and grow
- Follow the code of conduct

## 🏆 Recognition

Contributors will be recognized in:
- README.md contributors section
- Release notes for significant contributions
- Annual contributor highlights

Thank you for helping make Watson RAG Assistant better! 🎉
