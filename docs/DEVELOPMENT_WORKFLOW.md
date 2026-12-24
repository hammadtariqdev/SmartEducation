# Development Workflow

## 1. Development Principles

- Build small, verifiable increments.
- Keep domain responsibilities separated.
- Prefer readable code over clever abstractions.
- Avoid duplicating business logic.
- Validate inputs at system boundaries.
- Add tests for important behavior.
- Keep documentation synchronized with actual implementation.

## 2. Git Branching

Recommended branches:

- main: stable, demonstrable code.
- develop: integration branch when needed.
- feature/<name>: isolated development.

For the short initial deadline, avoid unnecessary branching overhead.

## 3. Commit Convention

Use descriptive commit messages:

- docs: establish project documentation
- chore: configure development environment
- feat: add student authentication
- fix: correct academic calculation
- test: add analytics tests
- refactor: reorganize application services

## 4. Implementation Cycle

1. Identify a requirement.
2. Review architecture and relevant decisions.
3. Implement a small vertical slice.
4. Run formatting and tests.
5. Verify manually where appropriate.
6. Update documentation and traceability.
7. Commit the milestone.

## 5. Code Organization

Keep views thin. Put business logic in services and reusable functionality in dedicated modules.

Do not train models during ordinary HTTP requests. Use pre-trained/saved model artifacts for application inference.

## 6. Environment and Secrets

- Use .venv.
- Keep secrets in environment variables.
- Do not commit local databases, API keys or private datasets.
- Maintain requirements.txt.
- Document required environment variables.

## 7. Completion Criteria

A feature is complete only when its expected behavior is implemented, tested, and its relevant documentation is updated.
