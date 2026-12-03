"""
AI Disclosure: For the sake of time, this file is entirely AI generated (other than some of the comments).
The group decided what figures we would want to see and then had AI generate the code to make those figures using
Matplotlib, pandas, and numpy

Workflow: 
1. Decide what plots we want to see based on our knowledge of caching and brief looks at the data
2. Ask AI to generate the MatplotLib code that corresponds to that chart
3. Iterate as necessary
"""

import os

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


data = pd.read_csv("./results.csv")
data = data.convert_dtypes()
# print(data.describe())
"""
For the final report, assume you are making the recommendation to management as to which cache to
implement on a new chip based on these trace results. Consider the miss rate, CPI, cost, and how much of the
cache is unused (number of blocks never populated). There may be a range of recommendations for different
costs/performance. Also suggest an amount of physical memory that would be optimal. You need to run the
simulator using multiple configurations to try to hone in on the properties that will balance cost/performance.
"""

"""CSV ROWS: 
trace,cache_size,block_size,associativity,replacement_policy,physical_memory,percent_used,
vm_sim_hits,vm_sim_compulsory,page_faults,cache_hits,cache_misses,compulsory_misses,conflict_misses,
hit_rate,miss_rate,cpi,unused_cache_space,unused_cache_percent,waste,unused_blocks"""


# ======================================================================================
# SETUP + HELPERS
# ======================================================================================

OUT_DIR = "plots"  # all figures (and the top-configs CSV) are written here
os.makedirs(OUT_DIR, exist_ok=True)

# The columns that together define one cache configuration
CONFIG_COLS = ["cache_size", "block_size", "associativity", "replacement_policy"]


def save(fig, name, tight=True):
    """Save a figure as plots/<name>.png and close it (keeps memory down with many plots)."""
    if tight:
        fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, f"{name}.png"), dpi=150)
    plt.close(fig)


def pow2_xaxis(ax, values):
    """Log base-2 x-axis with a tick (plain number label) at every value in the data."""
    ax.set_xscale("log", base=2)
    ax.set_xticks(np.sort(values.dropna().astype(float).unique()))
    ax.get_xaxis().set_major_formatter(plt.ScalarFormatter())
    ax.minorticks_off()


def draw_assoc_lines(ax, df, x, y):
    """One line per associativity: mean of y at each x. Averaging collapses the 'vertical stripes'
    you get when many rows share the same x (other parameters/traces varying)."""
    summary = df.groupby(["associativity", x], as_index=False)[y].mean()
    for assoc, group in summary.groupby("associativity"):
        group = group.sort_values(x)
        ax.plot(group[x].to_numpy(dtype=float), group[y].to_numpy(dtype=float),
                marker="o", label=f"{assoc}-way")
    return summary


def plot_by_assoc(df, x, y, xlabel, ylabel, title, filename, log2_x=True):
    """Line chart of y vs x with one line per associativity. Pass a filtered df to hold other
    variables fixed (e.g. df[df["block_size"] == 16])."""
    fig, ax = plt.subplots(figsize=(8, 5))
    summary = draw_assoc_lines(ax, df, x, y)
    if log2_x:
        pow2_xaxis(ax, summary[x])
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.legend(title="Associativity")
    ax.grid(True, alpha=0.3)
    save(fig, filename)


# Cache size vs miss rate by associativity
plot_by_assoc(data, "cache_size", "miss_rate",
              "Cache size (KB)", "Miss rate",
              "Cache size vs miss rate by associativity",
              "cacheSize_vs_missRate")


# cache_size bs CPI by associativity
plot_by_assoc(data, "cache_size", "cpi",
              "Cache size (KB)", "CPI",
              "Cache size vs CPI by associativity",
              "cacheSize_vs_CPI")

# replacement policy vs miss_rate
policies = sorted(data["replacement_policy"].unique())
groups = [data.loc[data["replacement_policy"] == p, "miss_rate"].to_numpy(dtype=float)
          for p in policies]

fig, ax = plt.subplots(figsize=(5, 5))
ax.boxplot(groups, tick_labels=policies, showmeans=True)
ax.set_xlabel("Replacement policy")
ax.set_ylabel("Miss rate")
ax.set_title("Replacement policy vs miss rate")
ax.grid(True, axis="y", alpha=0.3)
save(fig, "replacementPolicy_vs_missRate")

# unused_cache_percent vs cache_size by associativty
plot_by_assoc(data, "cache_size", "unused_cache_percent",
              "Cache size (KB)", "Unused cache (%)",
              "Cache size vs unused cache by associativity",
              "unusedPercent_vs_cacheSize")

# block size vs CPI by associativity
plot_by_assoc(data, "block_size", "cpi",
              "Block size (bytes)", "CPI",
              "Block size vs CPI by associativity",
              "blockSize_vs_CPI")

#  Miss bar chart
misses = data.copy()


def miss_breakdown(by, xlabel, filename):
    cols = ["compulsory_misses", "conflict_misses"]
    table = misses.groupby(by)[cols].mean().astype(float)
    ax = table.plot(kind="bar", stacked=True, figsize=(8, 5), rot=0)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Mean misses")
    ax.set_title(f"Miss types by {xlabel.lower()}")
    ax.legend(title="Miss type")
    ax.grid(True, axis="y", alpha=0.3)
    save(ax.figure, filename)


miss_breakdown("cache_size", "Cache size (KB)", "missTypes_by_cacheSize")
miss_breakdown("associativity", "Associativity", "missTypes_by_associativity")



# block size vs waste by associativity (waste as reported by the simulator)
plot_by_assoc(data, "block_size", "waste",
              "Block size (bytes)", "Waste",
              "Block size vs waste by associativity",
              "blockSize_vs_waste")

# Replacement policy vs CPI by associativity
multiway = data[data["associativity"] > 1]
pivot = multiway.pivot_table(index="associativity", columns="replacement_policy",
                             values="cpi", aggfunc="mean").astype(float)
ax = pivot.plot(kind="bar", figsize=(8, 5), rot=0)
ax.set_xlabel("Associativity")
ax.set_ylabel("Mean CPI")
ax.set_title("Replacement policy vs CPI by associativity (1-way excluded)")
ax.legend(title="Replacement policy")
ax.grid(True, axis="y", alpha=0.3)
save(ax.figure, "replacementPolicy_vs_CPI")


#PHYSICAL MEM CHARTS
mem = pd.read_csv("./physical_mem_results.csv").convert_dtypes()
mem_sizes = sorted(mem["physical_memory"].unique())
mem_cmap = plt.get_cmap("viridis")

# Physical memory size vs VM hits
pcts = sorted(mem["percent_used"].unique())
fig, ax = plt.subplots(figsize=(8, 5))
for i, p in enumerate(pcts):
    s = (mem[mem["percent_used"] == p].groupby("physical_memory", as_index=False)["vm_sim_hits"]
         .mean().sort_values("physical_memory"))
    ax.plot(s["physical_memory"].to_numpy(dtype=float), s["vm_sim_hits"].to_numpy(dtype=float),
            marker="o", color=mem_cmap(i / (len(pcts) - 1)), label=f"{p}%")
pow2_xaxis(ax, mem["physical_memory"])
ax.set_xlabel("Physical memory size")
ax.set_ylabel("Mean VM hits")
ax.set_title("Physical memory size vs VM hits by percent used")
ax.legend(title="System share (percent_used)", fontsize=8)
ax.grid(True, alpha=0.3)
save(fig, "physicalMemory_vs_vmHits")

# Percent used vs VM hits and compulsory misses
fig, axes = plt.subplots(1, 3, figsize=(17, 5))
panels = [("vm_sim_hits", "Mean VM hits"),
          ("vm_sim_compulsory", "Mean compulsory misses"),
          ("page_faults", "Mean page faults")]
for ax, (y, ylabel) in zip(axes, panels):
    for i, m in enumerate(mem_sizes):
        s = (mem[mem["physical_memory"] == m].groupby("percent_used", as_index=False)[y]
             .mean().sort_values("percent_used"))
        ax.plot(s["percent_used"].to_numpy(dtype=float), s[y].to_numpy(dtype=float),
                marker="o", color=mem_cmap(i / (len(mem_sizes) - 1)), label=str(m))
    ax.set_xlabel("Memory occupied by system (%)")
    ax.set_ylabel(ylabel)
    ax.set_title(f"Percent used vs {ylabel.lower()}")
    ax.grid(True, alpha=0.3)
axes[0].legend(title="Physical memory", fontsize=8)
fig.suptitle("Percent used vs VM hits, compulsory misses, and page faults, by physical memory size")
save(fig, "percentUsed_vs_vmHits_compulsory_faults")

baseline = mem[mem["time_slice"] == -1]
sliced = mem[mem["time_slice"] != -1]
slices = sorted(sliced["time_slice"].unique())
x_pos = np.arange(len(slices))  # categorical positions (slice lengths aren't evenly spaced)

# --- mean page faults vs time slice, one line per physical memory size ---
faulting = [m for m in mem_sizes
            if mem.loc[mem["physical_memory"] == m, "page_faults"].max() > 0]
slice_vals = sorted(t for t in mem["time_slice"].unique() if t != -1)
blues = plt.get_cmap("Blues")

fig, axes = plt.subplots(1, len(faulting), figsize=(5 * len(faulting), 4.5), sharey=True)
for ax, m in zip(axes, faulting):
    sub = mem[mem["physical_memory"] == m]

    # No-slicing baseline
    b = sub[sub["time_slice"] == -1].groupby("percent_used")["page_faults"].mean().sort_index()
    ax.plot(b.index.to_numpy(dtype=float), b.to_numpy(dtype=float),
            linestyle="--", marker="s", color="tab:red", label="No slicing")

    # Each real slice length
    for j, t in enumerate(slice_vals):
        s = sub[sub["time_slice"] == t].groupby("percent_used")["page_faults"].mean().sort_index()
        ax.plot(s.index.to_numpy(dtype=float), s.to_numpy(dtype=float),
                marker="o", markersize=4, color=blues(0.4 + 0.2 * j), label=f"Slice {t}")

    ax.set_title(f"{m} frames")
    ax.set_xlabel("Memory occupied by system (%)")
    ax.grid(True, alpha=0.3)

axes[0].set_ylabel("Page faults")
axes[0].legend(fontsize=8)
fig.suptitle("Page faults vs system usage, by time slice")
save(fig, "pageFaults_vs_percentUsed_byTimeSlice")
