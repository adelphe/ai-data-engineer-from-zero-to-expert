# Placement Test

Find the right starting level for your experience.

## Who Should Take This

Take the placement test if you have:
- Some programming experience
- Worked with data before
- Familiarity with Python or SQL

If you're completely new to programming, start with [L0 Onboarding](../syllabus.md#l0-onboarding).

## How It Works

The placement test assesses your skills across three areas:

1. **Python & SQL** (10 questions)
2. **Data Engineering Concepts** (10 questions)
3. **ML/AI Fundamentals** (10 questions)
4. **Coding Tasks** (3 short problems)

The test takes 15-30 minutes.

## Running the Test

```bash
make grade placement
```

The test runs locally - no data is sent anywhere.

## Interpreting Results

Based on your score, you'll get a recommended starting level:

| Score | Recommendation |
|-------|----------------|
| 0-30% | Start at L0 |
| 31-50% | Start at L1 |
| 51-70% | Start at L2 |
| 71-85% | Start at L3 |
| 86%+ | Start at L4 |

## Can I Skip Levels?

The placement test only recommends a starting point. You can:

- **Start lower** if you want a refresher
- **Start higher** if you're confident
- **Jump around** between modules (though some have dependencies)

However, you must pass each **gate project** to officially complete a level.

## Retaking the Test

You can retake the test anytime:

```bash
make grade placement --reset
```

Your previous results will be archived in `grades/`.
