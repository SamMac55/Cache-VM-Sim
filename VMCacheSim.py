from argparse import ArgumentParser
from pathlib import Path

import calculate
import print_milestones
from milestone2 import VMSim
#Completed CH
from milestone3 import Cache

def main(
    cache_size: int,
    block_size: int,
    associativity: int,
    replacement_policy: str,
    physical_mem_size: int,
    phys_mem_used_percent: float,
    time_slice: int,
    trace_files: list,
):
    """
    Orchestration function for the program.
    """
    # Constants
    cost_per_kb = 0.07
    page_table_entries = 512 * 1024
    
    ### MILESTONE 1 ###
    # Cache calculations
    total_blocks = calculate.calc_total_blocks(cache_size, block_size)
    index_bits = calculate.calc_index(cache_size, block_size, associativity)
    rows = calculate.calc_num_rows(index_bits)
    tag_bits = calculate.calc_tag_size(physical_mem_size, index_bits, block_size)
    overhead = calculate.calc_overhead(total_blocks, tag_bits)
    cache_implementation_size = calculate.calc_implementation_memory_size(cache_size, overhead)
    cost = calculate.calc_cost(cache_implementation_size, cost_per_kb)
    
    # Physical Memory calculations
    num_physical_pages = calculate.calc_num_physical_pages(physical_mem_size)
    system_pages = calculate.calc_num_pages_system(phys_mem_used_percent, num_physical_pages)
    entry_size = calculate.calc_size_of_entry(num_physical_pages)
    total_ram = calculate.calc_total_ram(entry_size, len(trace_files), page_table_entries)
    
    ## MILESTONE 3 setup
    #Completed CH
    cache = Cache(
        total_blocks,
        rows,
        associativity,
        index_bits,
        tag_bits,
        block_size,
        overhead,
        replacement_policy
    )
    ### MILESTONE 2 ###
    # Milestone 2 setup
    sim = VMSim(
        trace_files,
        num_physical_pages,
        system_pages,
        time_slice,
        entry_size,
        cache
    )

    result = sim.run()

    # Print everything out
    ### MILESTONE 1 ###
    print_milestones.print_header(trace_files)
    print_milestones.print_cache_input_params(
        cache_size = cache_size,
        block_size = block_size,
        associativity = associativity,
        replacement_policy = replacement_policy,
        physical_memory = physical_mem_size,
        percent_memory_used = phys_mem_used_percent,
        instructions_time_slice = time_slice
    )
    print_milestones.print_cache_calculated_values(
        total_blocks = total_blocks,
        tag_size = tag_bits,
        index_size = index_bits,
        total_rows = rows,
        overhead_size = overhead,
        implementation_mem_size = cache_implementation_size,
        cost_total = cost,
        cost_per_KB = cost_per_kb,
    )
    print_milestones.print_physical_mem_calculated_vals(
        num_physical_pages = num_physical_pages,
        num_system_pages = system_pages,
        size_of_page_table_entry = entry_size,
        total_ram = total_ram,
    )
    ### MILESTONE 2 ###
    """
    call print_milestones.print_vm_sim_results() and unpack the result
    given from the run() call by doing something like:
    physical_pages_by_sys = sim_result['system_pages'],
    ...
    traces_results = sim_result['trace_results'],
    """

    print_milestones.print_vm_sim_results(
        physical_pages_by_sys=result['system_pages'],
        pages_for_user=result['user_pages'],
        virtual_pages_mapped=result['virtual_pages_mapped'],
        page_table_hits=result['hits'],
        pages_from_free=result['free'],
        total_page_faults=result['faults'],
        traces_results=result['trace_results']
    )
    
    #Completed CH
    num_instructions = sum(len(p.instructions) for p in sim.processes)
    cpi = cache.calc_CPI(num_instructions)

    total_kb = cache.total_blocks * (
        cache.block_size + cache.overhead_per_block
    ) / 1024

    unused_kb = cache.get_unused_kb()
    unused_kb_percent = cache.get_unused_blocks() * 100
    waste = unused_kb * cost_per_kb

    unused_cache_space = (
        f'{unused_kb:.2f} KB / {total_kb:.2f} KB = '
        f'{unused_kb_percent:.2f}% Waste: ${waste:.2f}/chip'
    )

    unused_cache_blocks = (
        f'{cache.count_unused_blocks()} / {cache.total_blocks}'
    )

    #Completed CH
    print_milestones.print_cache_sim_results(
        total_accesses=cache.num_row_accesses,
        total_addresses=cache.total_addresses,
        instruction_bytes=cache.inst_bytes_read,
        src_dst_bytes=cache.src_bytes_read + cache.dst_bytes_read,
        cache_hits=cache.hits,
        cache_misses=cache.compulsory_misses + cache.conflict_misses,
        compulsory_missses=cache.compulsory_misses,
        conflict_misses=cache.conflict_misses,
        hit_rate=cache.get_hit_rate(),
        miss_rate=cache.get_miss_rate(),
        cpi=cpi,
        num_instructions=num_instructions,
        unused_cache_space=unused_cache_space,
        unused_cache_blocks=unused_cache_blocks
    )
    
    # Return only used for the experiments!!
    return {
        'vm_sim_hits': result['hits'],
        'vm_sim_compulsory': result['free'],
        'page_faults': result['faults'],
        'cache_hits': cache.hits,
        'cache_misses': cache.conflict_misses + cache.compulsory_misses,
        'compulsory_misses': cache.compulsory_misses,
        'conflict_misses': cache.conflict_misses,
        'hit_rate': cache.get_hit_rate(),
        'miss_rate': cache.get_miss_rate(),
        'cpi': cache.calc_CPI(num_instructions),
        'unused_cache_space': unused_kb,
        'unused_cache_percent': unused_kb_percent,
        'waste': waste,
        'unused_blocks': cache.count_unused_blocks(),
    }
    
def cli():
    """
    Command Line entry-point for the simulator.
    """
    parser = ArgumentParser(description="Cache/VM Simulator")
    parser.add_argument(
        "-s",
        help = "Cache size in KB",
        type = int,
        choices = [8, 16, 32, 64, 128, 256, 512, 1024, 2048, 4096, 8192],
        required = True,
    )
    parser.add_argument(
        "-b",
        help = "Block size in bytes",
        type = int,
        choices = [8, 16, 32, 64],
        required = True,
    )
    parser.add_argument(
        "-a",
        help = "Associativity of the cache",
        type = int,
        choices = [1, 2, 4, 8, 16],
        required = True,
    )
    parser.add_argument(
        "-r",
        help = "Replacement policy - Round Robin or Random",
        type = str.lower,
        choices = ["rr", "rnd"],
        required = True,
    )
    parser.add_argument(
        "-p",
        help = "Physical memory size in MB",
        type = int,
        choices = [128, 256, 512, 1024, 2048, 4096], # 128 MB to 4 GB
        required = True,
    )
    # This argument will have to be checked manually...
    parser.add_argument(
        "-u",
        help = "Percentage of phyiscal memory used by the OS",
        type = float,
        required = True
    )
    parser.add_argument(
        "-n",
        help = "Instructions/Time Slice",
        required = True,
        type = int,
    )
    parser.add_argument(
        "-f",
        help = "Trace file name",
        required = True,
        type = Path,
        action = "append",
    )

    args = parser.parse_args()
    
    # Some manual validation checks before we hit main
    
    # Need 1-3 trace files
    if len(args.f) > 3 or len(args.f) < 1:
        parser.error(f"Expected 1-3 trace files, recieved: {len(args.f)}.")
    
    # System percentage needs to be 0-100
    sys_percent = args.u
    if sys_percent < 0 or sys_percent > 100:
        parser.error("Percentage of physical memory used by the OS must be 0-100")
    
    for file in args.f:
        if not Path(file).is_file():
            parser.error(f"{file} doesn't exist.")
    
    # Cache size must be less than physical memory size
    if args.s*1024 >= args.p*2**20:
        parser.error("Cache size must be less than physical memory size")
    main(
        cache_size = args.s,
        block_size = args.b,
        associativity = args.a,
        replacement_policy = args.r,
        physical_mem_size = args.p,
        phys_mem_used_percent = sys_percent,
        time_slice = args.n,
        trace_files = args.f
    )
    
if __name__ == "__main__":
    cli()