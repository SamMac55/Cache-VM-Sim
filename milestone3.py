"""
AI Disclosure
1. Samantha asked Claude if the setup for the code skeleton smelled right.
2. AI helped Gerald with testing scripts. It provided the script after Gerald made the code and explained what he needed to 
    accomplish in his classes.
3. AI helped with the split_address and retrieve_rows_touched functions to do the bit masking
4. AI helped Samantha realize that unused blocks means the ones that were never populated, which inspires the populated matrix
5. Sofia used Grammarly on the report
"""
import math
import random

class Cache:
    def __init__(
        self,
        total_blocks: int,
        rows: int,
        associativity: int,
        index_bits: int,
        tag_bits: int,
        block_size: int,
        overhead_size: int,
        eviction_policy: str, #either rr or r
        
    ):
        self.total_blocks = total_blocks
        self.rows = rows
        self.associativity = associativity
        self.index_bits = index_bits
        self.tag_bits = tag_bits
        self.block_size = block_size
        self.offset_bits = int(math.log2(block_size))
        self.overhead_per_block = overhead_size / total_blocks
        self.eviction_policy = eviction_policy
        
        # Since we don't actually care about the data in the cache, we will just store the tag in it
        self.cache = [[None] * self.associativity for _ in range(self.rows)]
        
        # If we do round robin, we need a pointer to which column is the next in line
        # for eviction
        self.round_robin = [0] * self.rows
        
        # we can consider adding random later dw aboout it rn
        
        self.clock_cycles = 0
        self.hits = 0
        self.compulsory_misses = 0
        self.conflict_misses = 0
        
        # need this for the averages later.
        self.num_row_accesses = 0
        self.src_bytes_read = 0
        self.dst_bytes_read = 0
        self.inst_bytes_read = 0
        self.total_addresses = 0
    
        # This is added after realizing that "unused" means literally never used
        self.populated = [[False] * self.associativity for i in range(self.rows)]

        # Completed GW
    def process_addr(self, physical_addr: int, inst_type: str, bytes: int = 4):

        # Calculate processing penalty
        if inst_type == "inst":
            processing_penalty = 2
        else:
            processing_penalty = 1

        self.clock_cycles += processing_penalty

        # Keep track of bytes read
        if inst_type == "src":
            self.src_bytes_read += bytes
        elif inst_type == "dst":
            self.dst_bytes_read += bytes
        elif inst_type == "inst":
            self.inst_bytes_read += bytes

        self.total_addresses += 1

        # Find all blocks being accessed
        rows = self.retrieve_rows_touched(physical_addr, bytes)
        self.num_row_accesses += len(rows)

        # Calculate the miss penalty
        miss_penalty = 4 * math.ceil(self.block_size / 4)

        # Process each block
        for address in rows:

            tag, index, offset = self.split_address(address)
            success = False

            # Check for a cache hit
            for col in range(self.associativity):
                if self.cache[index][col] == tag:
                    self.hits += 1
                    self.clock_cycles += 1
                    success = True
                    break

            # Move to the next block if we got a hit
            if success:
                continue

            # Check for an empty block
            for col in range(self.associativity):
                if self.cache[index][col] is None:
                    self.cache[index][col] = tag
                    self.compulsory_misses += 1
                    self.clock_cycles += miss_penalty
                    success = True
                    # Added to say that yes after compulsory miss this has been used at least once!
                    self.populated[index][col] = True
                    break

            # If no empty block exists, replace a block
            if not success:

                # Select a random column if using random replacement
                if self.eviction_policy == "rnd":
                    col = random.randrange(self.associativity)

                # Otherwise use round robin replacement
                else:
                    col = self.round_robin[index]
                    self.round_robin[index] += 1
                    self.round_robin[index] %= self.associativity

                self.cache[index][col] = tag
                self.conflict_misses += 1
                self.clock_cycles += miss_penalty

    # Completed GW
    def split_address(self, physical_addr: int) -> tuple:
        #TODO: I suggest looking up how to use bit masking and shifting to split the address
        # Add this to the AI disclosure

        # Get the offset bits
        offset = physical_addr & ((1 << self.offset_bits) - 1)

        # Remove offset bits and get index bits
        index = physical_addr >> self.offset_bits
        index = index & ((1 << self.index_bits) - 1)

        # Remove offset and index bits to get tag
        tag = physical_addr >> (self.offset_bits + self.index_bits)

        return tag, index, offset
    
    # Completed GW
    def retrieve_rows_touched(self, physical_addr: int, bytes: int) -> list:
        # Find the first block
        first = physical_addr >> self.offset_bits

        # Find the last block
        last = (physical_addr + bytes - 1) >> self.offset_bits

        rows = []

        # Get the starting address of each block touched
        for block in range(first, last + 1):
            address = block << self.offset_bits
            rows.append(address)

        return rows

    # Completed GW
    def calc_CPI(self, num_instructions: int) -> float:

        # Prevent division by zero
        if num_instructions == 0:
            return 0.0

        total = self.clock_cycles / num_instructions
        return total
        
    # Completed GW
    def invalidate_blocks(self, physical_page: int, page_size: int):
        # Find the starting address of the page
        start = physical_page * page_size

        # Find how many blocks the page contains
        num_blocks = page_size // self.block_size

        # Loop through all blocks in the page
        for block in range(num_blocks):
            address = start + (block * self.block_size)

            tag, index, offset = self.split_address(address)

            # Remove matching tags from the cache
            for col in range(self.associativity):
                if self.cache[index][col] == tag:
                    self.cache[index][col] = None

    # Complete GW
    def get_hit_rate(self) -> float:

        # Prevent division by zero
        if self.num_row_accesses == 0:
            return 0.0

        total = self.hits * 100
        total = total / self.num_row_accesses
        return total
            
    # Completed GW
    def get_miss_rate(self) -> float:

        # No misses if no cache accesses occurred
        if self.num_row_accesses == 0:
            return 0.0

        total = 100 - self.get_hit_rate()
        return total

    # Complete GW
    # OLD UNUSED BLOCKS BEFORE REALIZING THAT UNUSED MEANS NEVER EVER USED
    # def count_unused_blocks(self) -> int:
    #     total = 0

    #     for row in self.cache:
    #         for tag in row:
    #             if tag is None:
    #                 total += 1

    #     return total
    
    # Updated unused blocks
    def count_unused_blocks(self):
        return sum(row.count(False) for row in self.populated)
    
    # Completed GW
    def get_unused_kb(self) -> int:
        total = self.block_size + self.overhead_per_block
        total = self.count_unused_blocks() * total
        total = total / 1024
        return total

    # Completed GW
    def get_unused_blocks(self) -> int | float:
        # todo return self.count_unused_blocks() / self.total_blocks
        total = self.count_unused_blocks() / self.total_blocks
        return total
