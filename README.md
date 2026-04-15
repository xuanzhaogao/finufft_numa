# FINUFFT NUMA Benchmark Reproduction

This repo contains only the scripts and results needed to reproduce the 3D FINUFFT multi-thread scaling study on `worker7024`.

## Layout

- `scripts/build_finufft.sh`: clone and build upstream FINUFFT in a disposable work directory.
- `scripts/run_finufft_3d_numa_bench.sh`: run the 3D type-1 and type-2 thread sweep.
- `scripts/plot_finufft_3d_numa.py`: generate figures from the saved CSV files.
- `results/`: benchmark CSV files and generated figures.

## Reproduce

Run these commands from an interactive allocation on `worker7024`:

```bash
./scripts/build_finufft.sh
./scripts/run_finufft_3d_numa_bench.sh
python3 ./scripts/plot_finufft_3d_numa.py
```

The benchmark script uses:

- `gcc/13.3.0`
- `fftw`
- `openmpi`
- `cmake/3.31.6`

and runs:

- 3D type-1
- 3D type-2
- `N1=N2=N3=192`
- `M=8e6`
- `tol=1e-6`
- threads: `1 2 4 8 16 24 32 48 64 96`

## Notes

- Up to `48` threads, the script binds execution to socket 0 and memory to NUMA node 0.
- Above `48` threads, the script binds across both sockets and uses `--interleave=all`.
- The upstream FINUFFT checkout and build live under `_work/` and can be deleted safely after the run.
