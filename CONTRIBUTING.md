# Contributing to Content Recommendation System

Thank you for your interest in contributing! Here's how you can help.

## Getting Started

1. **Fork the repository**
   ```bash
   # Click the Fork button on GitHub
   ```

2. **Clone your fork**
   ```bash
   git clone https://github.com/yourusername/ContentRecommendationSystem.git
   cd ContentRecommendationSystem
   ```

3. **Create a new branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

4. **Set up development environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # or venv\Scripts\activate on Windows
   pip install -r requirements-dev.txt
   ```

## Development Guidelines

### Code Style
- Follow PEP 8
- Use descriptive variable names
- Write docstrings for all functions
- Keep functions focused and concise

### Testing
```bash
# Run tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src
```

### Commit Messages
- Use clear, descriptive commit messages
- Start with a verb (Add, Fix, Update, etc.)
- Example: `Add batch recommendation support`

### Pull Request Process
1. Ensure all tests pass locally
2. Update documentation if needed
3. Push to your fork
4. Create a Pull Request with:
   - Clear description of changes
   - Reference to any related issues
   - Screenshots/examples if applicable

## Areas for Contribution

### Code Contributions
- [ ] Performance optimizations
- [ ] Additional recommendation algorithms
- [ ] Enhanced error handling
- [ ] Code refactoring
- [ ] Test coverage improvements

### Documentation
- [ ] Tutorial improvements
- [ ] API documentation
- [ ] Example scripts
- [ ] Troubleshooting guides

### Feature Requests
- Collaborative filtering
- User preference learning
- Image-based recommendations
- Mobile app integration

## Reporting Issues

When reporting issues, please include:
- Clear description of the problem
- Steps to reproduce
- Expected vs actual behavior
- Environment details (OS, Python version, etc.)
- Error messages/logs

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

Thank you for contributing! 🙏
