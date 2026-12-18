# Quick Start

Your first 30 minutes with the course.

## 1. Check Your Setup

After [installation](installation.md), verify everything works:

```bash
make test
```

You should see all tests pass.

## 2. Take the Placement Test (Optional)

If you have some data engineering experience, the placement test can recommend a starting level:

```bash
make grade placement
```

The test takes about 15 minutes and covers:
- Python and SQL basics
- Data transformation concepts
- Basic ML/AI knowledge

## 3. Start Your First Module

If you're new to data engineering, start with module 0.1:

```bash
# Open the lesson
cat modules/L0-onboarding/0.1-workstation/README.md

# Or in your editor
code modules/L0-onboarding/0.1-workstation/
```

Each module follows the same structure:

1. **README.md** - The lesson content
2. **exercises.md** - Practice problems
3. **quiz.md** - Knowledge check
4. **lab/** - Hands-on coding project

## 4. Complete Your First Lab

Labs are where the real learning happens:

```bash
# Read the lab instructions
cat modules/L0-onboarding/0.1-workstation/lab/LAB.md

# Run the tests (they should fail initially)
make lab M=0.1

# Edit the starter code
code modules/L0-onboarding/0.1-workstation/lab/starter/

# Run tests again to check your work
make lab M=0.1
```

## 5. Get Help When Stuck

Hints are available in three tiers:

```bash
# Tier 1: A nudge in the right direction
make hint M=0.1 N=1

# Tier 2: More detailed guidance
make hint M=0.1 N=2

# Tier 3: Almost the answer
make hint M=0.1 N=3
```

## 6. Grade Your Work

When you've completed a module:

```bash
# Run the grader
make grade M=0.1

# Check your overall progress
make progress
```

## 7. Keep Going

After completing a module:
- Take the quiz
- Review the exercises
- Move to the next module

The [Syllabus](../syllabus.md) shows the full path.

## Tips for Success

1. **Don't skip the readings** - The lessons explain the "why", not just the "how"
2. **Type the code** - Don't just copy-paste. Typing builds muscle memory
3. **Use hints sparingly** - Struggling a bit helps learning stick
4. **Join discussions** - Ask questions, help others
5. **Build the projects** - The gate projects tie everything together
