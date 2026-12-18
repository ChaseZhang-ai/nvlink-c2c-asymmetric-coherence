# Asymmetric Coherence Across NVLink-C2C

[**Bucket throughput**](#bucket-throughput) · [Atomic placement](#atomic-placement) · [Data and methods](#data-and-methods) · [Rebuild the charts](#rebuild-the-charts)

**On Grace–Blackwell, 64 bytes can separate two CPU writers and still leave a CPU and GPU interfering.** Moving independent counters 128 bytes apart removed the measured penalty. In a sharded table, changing the alignment alone raised throughput **2.31× to 3.38×** across six configurations.

<picture>
  <source media="(max-width: 740px)" srcset="overview-mobile.svg">
  <img width="100%" src="overview.svg" alt="Local LPDDR. CPU–CPU latency falls from 13.2 to 4.5 ns at 64 B. CPU–GPU latency stays at 9.6 ns until 128 B, then falls to 4.5 ns.">
</picture>

The chart compares two experiments. The number on the left comes from a [16-bucket workload](buckets.csv). The bars show [CPU time per relaxed atomic add](latency.csv) on local LPDDR as the gap between writers changes.

## Bucket throughput

Each bucket holds independently updated CPU and GPU state. With 16 local buckets, changing `alignas(64)` to `alignas(128)` raised median throughput from **1,166.0 to 3,939.9 million operations/s**. The remote placement also benefited at every bucket count.

[![At 8, 16 and 32 buckets, gains are 2.62×, 3.38× and 3.29× locally and 2.31×, 2.42× and 2.56× remotely.](comparison.svg)](buckets.csv)

**Where padding matters less.** In the work-stealing ring buffer, the producer and consumer take turns. At batch size 32 on local memory, changing the alignment moved throughput from 2,719.2 to 2,711.9 thousand tasks/s (Table 5). Concurrent writes to neighboring fields are the case to check first.

## Atomic placement

When both processors update **one counter**, its home socket changes the split of work. For GPU 0, moving the counter to the other socket changes total throughput by only 2.0 Mops/s while the CPU share rises from **34.0% to 65.9%**. GPU 2 sits on the other socket and shows the same local-to-remote pattern.

[![CPU share rises from 34.0% to 65.9% for GPU 0 and from 39.3% to 67.4% for GPU 2 when moving from local to remote LPDDR.](placement.svg)](atomics.csv)

For a shared queue or counter, record per-processor progress alongside the total. These measurements use relaxed ordering. Changing memory ordering changes both the cost and the synchronization guarantees.

## Data and methods

*Asymmetric Coherence Across NVLink-C2C: Granularity Mismatch, Home-Node Inversion, and System-Scope Atomic Serialization on Grace-Blackwell* · manuscript v03

The study used two Grace sockets and four GB300 GPUs. GPU 0 is local to NUMA node 0 and GPU 2 to node 1. The CSVs contain selected **rounded manuscript values**. This release covers the charts and their inputs. It excludes the manuscript PDF, raw trials and CUDA benchmark sources.

| Source | What the file contains | Measurement |
| --- | --- | --- |
| [Table 2 · Exp B](latency.csv) | CPU-side relaxed system adds at four byte offsets | Median ns/op, five repeats |
| [Table 3 · Exp D and G](atomics.csv) | 32 CPU cores and 64 GPU SMs, LPDDR placements | Mops/s and CPU share, three repeats |
| [Table 5 · Exp H](buckets.csv) | 8, 16 or 32 buckets with equal counts of CPU and GPU participants | Median Mops/s and SD, five repeats |

## Rebuild the charts

Use Python 3.9 or later. The [script](draw.py) uses only the standard library.

```bash
git clone https://github.com/ChaseZhang-ai/nvlink-c2c-asymmetric-coherence.git
cd nvlink-c2c-asymmetric-coherence
python3 draw.py
```

The script checks the six speedup ratios, verifies the four atomic splits within rounding tolerance and regenerates the [wide](overview.svg) and [compact](overview-mobile.svg) overview, [bucket comparison](comparison.svg) and [placement chart](placement.svg). GPU share is 100% minus the reported CPU share. Independently rounded rates can differ from their sum by 0.1 Mops/s.
