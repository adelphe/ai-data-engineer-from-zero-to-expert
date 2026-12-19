# Exercises — Module 0.5

## Exercise 1: Token Counting (Easy)

Different tokenizers produce different token counts for the same text. This affects API costs and context limits.

**Task:** Given the text below, estimate the token count range (minimum to maximum) across different tokenizers.

```
"Northpeak Outfitters offers premium outdoor gear for hiking, camping, and climbing enthusiasts."
```

Hints:
- Most English words are 1-2 tokens
- Compound words like "Outfitters" might be split
- Punctuation is often a separate token

**Expected output:** Estimate a range (e.g., "15-25 tokens")

---

## Exercise 2: Semantic Clustering (Medium)

Given these FAQ questions, group them into semantic clusters:

1. "How long does shipping take?"
2. "What is your return policy?"
3. "When will my order arrive?"
4. "Can I exchange an item?"
5. "Do you ship internationally?"
6. "How do I track my package?"
7. "How do I request a refund?"
8. "What carriers do you use?"

**Task:** Identify 2-3 clusters and explain why each question belongs to its cluster.

**Expected output:**
```
Cluster A (Shipping/Delivery): [1, 3, 5, 6, 8]
  - All about getting items to customers

Cluster B (Returns/Refunds): [2, 4, 7]
  - All about returning items or getting money back
```

---

## Exercise 3: Similarity Edge Cases (Medium)

Consider these pairs. Predict the cosine similarity category (high/medium/low) and explain why:

1. "tent" vs "camping tent"
2. "running shoes" vs "hiking boots"
3. "waterproof jacket" vs "rain protection"
4. "free shipping" vs "free returns"
5. "password reset" vs "forgot password"

**Task:** For each pair, predict the similarity and explain your reasoning.

---

## Exercise 4: Data Quality Impact (Hard)

An FAQ system is returning poor results. Investigate these potential causes:

```python
faqs = [
    {"question": "", "answer": "Yes, we offer free shipping over €75"},  # Empty question
    {"question": "Shipping?", "answer": ""},  # Empty answer
    {"question": "HOW LONG SHIPPING TAKE???", "answer": "5-7 days"},  # Poor formatting
    {
        "question": "What is your return policy?",
        "answer": "What is your return policy?",
    },  # Question repeated as answer
]
```

**Task:**
1. Explain how each defect would affect embedding-based search
2. Write a function `validate_faq(faq: dict) -> list[str]` that returns a list of issues found
3. Propose a data quality gate that would catch these issues

**Expected implementation sketch:**

```python
def validate_faq(faq: dict) -> list[str]:
    issues = []
    # Check for empty question
    # Check for empty answer
    # Check for duplicated content
    # Check for suspicious formatting
    return issues
```
