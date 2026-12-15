import NumLeanAD
open NumLean NumLeanAD
-- ANCHOR: hero
variable {R Rs : Type} [RealModelOps R Rs]
set_default_scalar R

-- The gradient of x ↦ ⟪x, A x⟫, computed as a program generic in the scalar.
def gradQuad {n : ℕ} (A : R^[n, n]) (x : R^[n]) : R^[n] :=
  ∇! (x' := x), x'.dot (A *ᵥ x')

-- At a lawful real scalar it is NumLeanAD's derivative ∇.
theorem gradQuad_spec [ToReal R] [LawfulRealModelOps R]
    {n : ℕ} (A : R^[n, n]) (x : R^[n]) :
    gradQuad A x = ∇ (x' := x), x'.dot (A *ᵥ x') := by
  unfold gradQuad
  conv => rhs; autodiff

-- At ℝ that is Mathlib's gradient.
example {n : ℕ} (A : ℝ^[n, n]) (x : ℝ^[n]) :
    gradQuad A x = gradient (fun x' => x'.dot (A *ᵥ x')) x := by
  rw [gradQuad_spec]
  apply ext_inner_right ℝ; intro dx
  have h :=
    (fderiv ℝ (fun x' : ℝ^[n] => x'.dot (A *ᵥ x')) x).hasAdjoint (𝕜 := ℝ)
  simp only [revFDeriv, h.adjoint, h.adjoint_inner_left, gradient,
    InnerProductSpace.toDual_symm_apply]
  simp

#eval gradQuad
    (⊞ (ij : Fin 2 × Fin 2) => (ij.1.val * 2 + ij.2.val + 1 : Float64))
    ⊞[1.0, 1.0]
-- ANCHOR_END: hero
