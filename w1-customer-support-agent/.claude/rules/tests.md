---
paths:
  - "tests/**/*.py"
---
# Writing tests

- pytest, plain functions, no classes. Mark every test file with its module: `pytestmark = pytest.mark.mN`.
- Use the helpers in `tests/conftest.py`: `call(tool, **args)` and `verify(email, order_id)`.
  A fresh case (state and ledger) is created automatically before each test.
- Unit tests never call the model. Use the FakeClient pattern from `tests/test_m3_loop.py` for loop tests.
- Assert on behavior and error categories (`errorCategory`, `isRetryable`), not on exact message wording.
