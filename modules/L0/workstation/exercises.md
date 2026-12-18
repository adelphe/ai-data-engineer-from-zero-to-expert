# Exercises — Module 0.1

These exercises reinforce the concepts from the lesson. Complete them after finishing the lab.

---

## Exercise 1: Terminal Navigation (Easy)

Navigate your repository using only terminal commands. For each question, write the command you used.

1. How many Python files are in the `aide/` directory (not including subdirectories)?
2. What is the absolute path to the `Makefile`?
3. List all `.md` files in the `docs/` directory (recursive).
4. Find out how much disk space the entire repository uses.

<details>
<summary>Hints</summary>

- Use `ls -1 *.py | wc -l` to count files
- Use `pwd` or `realpath` for absolute paths
- Use `find` with `-name "*.md"` for recursive search
- Use `du -sh .` for disk space

</details>

---

## Exercise 2: Git History (Easy)

Use git to explore the repository history.

1. How many commits are in the repository?
2. Who was the last person to modify the `README.md`?
3. Create a new branch called `exercise-0.1`, make a small change to any file, commit it, then switch back to main.
4. View the diff between your branch and main.

<details>
<summary>Hints</summary>

```bash
git log --oneline | wc -l
git log -1 --format="%an" README.md
git checkout -b exercise-0.1
# ... make change and commit ...
git checkout main
git diff main exercise-0.1
```

</details>

---

## Exercise 3: Understanding Test Output (Medium)

Here's a failing test output. Answer the questions below.

```
modules/L0/workstation/lab/tests/test_workstation.py::test_hello_data_engineer FAILED

    def test_hello_data_engineer(self):
        from modules.L0.workstation.lab.workstation import hello

        result = hello()
>       assert result == "Hello, Data Engineer!", (
            f"Expected 'Hello, Data Engineer!' but got '{result}'"
        )
E       AssertionError: Expected 'Hello, Data Engineer!' but got 'Hello, data engineer!'

modules/L0/workstation/lab/tests/test_workstation.py:15: AssertionError
```

1. What is the name of the test that failed?
2. What file contains the test?
3. On what line did the assertion fail?
4. What is the difference between the expected and actual values?
5. How would you fix this bug?

---

## Exercise 4: Environment Debugging (Hard)

You're helping a colleague who reports this error:

```
$ make test
Error: uv: command not found
```

Walk through the debugging process:

1. What are three possible causes for this error?
2. How would you check if `uv` is installed?
3. How would you check if `uv` is in the PATH?
4. Write the commands to add uv to the PATH permanently (for bash).
5. How would you verify the fix worked?

<details>
<summary>Solution</summary>

**Possible causes:**
- uv not installed
- uv installed but not in PATH
- Typo in command or shell not configured

**Debugging:**
```bash
# Check if installed
which uv
uv --version

# Check PATH
echo $PATH

# Add to PATH (bash)
echo 'export PATH="$HOME/.cargo/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc

# Verify
uv --version
```

</details>

---

## Solutions

Work through each exercise before checking solutions. The learning happens in the struggle!
