
from milestone3 import Cache
import math

# Create a test cache
cache = Cache(
    total_blocks=8,
    rows=4,
    associativity=2,
    index_bits=2,
    tag_bits=26,
    block_size=16,
    overhead_size=16,
    eviction_policy="rr"
)

# Test 1: Constructor
assert cache.offset_bits == 4
assert cache.overhead_per_block == 2
assert len(cache.cache) == 4
assert len(cache.cache[0]) == 2
assert cache.eviction_policy == "rr"
assert cache.clock_cycles == 0
print("PASS: Constructor")


# Test 2: split_address
assert cache.split_address(0xAB) == (2, 2, 11)
assert cache.split_address(0x00) == (0, 0, 0)
assert cache.split_address(0x40) == (1, 0, 0)
print("PASS: split_address")


# Test 3: retrieve_rows_touched
assert cache.retrieve_rows_touched(0, 4) == [0]
assert cache.retrieve_rows_touched(14, 4) == [0, 16]
assert cache.retrieve_rows_touched(14, 20) == [0, 16, 32]
print("PASS: retrieve_rows_touched")


# Test 4: count_unused_blocks
assert cache.count_unused_blocks() == 8

cache.cache[0][0] = 1
assert cache.count_unused_blocks() == 7

cache.cache[0][0] = None
print("PASS: count_unused_blocks")


# Test 5: get_unused_blocks
assert cache.get_unused_blocks() == 1.0

cache.cache[0][0] = 1
assert cache.get_unused_blocks() == 0.875

cache.cache[0][0] = None
print("PASS: get_unused_blocks")


# Test 6: get_unused_kb
expected = (8 * (16 + 2)) / 1024
assert math.isclose(cache.get_unused_kb(), expected)
print("PASS: get_unused_kb")


# Test 7: calc_CPI
cache.clock_cycles = 500

assert math.isclose(cache.calc_CPI(56), 500 / 56)
assert cache.calc_CPI(100) == 5.0
print("PASS: calc_CPI")


# Test 8: get_hit_rate
cache.hits = 850
cache.num_row_accesses = 1000

assert cache.get_hit_rate() == 85.0
print("PASS: get_hit_rate")


# Test 9: get_miss_rate
assert cache.get_miss_rate() == 15.0
print("PASS: get_miss_rate")


# Create a fresh cache for processing tests
cache = Cache(8, 4, 2, 2, 26, 16, 16, "rr")


# Test 10: process_addr - compulsory miss
cache.process_addr(0, "src")

assert cache.compulsory_misses == 1
assert cache.hits == 0
assert cache.cache[0][0] == 0
assert cache.clock_cycles == 17
print("PASS: process_addr - compulsory miss")


# Test 11: process_addr - cache hit
cache.process_addr(0, "src")

assert cache.hits == 1
assert cache.clock_cycles == 19
print("PASS: process_addr - cache hit")


# Test 12: process_addr - conflict miss
cache.process_addr(64, "dst")
cache.process_addr(128, "inst")

assert cache.compulsory_misses == 2
assert cache.conflict_misses == 1
assert cache.cache[0] == [2, 1]
assert cache.round_robin[0] == 1
assert cache.clock_cycles == 54
print("PASS: process_addr - conflict miss")


# Test 13: Round robin pointer wraparound
cache.process_addr(192, "src")

assert cache.conflict_misses == 2
assert cache.cache[0] == [2, 3]
assert cache.round_robin[0] == 0
print("PASS: round robin eviction")


# Test 14: Byte and address counters
assert cache.src_bytes_read == 12
assert cache.dst_bytes_read == 4
assert cache.inst_bytes_read == 4
assert cache.total_addresses == 5
assert cache.num_row_accesses == 5
print("PASS: byte and address counters")


# Test 15: Access crossing two cache blocks
cache = Cache(8, 4, 2, 2, 26, 16, 16, "rr")

cache.process_addr(14, "src", 4)

assert cache.num_row_accesses == 2
assert cache.total_addresses == 1
assert cache.compulsory_misses == 2
assert cache.src_bytes_read == 4
assert cache.clock_cycles == 33
print("PASS: multi-block access")


# Test 16: invalidate_blocks
cache = Cache(8, 4, 2, 2, 26, 16, 16, "rr")

cache.process_addr(0, "src")
cache.process_addr(16, "src")
cache.process_addr(64, "src")

cache.invalidate_blocks(0, 64)

assert cache.cache[0][0] is None
assert cache.cache[1][0] is None
assert cache.cache[0][1] == 1
assert cache.count_unused_blocks() == 7
print("PASS: invalidate_blocks")


# Test 17: Combined calculations
assert cache.get_hit_rate() == 0.0
assert cache.get_miss_rate() == 100.0
assert cache.get_unused_blocks() == 0.875
assert math.isclose(cache.get_unused_kb(), 126 / 1024)
assert cache.calc_CPI(3) == 17.0
print("PASS: combined calculations")


# Test 18: Zero instructions
cache = Cache(8, 4, 2, 2, 26, 16, 16, "rr")

assert cache.calc_CPI(0) == 0.0
print("PASS: Zero instructions")


# Test 19: Zero cache accesses
assert cache.get_hit_rate() == 0.0
assert cache.get_miss_rate() == 0.0
print("PASS: Zero cache accesses")


# Test 20: Random replacement
from unittest.mock import patch

cache = Cache(8, 4, 2, 2, 26, 16, 16, "rnd")

cache.process_addr(0, "src")
cache.process_addr(64, "src")

with patch("milestone3.random.randrange", return_value=1) as mock_random:
    cache.process_addr(128, "src")
    mock_random.assert_called_once_with(2)

assert cache.conflict_misses == 1
assert cache.cache[0] == [0, 2]
assert cache.round_robin[0] == 0

print("PASS: Random replacement")

print("\nALL 20 TESTS PASSED!")
