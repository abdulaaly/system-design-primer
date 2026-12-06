# Latency Numbers, Powers of Two, and Capacity Shortcuts

Source: `donnemartin/system-design-primer` (`README.md` Appendix & Solution Guides).

## Handy Traffic & Time Conversions

- **Seconds per day:** `86,400` ($\approx 10^5$ for quick mental checks)
- **Seconds per month:** `2.5 million` ($\approx 30 \times 86,400 = 2.592\text{M}$)
- **Request rate rules of thumb:**
  - `1 req/s` $\approx$ **2.5M req/month**
  - `40 req/s` $\approx$ **100M req/month**
  - `400 req/s` $\approx$ **1B req/month**
  - `4,000 req/s` $\approx$ **10B req/month**

## Powers of Two Table

| Power | Exact Value | Approx Value | Bytes |
| :--- | :--- | :--- | :--- |
| $2^7$ | 128 | — | — |
| $2^8$ | 256 | — | — |
| $2^{10}$ | 1,024 | 1 thousand | 1 KB |
| $2^{16}$ | 65,536 | — | 64 KB |
| $2^{20}$ | 1,048,576 | 1 million | 1 MB |
| $2^{30}$ | 1,073,741,824 | 1 billion | 1 GB |
| $2^{32}$ | 4,294,967,296 | — | 4 GB |
| $2^{40}$ | 1,099,511,627,776 | 1 trillion | 1 TB |

## Latency Numbers Every Programmer Should Know

| Operation | Latency (ns) | Latency (us / ms) | Relative Cost |
| :--- | :--- | :--- | :--- |
| L1 cache reference | 0.5 ns | — | — |
| Branch mispredict | 5 ns | — | — |
| L2 cache reference | 7 ns | — | 14× L1 cache |
| Mutex lock/unlock | 25 ns | — | — |
| Main memory reference | 100 ns | — | 20× L2, 200× L1 |
| Compress 1 KB with Zippy | 10,000 ns | 10 µs | — |
| Send 1 KB over 1 Gbps network | 10,000 ns | 10 µs | — |
| Read 4 KB randomly from SSD | 150,000 ns | 150 µs | ~1 GB/s SSD |
| Read 1 MB sequentially from memory | 250,000 ns | 250 µs | ~4 GB/s RAM |
| Round trip within same datacenter | 500,000 ns | 500 µs (0.5 ms) | 2,000 RTT/s |
| Read 1 MB sequentially from SSD | 1,000,000 ns | 1,000 µs (1 ms) | 4× memory |
| HDD seek | 10,000,000 ns | 10 ms | 20× datacenter RTT |
| Read 1 MB sequentially from 1 Gbps net | 10,000,000 ns | 10 ms | 40× memory, 10× SSD |
| Read 1 MB sequentially from HDD | 30,000,000 ns | 30 ms | 120× memory, 30× SSD |
| Send packet CA → Netherlands → CA | 150,000,000 ns | 150 ms | 6–7 RTT/s worldwide |

## Quick Throughput Takeaways

- **Sequential RAM:** ~4 GB/s (250 µs per 1 MB)
- **Sequential SSD:** ~1 GB/s (1 ms per 1 MB — 4× slower than RAM)
- **1 Gbps Ethernet:** ~100 MB/s (10 ms per 1 MB)
- **Sequential HDD:** ~30 MB/s (30 ms per 1 MB — 120× slower than RAM)
- **Datacenter RTT:** ~0.5 ms (~2,000 round trips/sec)
- **Intercontinental RTT:** ~150 ms (~6–7 round trips/sec)
