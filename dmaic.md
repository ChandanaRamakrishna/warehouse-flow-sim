# DMAIC summary (synthetic study)

| Step | What was done |
|---|---|
| Define | Orders wait too long and the shift runs over. Goal: shorter cycle time at acceptable cost |
| Measure | Baseline: 29.8 min cycle time, 57.8 orders/hr, 51 min overrun |
| Analyze | Picking capacity (60/hr) is below demand (65/hr). Main waste: waiting; queued orders are inventory |
| Improve | Simulated options: extra pick station gives 13.8 min; extra pack station gives 28.2 min |
| Control | Proposed plan below. Not implemented |

## Proposed control plan
Trigger values are assumptions to start with, assuming a pick station has been added.

| Measure | Check | Trigger | Action |
|---|---|---|---|
| Orders arriving | Hourly | Above 65/hr | Plan extra labour |
| Pick queue | Hourly | Above 5 orders | Move support staff to picking |
| Pack queue | Hourly | Above 15 orders | Add a packer; check packing is not the new bottleneck |
| 90th percentile cycle time | Daily | Above 25 min | Review the cause with the shift lead |
