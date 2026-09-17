# Module: Preprocessing Pipeline

Reprojection, tiling, cloud/shadow masking, spectral index computation, and per-tile quality scoring. Consumes data/raw/, produces data/processed/ (gitignored) which embeddings/, change_detection/, and confidence/ all read from.

Reassigning this module to a new teammate only requires updating this file
(and, if relevant, the folder-level requirements.txt) -- ownership is tied
to the module, not a persons name.
