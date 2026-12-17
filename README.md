# Warehouse pick-pack flow: discrete-event simulation (synthetic)

**All data and parameters are invented. This is not any real company's operation.**

## Question
In a pick (3 stations) -> pack (2 stations) flow, is it better to add a pick station or a pack station?

## Model
- SimPy; Poisson arrivals at 65 orders/hour for an 8-hour shift, one FIFO queue per stage
- Gamma task times: pick mean 3.0 min, pack mean 1.8 min, CV 0.5
- Nominal capacity: pick 60/hr, pack 66.7/hr
- 30 replications; every design sees the same orders (common random numbers)
- Shift starts empty; after arrivals stop, remaining orders are finished

## Results (means of 30 shifts)
| Design (pick, pack) | Throughput/hr | Mean cycle (min) | Pick queue | Pack queue | Pick util | Pack util |
|---|---|---|---|---|---|---|
| Baseline (3, 2) | 57.8 | 29.8 | 22.8 | 1.6 | 98% | 87% |
| Add pick (4, 2) | 61.7 | 13.8 | 1.7 | 7.7 | 80% | 93% |
| Add pack (3, 3) | 58.1 | 28.2 | 22.8 | 0.1 | 98% | 58% |
| Add both (4, 3) | 63.5 | 6.6 | 1.7 | 0.2 | 80% | 64% |

**Finding:** picking is the baseline constraint. Adding a pick station cuts mean cycle time by about 54%,
and the constraint moves to packing. Adding a pack station alone changes little.

![results](results.png)

## Cost comparison (assumed costs)
| Option | Extra cost per year at Rs 300/hr overtime | Break-even overtime rate |
|---|---|---|
| Add pick station | Rs 3,17,460 | about Rs 511/hr |
| Add pack station | Rs 8,28,680 | never |
| Add both | Rs 8,14,100 | about Rs 675/hr |

An extra pick station shortens cycle time but does not pay back on overtime savings alone at Rs 300/hr.

## Files
- `warehouse_sim.py`: simulation, validation and demand sweep
- `results_summary.csv`, `results_demand_sweep.csv`: outputs
- [Cost model (Excel)](cost_model.xlsx): simulation times are entered as values
- [Process map and recommendation](recommendation.md)
- [DMAIC summary and proposed control plan](dmaic.md)

## Check
With exponential task times, simulated pick wait at 45 orders/hour (2.26 min) matches the Erlang C formula (2.27 min).

## Limitations
- No travel distance, batching, breaks, breakdowns, finite buffers or labour cost
- Demand is flat; real arrivals peak during the day
- Baseline demand exceeds pick capacity, so queues grow all shift and cycle time depends on shift length
- Utilisation and throughput are measured within the 8-hour window

## Run
    pip install -r requirements.txt
    python warehouse_sim.py