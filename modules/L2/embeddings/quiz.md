# Quiz: Embeddings

## Question 1
Why should you batch texts when calling an embedding API?
A) To reduce storage costs
B) To reduce API call overhead and maximize throughput
C) To improve embedding quality
D) To enable caching

## Question 2
What information should be included in an embedding cache key?
A) Only the document ID
B) Document ID and text content
C) Document ID, model ID, and model version
D) Only the text content

## Question 3
When does a cached embedding become invalid?
A) After a fixed time period
B) When the content hash or model version changes
C) When the cache reaches maximum size
D) When the server restarts

## Question 4
Why is model versioning important for embeddings?
A) For billing purposes
B) To track API usage
C) To ensure vectors from different model versions aren't mixed
D) To reduce storage costs

## Question 5
What is the purpose of normalizing embedding vectors to unit length?
A) To reduce memory usage
B) To enable cosine similarity via simple dot product
C) To improve embedding quality
D) To speed up computation

---

## Answers
1. **B** - Batching reduces per-request overhead (network, auth) and uses GPU/TPU more efficiently
2. **C** - Cache key must include model info to avoid returning stale vectors after model updates
3. **B** - Content hash detects document changes; version prevents mixing incompatible vectors
4. **C** - Vectors from different models have different semantic spaces and can't be compared
5. **B** - For unit vectors: cosine_similarity(a,b) = dot(a,b), which is much faster to compute
