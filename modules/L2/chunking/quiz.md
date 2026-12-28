# Quiz: Chunking Strategies

## Question 1
What is the main drawback of fixed-size chunking?
A) It's slow
B) It may cut sentences mid-word
C) It creates too many chunks
D) It requires more memory

## Question 2
Why is overlap between chunks important?
A) It reduces storage
B) It maintains context across chunk boundaries
C) It makes search faster
D) It's required by vector databases

## Question 3
What does recursive chunking try first?
A) Characters
B) Words
C) Paragraphs
D) Sentences

## Question 4
Why are stable chunk IDs important?
A) For encryption
B) To avoid duplicate embeddings on re-index
C) For faster search
D) For compression

## Question 5
When should you use structure-aware chunking?
A) For plain text files
B) For documents with headings and sections
C) For images
D) For very short documents

---

## Answers
1. **B** - Fixed chunking doesn't respect natural boundaries
2. **B** - Overlap ensures queries near boundaries still find context
3. **C** - Recursive tries larger breaks first (paragraphs), then smaller
4. **B** - Same ID = no duplicate embedding when content hasn't changed
5. **B** - Structure-aware works best with parsed documents having sections
