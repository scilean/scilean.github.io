import NumLean
open NumLean
-- ANCHOR: hero
-- Over ℝ the first entry of A v is 10¹⁶ + ½. At Float64 the ½ is lost.
def A : Float64^[2, 2] := ⊞[[1e16, 1], [1, 1]]
def v : Float64^[2] := ⊞[1.0, 0.5]

#eval ((A *ᵥ v)[0] - 1e16, (A *ᵥ v)[1])
-- The theorem below allows an error of up to 8.9 in that entry.

open scoped Matrix.EntrywiseOrder

-- At Float64 each entry of A v is within 2⁻⁵⁰ (|A| |v|)ᵢ of Mathlib's
-- product over ℝ, plus underflow (underflowBound Float64 = 2⁻¹⁰⁷⁵),
-- unless it overflows.
theorem mulVec_error (A : Float64^[2, 2]) (v : Float64^[2]) (i : Fin 2)
    (h : ROps.IsFinite (A *ᵥ v)[i]) :
    |(A *ᵥ v).toRealVec i - A.toRealMatrix.mulVec v.toRealVec i| ≤
      |A.toRealMatrix|.mulVec |v.toRealVec| i / 2 ^ 50 +
        5 * underflowBound Float64 := by
  have hu := Float64.Lemmas.unitRoundoff_eq_two_zpow
  have hη := LawfulRoundingROps.underflowBound_nonneg (R := Float64)
  have hX : 0 ≤ |A.toRealMatrix|.mulVec |v.toRealVec| i := by
    simp [Matrix.mulVec, dotProduct]; positivity
  refine (Tensor.Lemmas.matVecMul_error_le A v i h ?_).trans ?_ <;>
    norm_num [hu, Rounding.GammaValid, Rounding.gamma,
      Rounding.gemvUnderflow]
  linarith
-- ANCHOR_END: hero
