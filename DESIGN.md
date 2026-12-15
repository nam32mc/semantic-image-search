# Design notes

## Retrieval pipeline

CLIP embeds an uploaded image and a query into a shared 512-dimensional space. L2 normalization makes dot product equal cosine similarity. Embeddings and model revision are stored transactionally in SQLite; image bytes live in a local image directory. Queries only compare vectors from the same pinned model revision. A failed database insert removes the corresponding image file.

## Why exact search

For a small local library, exact matrix multiplication is easy to test and has no approximate-index tuning. Search loads compatible vectors and ranks by cosine score. That becomes expensive at large scale; an ANN index would introduce recall/latency tradeoffs and require its own benchmark. Model inference is serialized and cached per API process. Long text is truncated to CLIP's 77-token context; English descriptions are the baseline scope.

## Evaluation

A seed-42 sample of 100 COCO validation images contributes 500 caption queries. The recorded library also includes six synthetic development images. Recall@5 and MRR@5 are evaluated against 106 candidates, not the full COCO collection. Candidate count strongly affects difficulty. Unknown CLIP pretraining overlap prevents a strong unseen-data claim. Scores are similarities, not calibrated confidence.

## Questions to prepare for

- Explain contrastive pretraining, normalization and cosine similarity.
- Describe why an old embedding index must be rebuilt after changing model revisions.
- Compare exact search with an approximate nearest-neighbor index and design a latency/recall test.
- Explain why 97.8% Recall@5 on 106 candidates cannot be compared directly with full-COCO retrieval.
