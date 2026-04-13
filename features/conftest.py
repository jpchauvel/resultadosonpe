"""
Shared fixtures and configuration for pytest-bdd tests.

This module provides pytest-bdd configuration and shared fixtures.
Step definitions will be implemented in separate test files.
"""


# Auto-discover and load all scenarios from feature files in this
# directory. Step definitions will be linked in dedicated test_*.py
# files using @given, @when, @then decorators
