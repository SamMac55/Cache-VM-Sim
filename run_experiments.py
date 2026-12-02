from VMCacheSim import main
from pathlib import Path

import pandas as pd
import random 

RANDOM_SEED = 42
ANALYSIS_TRACE_PATHS = None#THIS WAS THE PATH THAT I USED FOR MY SPECIFIC SYSTEM ADD YOUR PATH HERE
cache_sizes = [8, 16, 64, 128, 256, 512, 2048,8192]
block_sizes = [8, 16, 32, 64]
associativity = [1, 2, 4, 8, 16]
replacement_policies = ['rr', 'rnd']
physical_memory = [128, 512, 2048, 4096]
percentage_used = [15, 30, 45, 60, 75, 90]
instruction_time_slice = -1 #only using one trace file per experiment
trace_file_paths = list(Path(ANALYSIS_TRACE_PATHS).rglob("*"))

rows = [] 
for trace_file in trace_file_paths:
    print(trace_file)
    for cache_size in cache_sizes:
        for block_size in block_sizes:
            for assoc in associativity:
                for rep_policy in replacement_policies:
                    for phys_mem in physical_memory:
                        for percent in percentage_used:
                                random.seed(RANDOM_SEED)
                                row = main(
                                    cache_size,
                                    block_size,
                                    assoc,
                                    rep_policy,
                                    phys_mem,
                                    percent,
                                    instruction_time_slice,
                                    [trace_file]
                                )
                                
                                rows.append({
                                    'trace': trace_file.name,
                                    'cache_size': cache_size,
                                    'block_size': block_size,
                                    'associativity': assoc,
                                    'replacement_policy': rep_policy,
                                    'physical_memory': phys_mem,
                                    'percent_used': percent,
                                    **row,
                                })

pd.DataFrame(rows).to_csv(f"results.csv", index=False)
    
    
# PHYSICAL MEMORY SIMULATION (with set cache parameters)
trace_files = [
    "./__Traces4Analysis/A-9_new_1.5.pdf.trc",
    ".__Traces4Analysis/A-9_new_trunk2.trc",
    "./__Traces4Analysis/Corruption2.trc"
]
physical_memory = [4, 8, 16, 64, 128, 512, 2048, 4096]
percentage_used = [10, 20, 30, 40, 50, 60, 70, 80, 90]
time_slice = [-1, 50, 150, 300, 600]

rows = []

for physical_mem in physical_memory:
    for percent in percentage_used:
        for time in time_slice:
            row = main(
                cache_size = 64,
                block_size= 16,
                associativity = 4,
                replacement_policy= "rr",
                physical_mem_size=physical_mem,
                phys_mem_used_percent=percent,
                time_slice=time,
                trace_files = trace_files
            )
            
            rows.append({
                'physical_memory': physical_mem,
                'percent_used': percent,
                'time_slice': time,
                **row,
            })


pd.DataFrame(rows).to_csv(f"physical_mem_results.csv", index=False)