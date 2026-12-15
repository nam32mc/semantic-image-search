# Data and model provenance

CLIP: https://huggingface.co/openai/clip-vit-base-patch32 . The pretrained model and uploaded image rights are separate from source code. No uploaded image collection is distributed.

Raw data, cached weights and user uploads are ignored by Git. Reports must identify evaluation data and distinguish synthetic/development checks from independent benchmarks.

Evaluation: [COCO 2017](https://cocodataset.org/#download), Lin et al., *Microsoft COCO: Common Objects in Context* (2014). Captions/annotations and source photographs have different terms: retain individual image license/author metadata from reports/coco-provenance.json. The image loader uses the public images.cocodataset.org S3 bucket over HTTPS. A seeded subset is used, not the official full benchmark. No COCO photographs are committed.
