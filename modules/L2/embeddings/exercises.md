# Exercises: Embeddings

## Exercise 1: Embedding Similarity (★★☆☆)
Write a function that takes two texts and returns their cosine similarity using embeddings. Test with semantically similar and dissimilar pairs.

## Exercise 2: Batch Size Tuning (★★★☆)
Create an experiment that measures embedding throughput at different batch sizes (1, 8, 16, 32, 64, 128). Plot time vs batch size and identify the optimal value.

## Exercise 3: Cache Efficiency Analysis (★★★☆)
Simulate an incremental indexing workload: 1000 documents, 10% change rate per "day". Track cache hit rates over 7 simulated days. What's the cumulative compute savings?

## Exercise 4: Multi-Model Embedding (★★★★)
Extend the pipeline to support multiple embedding models simultaneously, storing embeddings from each model with separate version tags. Implement a function that re-embeds all documents when a new model is added.
