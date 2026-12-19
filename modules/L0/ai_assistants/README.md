# 0.6 — Working with AI Coding Assistants

**Level:** L0 Onboarding | **Type:** Debug/Review | **Time:** 3–4 hours | **Prereqs:** 0.2 Python for Data Engineering
**Competencies:** Code review, testing, AI-assisted development | **Foundations:** F2 (Data Quality), F7 (Observability)

---

## Learning Objectives

By the end of this module you will be able to:

1. Identify common failure patterns in AI-generated code
2. Write tests that expose subtle bugs before they reach production
3. Review code changes systematically using test-first methodology
4. Practice secrets hygiene when using AI assistants
5. Document AI usage appropriately for your team and projects

---

## The Problem

Month six at Northpeak Outfitters. Your team has adopted AI coding assistants. Everyone loves them—code appears like magic! But strange things are happening in production.

Last week, an AI-generated data pipeline calculated daily revenue. It looked perfect. Clean code, good comments, even had tests. But something was off: the numbers were too low.

After hours of debugging, you found it: the AI wrote `mean()` instead of `sum()`. Revenue per day was being averaged, not totaled. The code was syntactically correct, semantically plausible, and completely wrong.

This week, the same pipeline crashed in production. A query filtered orders by date range, but orders on the last day were missing. The AI wrote `<` instead of `<=`. An off-by-one error hidden in plain sight.

A 2024 survey by GitClear found that **41% of code accepted from AI assistants** contains at least one functional error. These aren't syntax errors caught by linters—they're semantic mistakes that compile, run, and produce wrong results.

The AI assistant writes confidently. It doesn't say "I'm guessing" or "this might be wrong." It presents plausible-but-incorrect code with the same certainty as correct code. Your job is to be the safety net.

---

## The Concept

AI coding assistants are powerful tools—but they're tools, not colleagues. Understanding their failure modes helps you use them safely.

### How AI Assistants Help

AI assistants excel at:
- **Boilerplate code**: Standard patterns you've written a hundred times
- **API exploration**: "Show me how to read a CSV with Polars"
- **Translation**: "Convert this Python 2 code to Python 3"
- **Explanation**: "What does this regex do?"
- **First drafts**: Getting something on the screen to iterate on

### How AI Assistants Fail

#### Hallucinated APIs

The AI was trained on code from before the library was updated. It confidently suggests:

```python
# AI suggests this (wrong):
df.to_csv(path, compress="gzip")

# Actual API:
df.write_csv(path, compression="gzip")
```

The function name changed. The parameter name changed. The AI doesn't know.

#### Plausible-But-Wrong Logic

The AI sees patterns, not meaning:

```python
# AI generates:
def calculate_revenue(orders):
    return orders["total"].mean()  # Looks like aggregation!


# Correct code:
def calculate_revenue(orders):
    return orders["total"].sum()  # Revenue is a sum, not an average
```

Both are valid aggregations. The AI picked one. It had no concept of "revenue."

#### Silent Edge Cases

The AI optimizes for the common case:

```python
# AI generates:
def return_rate(orders):
    return orders.filter(status="returned").count() / orders.count()


# What happens with zero orders? ZeroDivisionError!
```

Edge cases require understanding the domain. The AI doesn't know that empty DataFrames happen in real systems.

#### Off-By-One Errors

Boundaries are tricky for humans and AI:

```python
# AI generates (filtering "up to end_date"):
orders.filter(order_date < end_date)

# Should be (inclusive):
orders.filter(order_date <= end_date)
```

The AI saw examples of both patterns. It picked one. It didn't understand your requirement.

#### Security Blindness

The AI includes patterns from its training data:

```python
# AI generates this in a code comment:
# API_KEY = "sk_live_12345..."  # TODO: move to env var

# Or worse, in actual code:
DATABASE_URL = "postgresql://admin:secret123@db.internal/prod"
```

It saw this pattern in thousands of examples. It doesn't understand secrets.

```mermaid
flowchart TD
    subgraph ai["AI Assistant"]
        A[Sees code patterns]
        B[Generates plausible code]
        C[No semantic understanding]
    end

    subgraph output["AI Output"]
        D[Syntactically correct]
        E[Semantically plausible]
        F[May be wrong!]
    end

    subgraph you["Your Job"]
        G[Test before trusting]
        H[Review for domain logic]
        I[Check edge cases]
        J[Scan for secrets]
    end

    A --> B --> C
    C --> D --> E --> F
    F --> G --> H --> I --> J
```

### The Test-First Review Pattern

Don't review AI code by reading it. Review it by testing it.

**Step 1: Write tests BEFORE looking at the generated code**

What should this function do? Write a test for that:

```python
def test_daily_revenue_sums_totals():
    orders = make_orders([100, 200, 300])  # Total = 600
    result = calculate_daily_revenue(orders)
    assert result["revenue"] == 600  # Not 200!
```

**Step 2: Run the AI code against your tests**

Your tests expose bugs before the code reaches production. The AI code either passes or fails. No ambiguity.

**Step 3: Fix failures, then read the code**

Now you read the code with specific questions: "Why did it fail my test for empty DataFrames?" You'll find the bug faster.

### Secrets Hygiene

AI assistants can leak secrets in several ways:

1. **Training data contamination**: The AI learned from public repos with accidentally committed secrets
2. **Autocomplete suggestions**: It suggests patterns like `API_KEY = "..."` as boilerplate
3. **Copy-paste errors**: You ask it to modify code that contains secrets

**Rules for AI-assisted development:**

| Rule | Why |
|------|-----|
| Never paste real secrets into AI prompts | Prompts may be logged or used for training |
| Scan generated code for secret patterns | The AI might include examples from training |
| Use `.env.example` with fake values | Gives the AI context without exposing secrets |
| Run pre-commit hooks with secret detection | Automated safety net |

### The AI_USAGE.md Pattern

For graded work and team projects, document AI usage:

```markdown
# AI Usage Documentation

## Module: 0.6 Lab - Order Pipeline

### AI Tools Used
- Claude (via IDE integration)
- GitHub Copilot

### Generated Code
- `order_pipeline.py`: Initial scaffold generated by AI
- `test_pipeline.py`: Test structure suggested by AI, assertions written by me

### Human Modifications
1. Fixed mean() → sum() in calculate_daily_revenue
2. Fixed date boundary condition < → <=
3. Added zero-division check in calculate_return_rate
4. Corrected compression parameter name
5. Moved secrets to environment variables

### How I Verified
- All tests pass
- Manually tested with edge cases (empty DataFrame, boundary dates)
- Ran secret scanner, no issues

### Learning
AI-generated aggregation chose wrong function. Will be more careful
to verify semantic correctness of statistical operations.
```

---

## Build It

There's no "Build It" section for this module. Instead, you'll review and fix existing AI-generated code in the lab.

---

## Use It

Here's how to apply test-first review in practice:

```bash
# 1. Generate code with AI
# "Write a function to filter orders by date range (inclusive)"

# 2. BEFORE accepting, write your test
cat > test_my_requirement.py << 'EOF'
def test_date_filter_includes_end_date():
    """The filter should include orders ON the end_date."""
    orders = make_test_orders([
        ("2024-01-14", 100),
        ("2024-01-15", 200),  # This is end_date
        ("2024-01-16", 300),
    ])

    result = filter_orders_by_date(
        orders,
        start_date=date(2024, 1, 14),
        end_date=date(2024, 1, 15),
    )

    # MUST include the order on 2024-01-15
    assert len(result) == 2
EOF

# 3. Paste the AI code and run tests
pytest test_my_requirement.py -v

# 4. If it fails, you found a bug before it hit production!
```

---

## Ship It

This module doesn't add code to `aide/`. Instead, it establishes practices:

```
docs/
├── ai-usage-template.md   # Template for AI_USAGE.md
├── code-review-checklist.md  # Checklist for reviewing AI code
└── ...

modules/L0/ai_assistants/
├── README.md              # This lesson
├── LAB.md                 # Find and fix 5 bugs
├── lab/
│   ├── order_pipeline.py  # Buggy AI-generated code
│   └── tests/             # Your tests go here
└── ...
```

**What we learned:**
- Test-first review methodology
- Common AI code failure patterns
- Secrets hygiene practices
- AI usage documentation

**Used by all future modules:**
- Every lab can optionally use AI assistance
- Document usage in AI_USAGE.md
- Apply test-first review to AI suggestions

---

## Failure Modes & Debugging

### "The AI code looks correct but gives wrong results"

**Symptom:** Code runs without errors but produces incorrect output.

**Cause:** Semantic errors—code that's syntactically valid but logically wrong.

**Fix:** Write tests based on expected behavior, not code review. Test edge cases explicitly.

**Foundation broken:** F2 (Data Quality) — Garbage out from plausible-looking code.

### "I can't tell if the AI is right"

**Symptom:** You're unsure if the generated code is correct.

**Cause:** You're trying to verify code by reading it.

**Fix:** Write a test first. If you can't write a test, you don't understand the requirement.

**Foundation broken:** F7 (Observability) — Can't observe correctness without tests.

### "Secret accidentally committed"

**Symptom:** Git history contains API keys or passwords.

**Cause:** AI generated code with secrets, or you pasted secrets into prompt.

**Fix:** Rotate the secret immediately. Use `git filter-branch` or BFG to remove from history. Add pre-commit secret scanner.

**Foundation broken:** F4 (Access Control) — Secrets exposed equals access compromised.

### "AI suggested deprecated API"

**Symptom:** Code uses functions that no longer exist or have changed.

**Cause:** AI trained on old documentation or code.

**Fix:** Always verify against current library documentation. Use IDE autocompletion to check actual API signatures.

**Foundation broken:** F5 (Lineage) — Unknown model training date = unknown API versions.

---

## Going Deeper

### AI Coding Assistant Best Practices

1. **Use AI for exploration, not production**: Great for learning APIs, bad for final code
2. **Treat AI output as a draft**: Always review, test, and refine
3. **Provide context**: Better prompts lead to better code
4. **Keep humans in the loop**: You're responsible for shipped code

### Advanced Review Techniques

**Mutation testing**: Automatically inject bugs to verify test coverage catches them:

```python
# Original
def calculate_revenue(orders):
    return orders["total"].sum()


# Mutant (should fail your tests!)
def calculate_revenue(orders):
    return orders["total"].mean()  # Mutation


# If tests pass with the mutant, your tests are weak
```

**Property-based testing**: Generate random inputs to find edge cases:

```python
from hypothesis import given, strategies as st


@given(st.lists(st.floats(min_value=0, max_value=10000)))
def test_revenue_is_sum(totals):
    orders = make_orders(totals)
    result = calculate_daily_revenue(orders)
    assert result["revenue"] == sum(totals)
```

---

## Lab

See [LAB.md](./LAB.md) for the hands-on exercise.

**Commands:**
- `make lab M=0.6` — Run lab tests
- `make grade M=0.6` — Grade your solution
- `make hint M=0.6 N=1` — Get a hint (tier 1-3)
- `make checkpoint M=0.6` — Install reference code

---

## Exercises

See [exercises.md](./exercises.md) for additional practice.

---

## Check Yourself

See [quiz.md](./quiz.md) for self-assessment questions.

---

## Key Terms

| Term | What people say | Precise definition |
|------|-----------------|-------------------|
| **Hallucinated API** | "It made up a function" | Generated code uses functions or parameters that don't exist in the actual library version. |
| **Test-first review** | "Write tests before accepting" | Review methodology where you write tests for expected behavior before examining AI-generated code. |
| **Semantic error** | "Wrong logic" | Code that is syntactically correct but doesn't match intended behavior. Compiles and runs but produces wrong results. |
| **Secrets hygiene** | "Don't leak keys" | Practices for handling credentials: use environment variables, run secret scanners, never paste secrets into prompts. |
| **AI_USAGE.md** | "Document what AI did" | File documenting how AI was used: what was generated, what was modified, how it was verified. |

---

## Further Reading

1. [Is AI-Generated Code Safe?](https://www.cs.columbia.edu/~suman/docs/ai-code-safety.pdf) — Columbia research on AI code vulnerabilities
2. [GitHub Copilot Study](https://arxiv.org/abs/2302.06590) — Study on productivity and code quality with AI assistants
3. [OWASP AI Security](https://owasp.org/www-project-top-10-for-large-language-model-applications/) — Security risks in LLM applications
4. [pre-commit](https://pre-commit.com/) — Tool for managing pre-commit hooks including secret scanners
5. [gitleaks](https://github.com/gitleaks/gitleaks) — Secret scanner for git repositories
