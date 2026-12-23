"""Execute crops/notebooks/*.ipynb in order, in place (outputs saved in the notebooks)."""
import glob, os, sys, time
import nbformat
from nbclient import NotebookClient

HERE = os.path.dirname(os.path.abspath(__file__))
only = sys.argv[1:]
for p in sorted(glob.glob(os.path.join(HERE, "notebooks", "*.ipynb"))):
    if only and not any(os.path.basename(p).startswith(o) for o in only):
        continue
    t = time.time(); nb = nbformat.read(p, 4)
    NotebookClient(nb, timeout=1800, kernel_name="python3", resources={"metadata": {"path": os.path.dirname(p)}}).execute()
    nbformat.write(nb, p); print(f"{os.path.basename(p)}: ok ({time.time() - t:.0f}s)", flush=True)
