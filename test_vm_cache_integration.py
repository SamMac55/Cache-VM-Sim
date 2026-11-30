1
2
3
4
5
6
7
8
9
10
11
12
13
14
15
16
17
18
19
20
21
22
23
24
25
26
27
28
29
30
31
32
33
34
35
36
37
38
39
40
41
42
43
44
45
46
47
48
49
50
51
52
53
54
55
56
57
58
59
60
61
62
63
64
65
66
67
68
69
70
71
72
73
74
75
76
77
78
79
80
81
82
83
84
85
86
87
88
89
90
91
92
93
94
95
96
97
98
99
100
101
from collections import deque
from milestone2 import VMSim, Process, Instruction, page_table_entries
from milestone3 import Cache


def make_sim(batches, pages=2):
    cache = Cache(8, 4, 2, 2, 26, 16, 16, 'rr')
    sim = VMSim([], pages, 0, 1, 19, cache)
    for pid, instructions in enumerate(batches):
        p = Process.__new__(Process)
        p.pid = pid
        p.name = f'test{pid}.trc'
        p.instructions = instructions
        p.instruction_position = 0
        p.page_table = [None] * page_table_entries
        sim.processes.append(p)
        sim.used_pages[pid] = deque()
    return sim, cache


# Test 1: Instruction types, lengths, and missing addresses
sim, cache = make_sim([[Instruction(3, '00001000', '00001004', '00001008'),
                        Instruction(2, '00001000')]])
p = sim.processes[0]
sim.run_single_process(p)
print("Instruction bytes:", cache.inst_bytes_read)
print("Source bytes:", cache.src_bytes_read)
print("Destination bytes:", cache.dst_bytes_read)
print("Total translations:", sim.total_translations)
print("Total cache addresses:", cache.total_addresses)
assert (cache.inst_bytes_read, cache.src_bytes_read, cache.dst_bytes_read) == (3, 4, 4)
assert cache.total_addresses == 3
sim.run_single_process(p)
assert cache.total_addresses == 4
assert cache.inst_bytes_read == 5
print('PASS 1: Instruction types, lengths, and missing addresses')

# Test 2: Free page allocation and physical address translation
sim, cache = make_sim([[Instruction(3, '00001000'), Instruction(2, '00002014')]])
p = sim.processes[0]
sim.run_single_process(p)
sim.run_single_process(p)
assert p.page_table[1] == 0 and p.page_table[2] == 1
assert sim.pages_from_free == 2 and sim.free_pool == []
tag, index, _ = cache.split_address(4096 + 20)
assert tag in cache.cache[index]
print('PASS 2: Free allocation and physical address translation')

# Test 3: Page table hit and cache hit
sim, cache = make_sim([[Instruction(3, '00001004')] * 2])
p = sim.processes[0]
sim.run_single_process(p)
sim.run_single_process(p)
assert sim.page_table_hits == 1 and sim.pages_from_free == 1
assert cache.hits == 1 and cache.compulsory_misses == 1
assert cache.clock_cycles == 21
print('PASS 3: Page table and cache hits')

# Test 4: Page fault penalty and same-process replacement
sim, cache = make_sim([[Instruction(1, '00001000'), Instruction(1, '00002000')]], 1)
p = sim.processes[0]
sim.run_single_process(p)
before = cache.clock_cycles
sim.run_single_process(p)
assert sim.page_faults == 1
assert cache.clock_cycles - before == 118
assert p.page_table[1] is None and p.page_table[2] == 0
assert cache.hits == 0 and cache.compulsory_misses == 2
print('PASS 4: Page fault penalty and same-process replacement')

# Test 5: Replacement from another process
sim, cache = make_sim([[Instruction(1, '00001000')], [Instruction(1, '00002000')]], 1)
p, q = sim.processes
sim.run_single_process(p)
sim.run_single_process(q)
assert p.page_table[1] is None and q.page_table[2] == 0
assert not sim.used_pages[p.pid]
assert list(sim.used_pages[q.pid]) == [(0, 2)]
assert sim.page_faults == 1 and cache.hits == 0
print('PASS 5: Replacement from another process')

# Test 6: Cleanup returns pages and records statistics
sim, cache = make_sim([[Instruction(1, '00001000')]], 1)
p = sim.processes[0]
sim.run_single_process(p)
sim.cleanup(p)
assert sim.free_pool == [0] and p.page_table[1] is None
assert not sim.used_pages[p.pid]
assert sim.trace_results[0]['used_page_table_entries'] == 1
print('PASS 6: Cleanup and statistics')

# Test 7: Complete simulation with a page reused by another process
# Released pages must not cause false cache hits in the next process.
sim, cache = make_sim([[Instruction(1, '00001000')], [Instruction(1, '00002000')]], 1)
result = sim.run()
assert result['virtual_pages_mapped'] == 2 and result['free'] == 2
assert result['faults'] == 0 and len(result['trace_results']) == 2
assert cache.hits == 0, 'Stale cache hit: cleanup must invalidate pages when other processes remain.'
print('PASS 7: Full simulation and safe page reuse')

# Test 8: Preserve final cache contents for usage statistics
assert cache.count_unused_blocks() == 7, 'Final cleanup erased cache usage statistics.'
print('PASS 8: Final cache usage preserved')

print('\nALL 8 TESTS PASSED!')
