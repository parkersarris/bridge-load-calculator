# 🌉 Bridge Load Calculator

A structural engineering tool that analyzes simply supported beams under common load cases. Computes support reactions, shear forces, bending moments, and checks sections against material yield strength.

## Features

- Supports uniform distributed loads (UDL) and point loads, individually or combined via superposition
- Material library: structural steel, reinforced concrete, timber, aluminium alloy
- Section stress check against yield strength with safety factor
- ASCII shear force diagram
- Interactive mode for guided input
- Built-in example problems (pedestrian bridge, highway overpass, concrete deck)

## Demo Output

```
════════════════════════════════════════════════════════════════════════
  🌉 BRIDGE LOAD ANALYSIS REPORT
════════════════════════════════════════════════════════════════════════
  Beam Type     : Simply Supported
  Span (L)      : 25.0 m
  Material      : Structural Steel (A36)
  Yield Strength: 250 MPa

  ── Loads ────────────────────────────────────────────────────────────
  UDL           : 10.0 kN/m  (over full span)
  Point Load    : 200.0 kN  at x = 10.0 m from A

  ── Reactions ────────────────────────────────────────────────────────
  Ra (Support A) : 245.000 kN
  Rb (Support B) : 205.000 kN
  Check ΣV = 0   : ✅ OK

  ── Internal Forces ──────────────────────────────────────────────────
  Max Shear Force   : 245.000 kN
  Max Bending Moment: 1406.250 kN·m  at x = 12.50 m

  ── Section Check (300 mm × 600 mm rectangular) ──────────────────────
  Section Modulus S : 18000.0 cm³
  Bending Stress σ  : 78.13 MPa
  Yield Strength fy : 250 MPa
  Safety Factor     : 3.20  →  ✅ SAFE
```

## Usage

```bash
# Interactive mode (recommended for first use)
python bridge.py --interactive

# Command line — UDL only
python bridge.py --span 20 --udl 15 --material steel

# Command line — UDL + point load
python bridge.py --span 25 --udl 10 --point-load 200 --point-pos 10 --material steel

# Run built-in examples
python bridge.py --examples

# List available materials
python bridge.py --list-materials
```

## Engineering Theory

- **Beam model**: Euler-Bernoulli simply supported beam
- **Reactions**: Calculated from static equilibrium (ΣFy = 0, ΣM = 0)
- **Superposition**: Combined load effects are linearly superimposed (valid for linear elastic materials)
- **Bending stress**: σ = M/S, where S = bd²/6 for rectangular sections
- **Safety factor**: fy/σ — minimum recommended value of 1.5 for structural members

## Installation

No external dependencies — Python standard library only.

```bash
git clone https://github.com/parkersarris/bridge-load-calculator
cd bridge-load-calculator
python bridge.py --examples
```

## Background

Developed alongside structural analysis coursework in Environmental Engineering at Dalhousie University. Intended as a quick sanity-check tool for preliminary beam sizing before detailed FEM analysis.
