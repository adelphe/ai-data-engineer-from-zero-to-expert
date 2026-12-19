# Quiz — Module 0.6

## Concept Questions (8)

### Q1: What is a "hallucinated API" in AI-generated code?

A) An API that only exists in test environments
B) A function or parameter that the AI suggests but doesn't actually exist
C) An undocumented internal API
D) An API that returns random values

<details>
<summary>Answer</summary>
B) A hallucinated API is when the AI confidently suggests using a function, method, or parameter that doesn't exist in the actual library version, often because the AI was trained on outdated documentation.
</details>

---

### Q2: Why might AI-generated code use `mean()` when you need `sum()`?

A) The AI doesn't understand Python
B) mean() is always more efficient
C) The AI sees patterns, not meaning—both are valid aggregations
D) It's a deliberate test of the reviewer

<details>
<summary>Answer</summary>
C) AI models see patterns in code, not semantic meaning. Both `mean()` and `sum()` are valid aggregation functions that commonly appear in similar contexts, so the AI might pick either without understanding which one is correct for your use case.
</details>

---

### Q3: What is the "test-first review" methodology?

A) Writing tests before writing any code
B) Writing tests for expected behavior before examining AI-generated code
C) Testing AI assistants before using them
D) Having tests run before code review meetings

<details>
<summary>Answer</summary>
B) Test-first review means writing tests based on what you expect the code to do BEFORE looking at the AI-generated implementation. This ensures you verify behavior against requirements, not against the code itself.
</details>

---

### Q4: Why are edge cases often missing from AI-generated code?

A) AI can't process edge cases
B) AI optimizes for the common case seen in training data
C) Edge cases are always handled by the calling code
D) AI deliberately omits edge cases for simplicity

<details>
<summary>Answer</summary>
B) AI models learn from examples in training data, which predominantly show the common case. Edge cases like empty inputs, null values, or boundary conditions appear less frequently, so the AI is less likely to handle them.
</details>

---

### Q5: What should you do if you accidentally commit a secret?

A) Delete the commit and push again
B) Add it to .gitignore
C) Rotate the secret immediately and remove from git history
D) Mark the file as private

<details>
<summary>Answer</summary>
C) Once a secret is in git history, simply deleting it in a new commit doesn't remove it. You must: 1) Rotate/invalidate the secret immediately, 2) Remove it from git history using tools like BFG or git filter-branch, 3) Force push to overwrite the history.
</details>

---

### Q6: What belongs in an AI_USAGE.md file?

A) The prompts you used to generate code
B) Documentation of what AI generated, what you modified, and how you verified it
C) Your API keys for AI services
D) The full output of the AI assistant

<details>
<summary>Answer</summary>
B) AI_USAGE.md should document: what AI tools were used, what code was generated, what modifications you made, and how you verified correctness. This provides transparency and helps others understand what was AI-assisted.
</details>

---

### Q7: Which is the safest way to handle configuration credentials?

A) Hardcode them with a TODO comment
B) Put them in a separate config.py file
C) Load them from environment variables
D) Encode them in base64

<details>
<summary>Answer</summary>
C) Environment variables keep secrets out of source code entirely. They're set on the deployment environment (CI/CD, cloud, local .env file) and never committed to version control.
</details>

---

### Q8: When reviewing AI-generated code, which approach is more effective?

A) Read the code carefully line by line
B) Ask the AI to review its own code
C) Write tests first, then run them against the code
D) Compare to examples from documentation

<details>
<summary>Answer</summary>
C) Test-first review is more effective because tests verify behavior against requirements. Reading code can miss semantic errors (code that looks right but does the wrong thing). Tests don't lie—they either pass or fail.
</details>

---

## Spaced Review Questions (2)

### R1: (From Module 0.4) When is a change "statistically significant but not meaningful"?

<details>
<summary>Answer</summary>
A change can be statistically significant (p < 0.05) but have a negligible effect size (Cohen's d < 0.2). This often happens with large sample sizes where even tiny differences become "significant." Always report effect size alongside p-value—a significant result with negligible effect isn't worth acting on.
</details>

---

### R2: (From Module 0.5) Why can't you compare embeddings from different models?

<details>
<summary>Answer</summary>
Different embedding models produce vectors in different spaces with different dimensions and learned representations. An embedding from Model A and an embedding from Model B aren't comparable—you must use the same model for both the query and the corpus. This is why lineage tracking (F5) matters: you need to know which model produced which embeddings.
</details>
