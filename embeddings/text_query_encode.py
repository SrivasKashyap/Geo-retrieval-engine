"""
embeddings/text_query_encode.py
OWNER: retrieval

Encodes a free-text analyst query (e.g. "newly built structures near a
river") with RemoteCLIP's TEXT tower, so the resulting vector can be
compared against the tile IMAGE embeddings already in the FAISS index for
free-text-to-image semantic search.

This is deliberately kept local/CPU despite using the same model as the
Colab notebook: encoding ONE short text string through a ViT-B/32-scale
text transformer takes well under a second on a CPU laptop -- it is the
*image* tower run over thousands of tiles that needs a GPU, not this.
The model weights (~600MB) are downloaded once and cached locally
(~/.cache/huggingface) so this also works fully offline after first run,
satisfying the "network disabled during demo" constraint.
"""
import argparse
import functools

import numpy as np

_MODEL_NAME = "ViT-B-32"
_CKPT_REPO = "chendelong/RemoteCLIP"
_CKPT_FILE = "RemoteCLIP-ViT-B-32.pt"


@functools.lru_cache(maxsize=1)
def _load_text_model():
    import torch
    import open_clip
    from huggingface_hub import hf_hub_download

    ckpt_path = hf_hub_download(_CKPT_REPO, _CKPT_FILE)
    model, _, _ = open_clip.create_model_and_transforms(_MODEL_NAME)
    tokenizer = open_clip.get_tokenizer(_MODEL_NAME)
    ckpt = torch.load(ckpt_path, map_location="cpu")
    model.load_state_dict(ckpt)
    model.eval()
    return model, tokenizer


def encode_text(query: str) -> np.ndarray:
    """Return an L2-normalized float32 embedding for a text query, same
    embedding space as the tile image embeddings (RemoteCLIP shared tower)."""
    import torch

    model, tokenizer = _load_text_model()
    tokens = tokenizer([query])
    with torch.no_grad():
        feats = model.encode_text(tokens)
        feats = feats / feats.norm(dim=-1, keepdim=True)
    return feats.numpy().astype("float32")[0]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("query", help="Free-text query, e.g. 'newly built structures near a river'")
    p.add_argument("--out", default=None, help="Optional path to save the embedding as .npy")
    args = p.parse_args()

    vec = encode_text(args.query)
    print(f"Encoded query -> vector of dim {vec.shape[0]}")
    if args.out:
        np.save(args.out, vec)
        print(f"Saved -> {args.out}")


if __name__ == "__main__":
    main()
