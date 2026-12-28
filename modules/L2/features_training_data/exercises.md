# Exercises: Features & Training Data

## Exercise 1: Debug Temporal Leakage (★★☆☆)

The following feature pipeline "looks correct" but introduces temporal leakage. Find the bug:

```python
def create_features(tickets, customer_history):
    """Create training features for ticket classification."""

    # Join tickets with customer history
    features = tickets.join(
        customer_history,
        on="customer_id",
        how="left",
    )

    # Keep only the most recent history row per ticket
    features = features.sort("history_date", descending=True)
    features = features.unique(subset=["ticket_id"], keep="first")

    return features
```

**Questions:**
1. Where is the leakage occurring?
2. What would happen in production vs. training?
3. How would you fix it?

---

## Exercise 2: Improve Label Quality (★★★☆)

You have ratings from 5 annotators with Cohen's κ = 0.35 (fair agreement). Design a process to improve agreement to κ > 0.6.

**Deliverables:**
1. Analysis: What might be causing the low agreement?
2. Guidelines: Draft improved labeling guidelines (1 page)
3. Process: Design a workflow to identify and resolve disagreements
4. Metrics: What would you track to know if the process is working?

---

## Exercise 3: Class Imbalance Strategy (★★★☆)

A ticket classification dataset has the following distribution:

| Category | Count | Percentage |
|----------|-------|------------|
| shipping | 4,750 | 47.5% |
| billing | 2,800 | 28.0% |
| returns | 1,500 | 15.0% |
| product | 700 | 7.0% |
| other | 250 | 2.5% |

**Questions:**
1. What problems might arise if you train directly on this data?
2. Describe three strategies to address the imbalance, with trade-offs for each.
3. Which strategy would you recommend for a support ticket classifier? Why?
4. How would you evaluate whether your chosen strategy worked?

---

## Exercise 4: DPO Data Collection Design (★★★★)

Design a workflow to collect preference pairs for fine-tuning a customer support assistant. The goal is to collect 1,000 high-quality preference pairs in 2 weeks.

**Consider:**
1. **Source of comparisons**: Where do the prompt-response pairs come from?
2. **Annotation process**: Who compares responses? How do you train them?
3. **Quality control**: How do you ensure consistent preference judgments?
4. **Edge cases**: How do you handle ties or cases where both responses are bad?
5. **Cost**: Estimate the cost per preference pair

**Deliverables:**
1. Workflow diagram (use Mermaid)
2. Annotator guidelines (key points, not full document)
3. Quality metrics and thresholds
4. Cost estimate breakdown
