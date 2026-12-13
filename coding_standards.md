# PK Digital Agency - Python Coding Rules

## Naming & Type Hints
Use clear snake_case names for functions and variables. Always include Python type hints on function parameters and return types.

## Error Handling & Guardrails
Validate all inputs early and raise clear ValueError exceptions for invalid data. Never use bare except blocks.

## Testing Rules
Every module must have a matching pytest file named test_<module>.py covering normal cases and edge cases (empty, invalid, boundary values).

## Docstrings & Clean Code
Keep functions small, single-purpose, and add a concise one-line docstring explaining what each function does.