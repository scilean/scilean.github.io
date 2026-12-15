import SciLean
import NumLeanAD
open NumLean NumLeanAD SciLean
-- ANCHOR: hero
variable {R Rs : Type} [RealModelOps R Rs]
set_default_scalar R

-- f(x) = ½ xᵀ A x - bᵀ x, generic in R. Its derivative rules are generated.
@[autodiff x]
def energy {n : Nat} (A : R^[n, n]) (b x : R^[n]) : R :=
  x.dot (A *ᵥ x) / 2 - b.dot x

def energyGrad {n : Nat} (A : R^[n, n]) (b x : R^[n]) : R^[n] :=
  ∇! (x' := x), energy A b x'

def energyFg {n : Nat} (A : R^[n, n]) (b x : R^[n]) : R × R^[n] :=
  (energy A b x, energyGrad A b x)

-- Minimize it at Float64 with L-BFGS. The minimizer solves A x = b.
def A : Float64^[2, 2] := ⊞[[2.0, 1], [1, 3]]
def b : Float64^[2] := ⊞[1.0, 2]
def result : Optim.Result Float64 (Float64^[2]) :=
  Optim.minimize (energyFg A b) ⊞[0.0, 0.0]

#eval (result.x, A *ᵥ result.x - b)
-- ANCHOR_END: hero
