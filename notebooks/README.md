# notebooks/

Shared **exploratory** Colab notebooks -- NOT part of the production
pipeline (those live as `colab_*.ipynb` inside `embeddings/` and
`change_detection/`, each with a defined input/output contract).

Use this folder for one-off analysis: checking scene cloud cover
distributions, visualizing tile grids over the AOI, eyeballing RemoteCLIP
embedding clusters before committing to HDBSCAN parameters, etc. Nothing
here is assumed to run as part of `README.md`'s staging/local/offline
flow -- if something here becomes a required pipeline step, promote it into
the relevant owning folder as a proper `colab_*.ipynb` or local script.
