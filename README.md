# CO5115 BTL: Grid-based CCPP (STC, Wavefront, BA*)

1. Ngô Phú Chiến - 2670258
2. Bùi Võ Công Phu - 2670351

Complete Coverage Path Planning.

Require Python >= 3.12 with [uv](https://docs.astral.sh/uv/):

```
uv sync
```

Sample MovingAI at `data/maps/` (source: https://movingai.com/benchmarks/grid2D.html).

## Metrics
- coverage: percent of target cells visited.
- length: number of steps.
- turns: number of heading changes (a 180 degree turn counts as 1).
- overlap: revisits divided by distinct cells visited (percent).
