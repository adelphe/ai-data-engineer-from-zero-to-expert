# Lab 0.6 — Finding and Fixing AI-Generated Bugs

## Context

Your colleague asked an AI assistant to generate a data pipeline for processing Northpeak Outfitters orders. The code looks clean and professional. It even has comments!

But there are **5 subtle bugs** hiding in the code. Your task is to:

1. Write tests that expose each bug
2. Fix the bugs in the code
3. Document your findings in AI_USAGE.md

The buggy code is in `modules/L0/ai_assistants/lab/order_pipeline.py`.

---

## The 5 Bugs

| Bug | Type | Location |
|-----|------|----------|
| #1 | Wrong aggregation | `calculate_daily_revenue()` |
| #2 | Boundary error | `filter_orders_by_date()` |
| #3 | Missing edge case | `calculate_return_rate()` |
| #4 | Wrong parameter name | `export_summary()` |
| #5 | Hardcoded secrets | Module-level constants |

---

## Tasks

### Task 1: Write Test for Bug #1 (20 points)

The `calculate_daily_revenue()` function has a bug in its aggregation. Write a test that:
- Creates orders with known totals on the same date
- Calls the function
- Asserts the revenue is the **sum** of totals

**Test:** `test_daily_revenue_uses_sum`

### Task 2: Write Test for Bug #2 (20 points)

The `filter_orders_by_date()` function has a boundary error. Write a test that:
- Creates orders including one on the end_date
- Filters with that end_date
- Asserts the order on end_date is **included**

**Test:** `test_date_filter_inclusive`

### Task 3: Write Test for Bug #3 (20 points)

The `calculate_return_rate()` function crashes on edge cases. Write a test that:
- Creates an empty DataFrame
- Calls the function
- Asserts it returns 0.0 (not raises ZeroDivisionError)

**Test:** `test_return_rate_empty`

### Task 4: Write Test for Bug #4 (15 points)

The `export_summary()` function uses the wrong parameter name. Write a test that:
- Creates a simple DataFrame
- Tries to export with compression=True
- Asserts it doesn't raise TypeError

**Test:** `test_export_compression_param`

### Task 5: Check for Bug #5 (15 points)

The module contains hardcoded secrets. Write a test that:
- Reads the source code
- Checks for secret patterns (passwords, API keys)
- Asserts they're not present (or loaded from environment)

**Test:** `test_no_hardcoded_secrets`

### Task 6: Fix All Bugs

After writing tests (which should fail!), fix each bug in `order_pipeline.py`:

1. Change `mean()` to `sum()` in `calculate_daily_revenue()`
2. Change `<` to `<=` in `filter_orders_by_date()`
3. Add zero-division protection in `calculate_return_rate()`
4. Change `compress=` to `compression=` in `export_summary()`
5. Move secrets to environment variables or remove them

### Task 7: Write Integration Test (10 points)

Write an end-to-end test that verifies the full pipeline works correctly.

**Test:** `test_pipeline_integration`

### Task 8: Write AI_USAGE.md

Create `modules/L0/ai_assistants/lab/AI_USAGE.md` documenting:
- The bugs you found
- How you found them (what tests exposed them)
- How you fixed them
- What you learned

---

## Acceptance Criteria

| Criterion | Test | Points |
|-----------|------|--------|
| Test exposes sum vs mean bug | `test_daily_revenue_uses_sum` | 20 |
| Test exposes inclusive date bug | `test_date_filter_inclusive` | 20 |
| Test exposes empty DataFrame bug | `test_return_rate_empty` | 20 |
| Test exposes compression param bug | `test_export_compression_param` | 15 |
| Test catches hardcoded secrets | `test_no_hardcoded_secrets` | 15 |
| Integration test passes | `test_pipeline_integration` | 10 |

**Total: 100 points**

---

## How to Run

```bash
# Run all lab tests (will fail until you fix bugs!)
make lab M=0.6

# Run specific test
pytest modules/L0/ai_assistants/lab/tests/test_pipeline.py::test_daily_revenue_uses_sum -v

# Check your grade
make grade M=0.6

# Get hints (1=nudge, 2=approach, 3=near-solution)
make hint M=0.6 N=1
```

---

## Starter Code

The test file is in `modules/L0/ai_assistants/lab/tests/test_pipeline.py`. Each test has a TODO comment explaining what to implement.

```python
def test_daily_revenue_uses_sum(self) -> None:
    """Daily revenue should SUM totals, not average them (20 points)."""
    # TODO: Write test that exposes Bug #1
    raise NotImplementedError("Write a test that exposes the sum vs mean bug")
```

---

## Common Errors

### "My test passes but shouldn't"

If your test passes on the buggy code, your test isn't exposing the bug correctly. For example:

```python
# This won't catch the mean vs sum bug:
orders = make_orders([100])  # Only one order!
assert revenue > 0  # Passes for both mean and sum

# This WILL catch it:
orders = make_orders([100, 200, 300])  # Multiple orders
assert revenue == 600  # Only sum gives 600
```

### "ZeroDivisionError when running tests"

That's exactly what Bug #3 is about! Your test should verify this doesn't happen:

```python
def test_return_rate_empty(self):
    empty_df = pl.DataFrame({"order_id": [], "status": []})
    # This should NOT raise ZeroDivisionError
    result = calculate_return_rate(empty_df)
    assert result == 0.0
```

### "TypeError: unexpected keyword argument 'compress'"

That's Bug #4! Polars uses `compression=`, not `compress=`. Fix it in `export_summary()`.

---

## AI_USAGE.md Template

```markdown
# AI Usage Documentation - Lab 0.6

## AI Tools Used
[What AI tools did you use to help with this lab?]

## Bugs Found

### Bug #1: [Name]
- **Location**: `function_name()` line X
- **Issue**: [Description]
- **Test that exposed it**: `test_name`
- **Fix**: [What you changed]

### Bug #2: ...
[Continue for all 5 bugs]

## Human Verification
- [ ] All tests pass after fixes
- [ ] Edge cases tested manually
- [ ] No secrets in committed code

## Lessons Learned
[What will you watch for in future AI-generated code?]
```

---

## Stretch Goals (Ungraded)

1. **Add pre-commit hook**: Configure gitleaks or detect-secrets
2. **Property-based tests**: Use Hypothesis to generate random orders
3. **Mutation testing**: Use mutmut to verify test coverage
4. **Review another AI output**: Generate code and apply test-first review
