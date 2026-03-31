"""
Bridge Load Calculator
======================
Analyzes simply supported and cantilever beams under common load cases.
Computes support reactions, maximum bending moment, shear forces, and
checks against material yield strength.

Usage:
    python bridge.py --interactive
    python bridge.py --span 20 --udl 15 --point-load 50 --point-pos 10 --material steel
    python bridge.py --examples
"""

import argparse
import math
import sys


# ─── Material Library ──────────────────────────────────────────────────────────
MATERIALS = {
    "steel": {
        "name": "Structural Steel (A36)",
        "yield_strength": 250,    # MPa
        "density": 7850,          # kg/m³
        "elastic_modulus": 200e3, # MPa
        "description": "Common structural steel for bridges and buildings."
    },
    "concrete": {
        "name": "Normal-Weight Concrete (f'c = 30 MPa)",
        "yield_strength": 30,
        "density": 2400,
        "elastic_modulus": 25e3,
        "description": "Standard reinforced concrete (compressive strength)."
    },
    "timber": {
        "name": "Douglas Fir (Select Structural)",
        "yield_strength": 38,     # MPa bending
        "density": 530,
        "elastic_modulus": 13e3,
        "description": "Common structural timber for pedestrian bridges."
    },
    "aluminum": {
        "name": "Aluminium Alloy 6061-T6",
        "yield_strength": 276,
        "density": 2700,
        "elastic_modulus": 69e3,
        "description": "Lightweight alloy used in pedestrian and aerospace structures."
    },
}


# ─── Analysis Functions ────────────────────────────────────────────────────────

def simply_supported_udl(span: float, w: float) -> dict:
    """
    Simply supported beam with uniform distributed load (UDL).
    
    Parameters:
        span (m): Beam span L
        w (kN/m): UDL intensity
    
    Returns reactions, max shear, max moment, max deflection (approx, EI=1).
    """
    Ra = Rb = w * span / 2
    V_max = Ra
    M_max = w * span**2 / 8
    return {
        "Ra": Ra, "Rb": Rb,
        "V_max": V_max, "M_max": M_max,
        "location_moment": span / 2,
    }


def simply_supported_point_load(span: float, P: float, a: float) -> dict:
    """
    Simply supported beam with single point load at distance a from A.
    
    Parameters:
        span (m): Beam span L
        P (kN): Point load magnitude
        a (m): Distance from support A
    """
    b = span - a
    Ra = P * b / span
    Rb = P * a / span
    M_max = Ra * a
    V_max = max(Ra, Rb)
    return {
        "Ra": Ra, "Rb": Rb,
        "V_max": V_max, "M_max": M_max,
        "location_moment": a,
    }


def superpose(r1: dict, r2: dict) -> dict:
    """Superpose two load case results (linear elastic assumption)."""
    return {
        "Ra": r1["Ra"] + r2["Ra"],
        "Rb": r1["Rb"] + r2["Rb"],
        "V_max": r1["V_max"] + r2["V_max"],
        "M_max": r1["M_max"] + r2["M_max"],
        "location_moment": max(r1["location_moment"], r2["location_moment"], key=lambda x: x),
    }


def section_modulus_rectangle(width: float, depth: float) -> float:
    """Section modulus S = bd²/6 for a rectangular cross-section (m³)."""
    return width * depth**2 / 6


def bending_stress(M: float, S: float) -> float:
    """
    Compute bending stress σ = M/S.
    
    Parameters:
        M (kN·m): Bending moment
        S (m³): Section modulus
    Returns:
        stress in MPa
    """
    return (M * 1e3) / (S * 1e6)  # Convert kN·m and m³ to MPa


def draw_shear_diagram(span: float, Ra: float, Rb: float, w: float, P: float, a: float, width: int = 50) -> list[str]:
    """Generate a simple ASCII shear force diagram."""
    lines = []
    points = []

    # Sample shear at n points
    n = 100
    for i in range(n + 1):
        x = i / n * span
        V = Ra
        if w > 0:
            V -= w * x
        if P > 0 and x >= a:
            V -= P
        points.append((x, V))

    v_vals = [p[1] for p in points]
    v_min, v_max = min(v_vals), max(v_vals)
    v_range = v_max - v_min if v_max != v_min else 1

    rows = 7
    grid = [[" "] * (width + 2) for _ in range(rows)]

    # Zero line
    zero_row = int((v_max / v_range) * (rows - 1))
    zero_row = max(0, min(rows - 1, zero_row))
    for j in range(width):
        grid[zero_row][j] = "─"

    # Plot shear
    step = max(1, (n + 1) // width)
    for idx, (x, V) in enumerate(points[::step]):
        col = int(idx / (len(points[::step]) - 1) * (width - 1)) if len(points[::step]) > 1 else 0
        row = int(((v_max - V) / v_range) * (rows - 1))
        row = max(0, min(rows - 1, row))
        grid[row][col] = "█"

    lines.append(f"    V(kN) ↑  max={v_max:.1f}  min={v_min:.1f}")
    for r in range(rows):
        prefix = "    " if r != zero_row else "  0 "
        lines.append(prefix + "".join(grid[r]))
    lines.append(f"    {'─'*width}")
    lines.append(f"    0{' '*(width//2 - 2)}x →{' '*(width//2 - 2)}{span}m")
    return lines


def print_report(span, w, P, a, material_key, Ra, Rb, V_max, M_max, loc_M):
    """Print a formatted engineering report."""
    mat = MATERIALS.get(material_key, MATERIALS["steel"])
    width = 68

    print("\n" + "═" * width)
    print("  🌉 BRIDGE LOAD ANALYSIS REPORT")
    print("═" * width)
    print(f"  Beam Type    : Simply Supported")
    print(f"  Span (L)     : {span} m")
    print(f"  Material     : {mat['name']}")
    print(f"  Yield Strength: {mat['yield_strength']} MPa")
    print()

    print("  ── Loads ──────────────────────────────────────────")
    if w > 0:
        print(f"  UDL          : {w} kN/m  (over full span)")
    if P > 0:
        print(f"  Point Load   : {P} kN  at x = {a} m from A")
    if w == 0 and P == 0:
        print("  No loads applied.")
    print()

    print("  ── Reactions ────────────────────────────────────────")
    print(f"  Ra (Support A) : {Ra:.3f} kN")
    print(f"  Rb (Support B) : {Rb:.3f} kN")
    print(f"  Check ΣV = 0   : {'✅ OK' if abs(Ra + Rb - w*span - P) < 0.01 else '⚠️  ERROR'}")
    print()

    print("  ── Internal Forces ──────────────────────────────────")
    print(f"  Max Shear Force   : {V_max:.3f} kN")
    print(f"  Max Bending Moment: {M_max:.3f} kN·m  at x = {loc_M:.2f} m")
    print()

    # Section check (assume 300mm × 600mm beam for demonstration)
    bw, d = 0.30, 0.60  # m
    S = section_modulus_rectangle(bw, d)
    sigma = bending_stress(M_max, S)
    fy = mat["yield_strength"]
    SF = fy / sigma if sigma > 0 else float("inf")
    status = "✅ SAFE" if SF >= 1.5 else "⚠️  OVERSTRESSED"

    print("  ── Section Check (300 mm × 600 mm rectangular) ─────")
    print(f"  Section Modulus S : {S*1e6:.1f} cm³")
    print(f"  Bending Stress σ  : {sigma:.2f} MPa")
    print(f"  Yield Strength fy : {fy} MPa")
    print(f"  Safety Factor     : {SF:.2f}  →  {status}")
    if SF < 1.5:
        print(f"  ⚠️  Increase section depth or choose a stronger material.")
    print()

    # ASCII shear diagram
    print("  ── Shear Force Diagram ──────────────────────────────")
    diagram = draw_shear_diagram(span, Ra, Rb, w, P, a)
    for line in diagram:
        print(line)

    print()
    print("  ── Notes ────────────────────────────────────────────")
    print("  • Analysis assumes linear elastic behavior (Euler-Bernoulli beam theory)")
    print("  • Superposition used for combined load cases")
    print("  • Self-weight of beam is NOT included")
    print("  • Safety factor ≥ 1.5 recommended for structural members")
    print("═" * width + "\n")


def run_examples():
    """Run a set of illustrative example problems."""
    examples = [
        {
            "title": "Pedestrian Bridge — UDL only",
            "span": 12.0, "w": 5.0, "P": 0.0, "a": 0.0, "material": "timber",
            "desc": "12m timber footbridge with 5 kN/m pedestrian load"
        },
        {
            "title": "Highway Overpass — Point Load (truck axle)",
            "span": 25.0, "w": 10.0, "P": 200.0, "a": 10.0, "material": "steel",
            "desc": "25m steel bridge, 10 kN/m deck load + 200 kN truck axle at 10m"
        },
        {
            "title": "Concrete Bridge Deck",
            "span": 15.0, "w": 20.0, "P": 0.0, "a": 0.0, "material": "concrete",
            "desc": "15m reinforced concrete deck with uniform traffic load"
        },
    ]

    for ex in examples:
        print(f"\n{'─'*68}")
        print(f"  EXAMPLE: {ex['title']}")
        print(f"  {ex['desc']}")

        results = {"Ra": 0, "Rb": 0, "V_max": 0, "M_max": 0, "location_moment": 0}

        if ex["w"] > 0:
            r1 = simply_supported_udl(ex["span"], ex["w"])
            results = superpose(results, r1)
        if ex["P"] > 0:
            r2 = simply_supported_point_load(ex["span"], ex["P"], ex["a"])
            results = superpose(results, r2)

        print_report(
            ex["span"], ex["w"], ex["P"], ex["a"], ex["material"],
            results["Ra"], results["Rb"], results["V_max"], results["M_max"], results["location_moment"]
        )


def interactive_mode():
    """Interactive prompt for custom beam analysis."""
    print("\n  🌉 Bridge Load Calculator — Interactive Mode")
    print("  Simply supported beam analysis\n")

    def prompt(msg, cast, default=None):
        suffix = f" [{default}]" if default is not None else ""
        while True:
            raw = input(f"  {msg}{suffix}: ").strip()
            if raw == "" and default is not None:
                return default
            try:
                return cast(raw)
            except ValueError:
                print(f"  Invalid input, expected {cast.__name__}.")

    span = prompt("Span L (m)", float)
    w = prompt("UDL intensity w (kN/m, 0 if none)", float, 0.0)
    P = prompt("Point load P (kN, 0 if none)", float, 0.0)
    a = 0.0
    if P > 0:
        a = prompt(f"Point load position from A (m, 0–{span})", float, span/2)
        a = max(0, min(span, a))

    print(f"\n  Available materials: {', '.join(MATERIALS.keys())}")
    mat_key = prompt("Material", str, "steel").lower()
    if mat_key not in MATERIALS:
        print(f"  Unknown material '{mat_key}', defaulting to steel.")
        mat_key = "steel"

    results = {"Ra": 0, "Rb": 0, "V_max": 0, "M_max": 0, "location_moment": 0}
    if w > 0:
        results = superpose(results, simply_supported_udl(span, w))
    if P > 0:
        results = superpose(results, simply_supported_point_load(span, P, a))

    print_report(span, w, P, a, mat_key, results["Ra"], results["Rb"],
                 results["V_max"], results["M_max"], results["location_moment"])


def main():
    parser = argparse.ArgumentParser(
        description="Bridge Load Calculator — beam reaction and bending moment analysis",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python bridge.py --interactive
  python bridge.py --span 20 --udl 15 --material steel
  python bridge.py --span 25 --udl 10 --point-load 200 --point-pos 10 --material steel
  python bridge.py --examples
        """
    )
    parser.add_argument("--span", type=float, help="Beam span in metres")
    parser.add_argument("--udl", type=float, default=0.0, help="Uniform distributed load (kN/m)")
    parser.add_argument("--point-load", type=float, default=0.0, help="Point load (kN)")
    parser.add_argument("--point-pos", type=float, default=None, help="Point load position from A (m)")
    parser.add_argument("--material", default="steel", choices=MATERIALS.keys(), help="Beam material")
    parser.add_argument("--interactive", "-i", action="store_true", help="Interactive input mode")
    parser.add_argument("--examples", action="store_true", help="Run built-in example problems")
    parser.add_argument("--list-materials", action="store_true", help="List available materials")

    args = parser.parse_args()

    if args.list_materials:
        print("\n  Available Materials:")
        for key, mat in MATERIALS.items():
            print(f"  {key:<12} {mat['name']}")
            print(f"              fy = {mat['yield_strength']} MPa, E = {mat['elastic_modulus']:.0f} MPa")
        print()
        return

    if args.examples:
        run_examples()
        return

    if args.interactive or args.span is None:
        interactive_mode()
        return

    span = args.span
    w = args.udl
    P = args.point_load
    a = args.point_pos if args.point_pos is not None else span / 2

    if a < 0 or a > span:
        print(f"  Error: Point load position must be between 0 and {span} m.")
        sys.exit(1)

    results = {"Ra": 0, "Rb": 0, "V_max": 0, "M_max": 0, "location_moment": 0}
    if w > 0:
        results = superpose(results, simply_supported_udl(span, w))
    if P > 0:
        results = superpose(results, simply_supported_point_load(span, P, a))

    print_report(span, w, P, a, args.material, results["Ra"], results["Rb"],
                 results["V_max"], results["M_max"], results["location_moment"])


if __name__ == "__main__":
    main()
