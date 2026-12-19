# Exercises — Module 0.6

## Exercise 1: Spot the Bug (Easy)

An AI generated this code to calculate the discount percentage. What's wrong?

```python
def calculate_discount_percent(original_price: float, sale_price: float) -> float:
    """Calculate the discount percentage."""
    discount = original_price - sale_price
    return discount / sale_price * 100  # Bug here!
```

**Task:**
1. Identify the bug
2. Write a test that exposes it
3. Fix the code

**Expected:**
- If original = 100, sale = 80, discount should be 20%
- The buggy code returns 25%

---

## Exercise 2: Hallucinated API (Medium)

An AI generated this code to read a JSON file with Polars:

```python
import polars as pl


def load_config(path: str) -> dict:
    """Load configuration from JSON file."""
    return pl.read_json(path).to_dict()  # What's wrong?
```

**Task:**
1. Check the Polars documentation for `read_json`
2. What does it actually return?
3. How should you read a JSON config file?

**Hint:** Polars `read_json` is for JSON Lines format (one JSON object per line), not regular JSON files.

---

## Exercise 3: Secret Scanner (Medium)

Write a function that scans a Python file for potential hardcoded secrets:

```python
def find_secrets(file_path: Path) -> list[tuple[int, str]]:
    """Scan a Python file for potential secrets.

    Returns list of (line_number, description) for each potential secret.
    """
    # Patterns to look for:
    # - API keys: api_key = "...", API_KEY = "..."
    # - Passwords: password = "...", secret = "..."
    # - Connection strings: postgresql://user:pass@...
    # - AWS keys: AKIA..., aws_secret_access_key
```

**Task:** Implement the function and test it on `order_pipeline.py`.

---

## Exercise 4: Review AI Code (Hard)

Here's AI-generated code for calculating inventory value. Find all the bugs:

```python
def calculate_inventory_value(products: pl.DataFrame) -> dict:
    """Calculate total inventory value by category.

    Args:
        products: DataFrame with columns: product_id, category, price, stock

    Returns:
        Dict mapping category to total value (price * stock)
    """
    # Group by category and sum values
    result = products.groupby("category").agg(
        [(pl.col("price") * pl.col("stock")).sum().alias("total_value")]
    )

    # Convert to dict
    return dict(zip(result["category"], result["total_value"]))
```

**Task:**
1. Find at least 3 issues
2. Write tests for each
3. Fix the code

**Hints:**
- API issue: Check Polars docs for `groupby` vs `group_by`
- Edge case: What if stock is None/null?
- Type issue: What type does `.sum()` return?
