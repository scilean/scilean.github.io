import NumLean
open NumLean
-- ANCHOR: hero
-- Written once, generic in the scalar R.
def relResidual {R Rs : Type} [RealModelOps R Rs]
    {n m : ℕ} (A : R^[n, m]) (b : R^[n]) (v : R^[m]) : R :=
  ‖A *ᵥ v - b‖₂ / ‖b‖₂

-- At ℝ it is ‖A v - b‖ / ‖b‖ with Mathlib's Matrix and EuclideanSpace.
example {n m : ℕ} (A : ℝ^[n, m]) (b : ℝ^[n]) (v : ℝ^[m]) :
    relResidual A b v =
      ‖A.toRealMatrix.toEuclideanLin v.toEuclidean - b.toEuclidean‖ /
        ‖b.toEuclidean‖ := by
  simp [relResidual, LawfulRNormInner.rnorm_eq_norm₂ (𝕜 := ℝ), norm₂_eq_norm,
    ← Tensor.Lemmas.norm_toEuclidean]
  congr 2; ext i; simp [Matrix.mulVec, dotProduct, ToReal.toReal]

-- At Float64 and Float32 it runs.
def A64 : Float64^[2, 2] := ⊞[[2.0, 1], [1, 3]]
def A32 : Float32^[2, 2] := ⊞[[2.0, 1], [1, 3]]

#eval (relResidual A64 ⊞[3.0, 5] ⊞[1.0, 1],
       relResidual A32 ⊞[3.0, 5] ⊞[1.0, 1])
-- ANCHOR_END: hero
