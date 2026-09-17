# models/ -- weight files (gitignored)

This folder holds locally-cached model weight files (`.pt`, `.pth`, `.bin`,
`.safetensors`) downloaded during staging (e.g. the RemoteCLIP checkpoint,
cached here or under `~/.cache/huggingface` depending on how each script
loads it) or manually placed here for offline packaging before the demo.

All of these are gitignored (see root `.gitignore`) -- this file is tracked
so the folder exists in git and documents what should end up here.

For full model provenance (license, source URL, version), see the root
`PROVENANCE.md` -- this file is just a pointer, not a duplicate source of
truth.

## Expected contents before an offline demo

- RemoteCLIP ViT-B-32 checkpoint (via `huggingface_hub` cache, or copied
  here manually if you want it version-controlled outside the HF cache dir)
- (Optional/stretch) BIT_CD checkpoint, if `colab_deep_change_bit.ipynb`
  was built and used
