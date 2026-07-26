# Contributing to RecruitAI

Thank you for your interest in contributing to RecruitAI! We welcome community contributions, bug fixes, and feature improvements.

---

## 🛠️ How to Contribute

1. **Fork the Repository**: Create your personal fork of the repository on GitHub.
2. **Clone locally**:
   ```bash
   git clone https://github.com/yourusername/recruit-ai.git
   cd recruit-ai
   ```
3. **Create a Feature Branch**:
   ```bash
   git checkout -b feature/amazing-feature
   ```
4. **Make Changes & Test**:
   - Ensure backend unit tests pass: `cd backend && pytest`
   - Ensure frontend build & linter pass: `cd frontend && npm run lint && npm run build`
5. **Commit your changes**:
   ```bash
   git commit -m "feat: add amazing feature"
   ```
6. **Push & Open Pull Request**: Push your branch to GitHub and submit a Pull Request.

---

## 📏 Code Style Guidelines

- **Python**: Follow PEP 8 guidelines and type hints (`mypy` compatible).
- **TypeScript**: Strict typing without `any`. Follow Next.js App Router component guidelines.
- **Commits**: Follow Conventional Commits convention (`feat:`, `fix:`, `docs:`, `test:`).
