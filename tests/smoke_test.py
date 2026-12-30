from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from baseline_model import State, step, suppression_viable_fraction

x = State(SH=1_000_000, EH=100, IH=50, RH=0, SV=500_000, EV=100, IV=50)
x2 = step(x, 28.0)

assert x2.SH >= 0 and x2.EH >= 0 and x2.IH >= 0 and x2.RH >= 0
assert x2.SV >= 0 and x2.EV >= 0 and x2.IV >= 0
assert abs((x2.SH+x2.EH+x2.IH+x2.RH) - (x.SH+x.EH+x.IH+x.RH)) < 1e-6

assert abs(suppression_viable_fraction(100, 0, 1, 0) - 1.0) < 1e-12
assert suppression_viable_fraction(100, 1000, 1, 0) < 0.1

print("smoke tests passed")
