# Process map and recommendation (synthetic study)

```mermaid
flowchart LR
  A[Order arrives] --> Q1[/Wait for picker<br>avg 22.8 orders/]
  Q1 --> P["PICK: 3 stations, 3.0 min<br>98% busy: BOTTLENECK"]
  P --> Q2[/Wait for packer<br>avg 1.6 orders/]
  Q2 --> K[PACK: 2 stations, 1.8 min<br>87% busy] --> D[Ready for dispatch]
  style P fill:#f8d7da,stroke:#b02a37,color:#000
```
Dispatch is outside the simulation.

## Problem
65 orders arrive per hour; picking can handle 60. Work-in-progress builds up before picking (waiting waste)
and the shift runs about 51 minutes over.

## Options (assumed costs, see cost_model.xlsx)
| Option | Cycle time | Extra cost per year |
|---|---|---|
| Add pick station | 29.8 to 13.8 min | about Rs 3.2 lakh |
| Add pack station | 29.8 to 28.2 min | about Rs 8.3 lakh |
| Add both | 29.8 to 6.6 min | about Rs 8.1 lakh |

## Recommendation
1. Do not add a pack station alone: it does not relieve the bottleneck.
2. First test low-cost changes at picking (pick-path, slotting, moving support tasks away from pickers).
3. Add a pick station if faster dispatch is worth about Rs 3.2 lakh a year, or if overtime costs more than
   about Rs 511 per operator-hour (assumed today: Rs 300). On overtime savings alone it does not pay back.
4. After any change, re-measure packing, which becomes the next constraint.

## Caveats
Costs are invented. Overtime assumes every operator stays until the last order is packed.
Step 2 ideas were not simulated. No safety or layout study was done.
