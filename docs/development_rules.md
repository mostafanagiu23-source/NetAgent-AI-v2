
# NetAgent AI - Development Rules

## 1. General Rules
- All team members must follow the agreed project architecture.
- Every module must have a clearly defined responsibility.
- Do not modify another module without coordination.
- Keep the code simple, readable, and maintainable.

## 2. Programming Language
- Python will be used for the initial implementation.
- Use clear and descriptive variable and function names.
- Follow standard Python naming conventions.

## 3. Code Organization
- Application source code must be placed inside the `src/` directory.
- Project documentation must be placed inside the `docs/` directory.
- Each module should be placed in a separate file when appropriate.

## 4. Code Quality
- Avoid unnecessary code duplication.
- Handle possible errors properly.
- Add comments when the logic is not obvious.
- Test each module before integration.

## 5. Module Integration
- Follow the agreed data contracts and function interfaces.
- Do not change shared interfaces without team coordination.
- Report integration problems clearly.

## 6. Git and GitHub Workflow
- The main branch must contain stable project versions.
- Development work should be performed on separate branches.
- Commit messages must describe the changes clearly.
- Review changes before merging them into the main branch.

## 7. Testing
- Test individual modules before integration.
- Test the complete workflow after integration.
- Do not report a feature as working unless it has been tested.

## 8. Security and Safety
- Do not store passwords, API keys, or sensitive credentials in the repository.
- Do not perform automatic network configuration changes.
- Require administrator approval before any configuration change.

## 9. Team Coordination
- Each team member must understand their assigned responsibilities.
- Communicate interface changes before implementation.
- Document important technical decisions.
- The Team Leader coordinates integration and project progress.
