# Retrieval scores (dev questions)

| Search | Questions | Hit@1 | Recall@5 | Recall@10 | MRR |
|---|---|---|---|---|---|
| Meaning | 47 | 0.872 | 0.982 | 0.982 | 0.924 |
| Keywords | 47 | 0.532 | 0.713 | 0.787 | 0.612 |
| Combined | 47 | 0.702 | 0.933 | 0.982 | 0.811 |

## Meaning search, per question type

| Type | Questions | Hit@1 | Recall@5 | Recall@10 | MRR |
|---|---|---|---|---|---|
| conflict | 10 | 1.000 | 0.967 | 0.967 | 1.000 |
| direct | 12 | 0.917 | 1.000 | 1.000 | 0.944 |
| look_alike | 7 | 0.571 | 1.000 | 1.000 | 0.786 |
| multi_passage | 4 | 0.750 | 1.000 | 1.000 | 0.833 |
| paraphrased | 10 | 1.000 | 0.950 | 0.950 | 1.000 |
| scoped | 4 | 0.750 | 1.000 | 1.000 | 0.812 |

## Passages that meaning search did not put in the top 5

- Q024 "Besides my password, what can I use to prove it's me?" misses release_notes_v2.0.txt: WHAT'S NEW
- Q070 "How far back can I see who altered our settings?" misses release_notes_v2.1.txt: WHAT'S NEW
