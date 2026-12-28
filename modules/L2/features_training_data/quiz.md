# Quiz: Features & Training Data

## Question 1
What is temporal leakage in machine learning?

A) When time-series data is split incorrectly between train and test
B) When features are computed using information from the future
C) When timestamps are stored in the wrong timezone
D) When old data is used instead of recent data

## Question 2
If two raters agree on 80% of labels for a binary task with 50/50 class balance, what is the approximate Cohen's Kappa?

A) 0.80
B) 0.60
C) 0.50
D) 0.40

## Question 3
Why is Cohen's Kappa preferred over simple agreement percentage?

A) It's easier to calculate
B) It corrects for agreement that would occur by chance
C) It works with more than two raters
D) It handles missing data better

## Question 4
At what Kappa threshold would you consider labels "good enough" for production ML?

A) > 0.20 (slight agreement)
B) > 0.40 (fair agreement)
C) > 0.60 (substantial agreement)
D) > 0.90 (almost perfect agreement)

## Question 5
What metadata should a training dataset include for reproducibility?

A) Only the model weights
B) Only the final metrics
C) Source version, transformation code hash, creation timestamp, schema
D) Just the file path

## Question 6
How does a point-in-time join differ from a regular left join?

A) It only joins on exact matches
B) It retrieves the most recent value available before each event's timestamp
C) It's faster than a left join
D) It handles missing values differently

## Question 7
For a 10:1 class imbalance, which mitigation strategies could help? (Select all that apply)

A) Oversample the minority class
B) Undersample the majority class
C) Use class weights in the loss function
D) Remove all minority class examples
E) Use focal loss

## Question 8
What's the difference between SFT and DPO training data?

A) SFT uses images, DPO uses text
B) SFT has prompt-completion pairs, DPO has preference pairs (chosen vs rejected)
C) SFT is for classification, DPO is for generation
D) There is no difference

## Question 9
Why should training data examples include provenance metadata?

A) To make the files larger
B) To track where data came from and enable debugging/auditing
C) To improve model performance
D) Because it's required by law

## Question 10
What validation checks should you run before using a training dataset?

A) Check for empty examples, duplicate prompts, and format correctness
B) Only check that the file exists
C) Only check the total number of examples
D) No checks are needed

---

## Spaced Review Questions

### Question 11 (from Module 1.1)
How does the `LeakageFreeSplitter` from module 1.1 relate to point-in-time correctness?

A) They are unrelated concepts
B) LeakageFreeSplitter prevents entity leakage across splits; PIT joins prevent temporal leakage in features
C) They solve the same problem
D) PIT joins replace LeakageFreeSplitter

### Question 12 (from Module 1.5)
Why is content hashing (from module 1.5) important for training data versioning?

A) It makes files smaller
B) It enables detecting when data has changed and tracking exact versions
C) It's required for encryption
D) It improves training speed

---

## Answers

1. **B** - Temporal leakage is using information from the future to make predictions
2. **B** - 0.60. With 50/50 balance, chance agreement is 50%. κ = (0.80 - 0.50) / (1 - 0.50) = 0.60
3. **B** - Kappa corrects for chance agreement, which raw percentage doesn't
4. **C** - κ > 0.60 (substantial agreement) is generally considered acceptable for ML
5. **C** - Full provenance: source version, transforms, timestamps, schema
6. **B** - PIT joins retrieve the most recent value that was available before each event
7. **A, B, C, E** - All except D are valid strategies for handling imbalance
8. **B** - SFT teaches what to output; DPO teaches which output is preferred
9. **B** - Provenance enables debugging, auditing, and reproducing the dataset
10. **A** - Validate format, check for empty/duplicate content, verify schema
11. **B** - Different but complementary: entity leakage vs temporal leakage
12. **B** - Content hashing enables change detection and exact version tracking
