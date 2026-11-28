# Topological Vulnerability and Spectral Resilience Optimization of the Central Kathmandu Road Network

[![Paper PDF](https://img.shields.io/badge/Paper-PDF-blue)](paper/main.pdf)
[![Interactive Map](https://img.shields.io/badge/Interactive_Map-Live_Demo-crimson)](https://sagar-aryal.github.io/kathmandu-road-resilience/)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-green)](src/resilience_pipeline.py)

**Author:** Sagar Aryal (`sa5322895@gmail.com`)  
**Study Area:** 2 km radius around Maitighar Mandala, Kathmandu, Nepal (27.6947° N, 85.3198° E)

## Overview

This repository hosts the reproducible Python pipeline, candidate edge coordinates, interactive geospatial map, and LaTeX manuscript evaluating structural road-network vulnerability and spectral optimization in central Kathmandu (**N = 2,487** intersections, **M = 3,193** undirected road segments).

- **[Explore the Live Interactive Map](https://sagar-aryal.github.io/kathmandu-road-resilience/)**
- **[Read the Full Research Paper (PDF)](paper/main.pdf)**
- **[Download the 5 Optimal Fiedler Links (CSV)](data/fiedler_links.csv)**

## Key Findings

1. **Targeted vs. Random Collapse:** Due to low baseline connectivity (average degree **⟨k⟩ = 2.57**), removing the top 15% of high-betweenness intersections collapses physical global efficiency by **76.9%** (from `0.5583 km⁻¹` to `0.1287 km⁻¹`), compared to a **55.1%** reduction under uniform random closures (`0.2507 ± 0.0250 km⁻¹`).
2. **Sub-Zone Symmetry:** Partitioning the network along latitude **27.695° N** reveals nearly identical structural fragility across the Northern administrative grid (**27.0%** efficiency retention, `⟨k⟩ = 2.54`) and the Southern river corridor (**27.9%** efficiency retention, `⟨k⟩ = 2.55`).
3. **Spectral Fiedler Optimization (≤ 300 m Budget):** Adding **k = 5** spectral links (`1,124.9 m` total length) increases post-attack efficiency by **+3.83%** (`0.4660 km⁻¹`) under a 10% bottleneck attack and outperforms all baselines across moderate disruption regimes (0%–6.5%), whereas local greedy bypasses yield **0.00%** improvement.

## Top 5 Recommended Spectral Fiedler Links (≤ 300 m)

| ID | Length | Start Coordinates | End Coordinates | Kathmandu Corridor |
| :-: | :-: | :-: | :-: | :--- |
| 1 | 88.9 m | `(27.6942, 85.3207)` | `(27.6950, 85.3207)` | Maitighar / Singha Durbar South |
| 2 | 247.9 m | `(27.6974, 85.3091)` | `(27.6953, 85.3083)` | Teku / Tripureshwor West |
| 3 | 287.5 m | `(27.6985, 85.3301)` | `(27.6967, 85.3322)` | Anamnagar / Bijulibazar East |
| 4 | 299.5 m | `(27.7020, 85.3292)` | `(27.6997, 85.3306)` | Ghattekulo / Maitidevi |
| 5 | 201.1 m | `(27.6879, 85.3230)` | `(27.6865, 85.3216)` | Kupondole / Thapathali South |

## Repository Structure

```text
kathmandu-road-resilience/
├── README.md                  # Project overview, results, and repository guide
├── requirements.txt           # Pinned Python dependencies
├── data/
│   └── fiedler_links.csv      # Exact GPS coordinates and lengths of the 5 optimal links
├── docs/
│   └── index.html             # Self-contained Leaflet.js map for GitHub Pages
├── src/
│   └── resilience_pipeline.py # Reproducible OSMnx, NetworkX, and Fiedler pipeline
└── paper/
    ├── main.tex               # Two-column LaTeX source
    ├── main.pdf               # Compiled 5-page manuscript
    └── figures/               # High-resolution result plots (fig1.png – fig4.png)
