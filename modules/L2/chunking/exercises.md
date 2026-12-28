# Exercises: Chunking Strategies

## Exercise 1: Token-Based Chunking (★★☆☆)
LLMs count tokens, not characters. Implement a token-aware chunker using tiktoken.

## Exercise 2: Parent-Child Chunks (★★★☆)
Create a chunker that stores both large (1024 char) parent chunks for context and small (256 char) child chunks for retrieval, linking them together.

## Exercise 3: Overlap Quality (★★★☆)
Analyze how overlap affects retrieval. Create tests that measure whether queries spanning chunk boundaries still find relevant content.

## Exercise 4: Adaptive Chunking (★★★★)
Build a chunker that adapts chunk size based on content density (more complex content = smaller chunks).
