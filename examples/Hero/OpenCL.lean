import NumLeanOpenCL
open NumLean
-- ANCHOR: hero
variable {R Rs : Type} [RealModelOps R Rs]

-- One step of the power iteration x ↦ A x / ‖A x‖, generic in the scalar.
def step {n : ℕ} (A : R^[n, n]) (x : R^[n]) : R^[n] :=
  let y := A *ᵥ x
  ‖y‖₂⁻¹ • y

def A : Float32^[2, 2] := ⊞[[2.0, 1], [1, 3]]
def x : Float32^[2] := ⊞[1.0, 1]

-- On the CPU, at Float32.
#eval step A x

-- On the GPU, at CL Float32. The tensors live in device memory and
-- NumLean's operations run as OpenCL kernels.
def Ad : (CL Float32)^[2, 2] := Tensor.ofHost A
def xd : (CL Float32)^[2] := Tensor.ofHost x

#eval (Tensor.toHost (step Ad xd) : Float32^[2])
-- ANCHOR_END: hero
