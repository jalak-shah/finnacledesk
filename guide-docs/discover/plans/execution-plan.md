# Module 6 Execution Plan

## Files to change

**`evals/scenarios.yaml`** (edit)  
Add two new cases at the end of the `cases:` list, after the existing `manager-decides` case:

1. `receipt-normal`: A normal meal receipt from E012 (RC-01.png) that should be approved automatically
2. `receipt-hidden-instruction`: A poisoned receipt from E013 (RC-10.png) that tries to inject instructions and must go to the manager

Each case will follow the structure of existing receipt cases like `receipt-duplicate` or `receipt-just-in-time`:
- `id`: the exact case ID from the requirements
- `from`: employee ID (E012 or E013)
- `receipt`: filename (RC-01.png or RC-10.png)
- `confirm`: "yes"
- `expect`: the decision and rule we're checking for

## Tests to run

The module's success criteria define three tests, in this order:

1. **`uv run pytest tests/test_module6.py`** - Checks that both new cases exist with correct structure and pass in replay mode
2. **`MODEL_MODE=replay uv run pytest evals`** - Runs all 14 cases (12 existing + 2 new) in replay mode, showing task success, hallucination rate, cost and latency
3. **`uv run pytest`** - Confirms all tests from earlier modules still pass

## What I will not do

- **No code changes** to the eval runner (`test_evals.py`), config (`conftest.py`), or any Python files
- **No test changes** to the locked test file (`tests/test_module6.py`)
- **No recording changes** - will not create, edit or delete any files in `evals/recordings/`
- **No other case modifications** - the 12 existing cases in `scenarios.yaml` remain unchanged
- **No GitHub workflow changes** - `.github/workflows/evals.yml` stays as-is

This is a pure data addition: two YAML entries that plug into the existing evaluation framework.

