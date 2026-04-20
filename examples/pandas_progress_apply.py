"""
Demonstrates pandas progress_apply with tqdm, including:
- Basic progress tracking on DataFrames
- GroupBy progress tracking
- Binary-prefix progress for data-size-aware operations
- Custom bar formatting with column statistics
- Day-aware elapsed/remaining time for long-running jobs
"""

import numpy as np
import pandas as pd

from tqdm.auto import tqdm
from tqdm.std import tqdm as tqdm_std


def sizeof_fmt(num, binary=False):
    """Format a byte count with SI or IEC binary prefixes.

    Uses tqdm's built-in format_sizeof with the appropriate divisor
    so that binary=True produces IEC prefixes (Ki, Mi, Gi, ...).
    """
    divisor = 1024 if binary else 1000
    return tqdm_std.format_sizeof(num, suffix='B', divisor=divisor)


def elapsed_fmt(seconds):
    """Format elapsed seconds using tqdm's day-aware interval formatter.

    For durations >= 24 hours, displays in 'Dd H:MM:SS' format.
    For shorter durations, uses standard '[H:]MM:SS' format.
    """
    return tqdm_std.format_interval(seconds)


def dataframe_memory_summary(df):
    """Return a dict of per-column memory usage formatted with binary prefixes."""
    mem = df.memory_usage(deep=True)
    return {str(col): sizeof_fmt(usage, binary=True) for col, usage in mem.items()}


df = pd.DataFrame(np.random.randint(0, 100, (100000, 6)))

# Register `pandas.progress_apply` and `pandas.Series.map_apply` with `tqdm`
# (can use `tqdm.gui.tqdm`, `tqdm.notebook.tqdm`, optional kwargs, etc.)
tqdm.pandas(desc="my bar!")

# Now you can use `progress_apply` instead of `apply`
# and `progress_map` instead of `map`
df.progress_apply(lambda x: x**2)
# can also groupby:
# df.groupby(0).progress_apply(lambda x: x**2)

# --- Binary-prefix progress for data size tracking ---
# When working with large datasets, display memory usage with proper IEC units
mem_summary = dataframe_memory_summary(df)
print("Per-column memory (IEC binary):", mem_summary)

# Demonstrate tqdm.wrapattr binary-prefix formatting
total_bytes = df.memory_usage(deep=True).sum()
print(f"Total DataFrame size: {sizeof_fmt(total_bytes, binary=True)}")
print(f"Total DataFrame size (SI): {sizeof_fmt(total_bytes, binary=False)}")

# --- Day-aware elapsed time formatting ---
# For very long-running operations, tqdm now shows days in elapsed time
print("Examples of day-aware elapsed formatting:")
print(f"  3600s  = {elapsed_fmt(3600)}")     # 1:00:00
print(f"  86400s = {elapsed_fmt(86400)}")    # 1d 0:00:00
print(f"  90061s = {elapsed_fmt(90061)}")    # 1d 1:01:01
print(f"  172800s = {elapsed_fmt(172800)}")  # 2d 0:00:00

# -- Source code for `tqdm_pandas` (really simple!)
# def tqdm_pandas(t):
#   from pandas.core.frame import DataFrame
#   def inner(df, func, *args, **kwargs):
#       t.total = groups.size // len(groups)
#       def wrapper(*args, **kwargs):
#           t.update(1)
#           return func(*args, **kwargs)
#       result = df.apply(wrapper, *args, **kwargs)
#       t.close()
#       return result
#   DataFrame.progress_apply = inner
