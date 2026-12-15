# Image retrieval evaluation

Model: OpenAI CLIP ViT-B/32, revision `3d74acf9a28c67741b2f4f2ea7635f0aaf6f0268`, unchanged pretrained weights.

Sample: 100 COCO 2017 validation images, selected by seed 42 after sorting by image ID. Five reference captions per image give **500 text queries**. The index also contains six synthetic development images, for **106 candidates** at evaluation time.

- Recall@5: **0.978**.
- MRR@5: **0.8480**.

This small-candidate test is easier than full COCO retrieval and must not be presented as the official benchmark. Overlap with CLIP's original pretraining data is unknown. Synthetic gallery accuracy is recorded separately. Image provenance and individual licensing metadata are retained in coco-provenance.json; image files are not committed.
