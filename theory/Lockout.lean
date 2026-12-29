/-
  Equal Output, Unequal Trust. Part 1: lockout. One author faces one reader.

  An author is honest with probability `p` (their public name). Honest work costs `e`; a fake that looks
  just as good costs `c`. Being read is worth `b`. A fake that is read is caught with chance `r`, and the
  author then loses the stake `W`. The reader gains `g` from honest work and loses `l` from a fake.
  Holds in any ordered field, so for the real numbers.
-/
namespace Lockout

set_option linter.unusedSectionVars false

variable {R : Type} [Lean.Grind.Field R] [LE R] [LT R] [Std.LawfulOrderLT R]
  [Std.IsLinearOrder R] [Lean.Grind.OrderedRing R]

theorem mul_nn {a b : R} (ha : 0 ≤ a) (hb : 0 ≤ b) : 0 ≤ a * b := Lean.Grind.OrderedRing.mul_nonneg ha hb
theorem mul_p {a b : R} (ha : 0 < a) (hb : 0 < b) : 0 < a * b := Lean.Grind.OrderedRing.mul_pos ha hb

/-- What a bluffer expects once read: the prize if missed, minus the stake if caught. -/
def bluff (b r W : R) : R := (1 - r) * b - r * W

/-- `x`: chance an honest author does the work. `y`: chance a bluffer fakes. `s`: chance a good-looking
    paper is read. Each is a best reply to the others. -/
structure Eqm (p e c b r W g l x y s : R) : Prop where
  x0 : 0 ≤ x
  x1 : x ≤ 1
  y0 : 0 ≤ y
  y1 : y ≤ 1
  s0 : 0 ≤ s
  s1 : s ≤ 1
  honest_in  : e < s * b → x = 1
  honest_out : s * b < e → x = 0
  bluff_in   : c < s * bluff b r W → y = 1
  bluff_out  : s * bluff b r W < c → y = 0
  read_yes   : (1 - p) * y * l < p * x * g → s = 1
  read_no    : p * x * g < (1 - p) * y * l → s = 0

/-- An unknown: their name alone would not get them read. -/
def Unknown (p g l : R) : Prop := p * g < (1 - p) * l

/-- **The bound.** In every equilibrium an unknown's chance of being read, times what a bluffer gains from
    it, is at most the cost of faking. -/
theorem unknown_bound {p e c b r W g l x y s : R} (h : Eqm p e c b r W g l x y s) (hc : 0 ≤ c) (hp : 0 ≤ p) (hg : 0 ≤ g)
    (hu : Unknown p g l) : s * bluff b r W ≤ c := by
  refine Classical.byContradiction fun hn => ?_
  have y1 := h.bluff_in (by grind)
  have a := mul_nn (mul_nn hp hg) (show 0 ≤ 1 - x by have := h.x1; grind)
  unfold Unknown at hu
  have s0 := h.read_no (by rw [y1]; grind)
  rw [s0] at hn; grind

/-- **Lockout.** If faking is cheap enough next to honest work, no unknown does honest work in any equilibrium. -/
theorem lockout {p e c b r W g l x y s : R} (h : Eqm p e c b r W g l x y s) (hc : 0 ≤ c) (hp : 0 ≤ p) (hg : 0 ≤ g) (hb : 0 < b)
    (hu : Unknown p g l) (hB : 0 < bluff b r W) (cheap : c * b < e * bluff b r W) : x = 0 := by
  have k := unknown_bound h hc hp hg hu
  refine h.honest_out (Classical.byContradiction fun hn => ?_)
  have a := mul_nn (show 0 ≤ s * b - e by grind) (show 0 ≤ bluff b r W by grind)
  have d := mul_nn (show 0 ≤ c - s * bluff b r W by grind) (show 0 ≤ b by grind)
  grind

/-- With no checks and no stake: honest unknowns quit as soon as faking is cheaper than doing. -/
theorem lockout_plain {p e c b g l x y s : R} (h : Eqm p e c b 0 0 g l x y s) (hc : 0 ≤ c) (hp : 0 ≤ p) (hg : 0 ≤ g) (hb : 0 < b)
    (hu : Unknown p g l) (cheap : c < e) : x = 0 := by
  have hB : bluff b 0 0 = b := by unfold bluff; grind
  refine lockout h hc hp hg hb hu (by rw [hB]; exact hb) ?_
  rw [hB]; have := mul_p (show 0 < e - c by grind) hb; grind

/-- **The bound is reached.** When honest work is still worth it, there is an equilibrium in which the unknown
    works for sure and is read with chance exactly `c / bluff`. -/
theorem bound_reached {p e c b r W g l : R} (hp : 0 < p) (hp1 : p < 1) (hg : 0 < g) (hl : 0 < l) (hc : 0 < c)
    (hu : Unknown p g l) (hB : 0 < bluff b r W) (hcB : c ≤ bluff b r W) (worth : e * bluff b r W ≤ c * b) :
    Eqm p e c b r W g l 1 (p * g / ((1 - p) * l)) (c / bluff b r W) := by
  have hq : 0 < (1 - p) * l := mul_p (by grind) hl
  have hpg := mul_p hp hg
  unfold Unknown at hu
  have ey : p * g / ((1 - p) * l) * ((1 - p) * l) = p * g := by grind
  have es : c / bluff b r W * bluff b r W = c := by grind
  have pos : ∀ {a d : R}, 0 < a → 0 < d → 0 ≤ a / d := by
    intro a d ha hd
    refine Classical.byContradiction fun hn => ?_
    have := mul_p (show 0 < -(a / d) by grind) hd
    have q : a / d * d = a := by grind
    grind
  have le1 : ∀ {a d : R}, 0 < d → a ≤ d → a / d ≤ 1 := by
    intro a d hd h
    refine Classical.byContradiction fun hn => ?_
    have := mul_p (show 0 < a / d - 1 by grind) hd
    have q : a / d * d = a := by grind
    grind
  refine ⟨by grind, by grind, pos hpg hq, le1 hq (by grind), pos hc hB, le1 hB hcB, fun _ => rfl, fun h => ?_, fun h => ?_, fun h => ?_, fun h => ?_, fun h => ?_⟩
  · have := mul_p (show 0 < e - c / bluff b r W * b by grind) hB
    have q : c / bluff b r W * b * bluff b r W = c * b := by grind
    grind
  · grind
  · grind
  · grind
  · grind

/-- **Names.** An author whose name alone is good enough is read for sure, however cheap faking is. -/
theorem known_is_read {p e c b r W g l : R} (hk : (1 - p) * l ≤ p * g) (he : e ≤ b) (hc : c ≤ bluff b r W) :
    Eqm p e c b r W g l 1 1 1 := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;> grind

/-- **Stakes and checks.** If bluffing no longer pays, because the stake is large or the check is good, the
    author is read for sure whatever their name. -/
theorem stake_or_check_is_read {p e c b r W g l : R} (hp : 0 ≤ p) (hg : 0 ≤ g) (he : e ≤ b) (h : bluff b r W ≤ c) :
    Eqm p e c b r W g l 1 0 1 := by
  have := mul_nn hp hg
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;> grind

/-- **Readers gain nothing from unknowns** while they are only sometimes read, so they will not pay for better checks. -/
theorem reader_gains_nothing {p e c b r W g l x y s : R} (h : Eqm p e c b r W g l x y s) (part : s < 1) :
    s * (p * x * g - (1 - p) * y * l) = 0 := by
  have a := h.read_yes; have d := h.read_no
  by_cases q : p * x * g < (1 - p) * y * l
  · rw [d q]; grind
  · by_cases q' : (1 - p) * y * l < p * x * g
    · have := a q'; grind
    · have : p * x * g = (1 - p) * y * l := by grind
      grind

/-- **The door closes.** However small a chance `t` you pick, once faking costs less than `t * bluff` an unknown
    is read with a chance below `t`, in every equilibrium. -/
theorem door_closes {p e c b r W g l x y s t : R} (h : Eqm p e c b r W g l x y s) (hc : 0 ≤ c) (hp : 0 ≤ p) (hg : 0 ≤ g)
    (hu : Unknown p g l) (hB : 0 < bluff b r W) (cheap : c < t * bluff b r W) : s < t := by
  have k := unknown_bound h hc hp hg hu
  refine Classical.byContradiction fun hn => ?_
  have := mul_nn (show 0 ≤ s - t by grind) (show 0 ≤ bluff b r W by grind)
  grind

/-! ### No bad apples: everyone is the same person, and each chooses whether to do the work or fake it -/

/-- Doing the work beats faking it exactly when the effort saved is at most the expected loss from being caught. -/
theorem honest_iff {e c b r W s : R} : s * bluff b r W - c ≤ s * b - e ↔ e - c ≤ s * (r * (b + W)) := by
  unfold bluff; grind

/-- With no checking at all, once faking is cheaper than doing, everybody fakes, however great their name. -/
theorem no_checks_nobody_honest {e c b W s : R} (cheap : c < e) : s * b - e < s * bluff b 0 W - c := by
  unfold bluff; grind

/-! Sanity check with ordinary fractions: prize 1, faking 1/5, honest work 1/10, name 1/4. No checks, no stake:
    read one time in five. Checks that catch 3/4: read four times in five. -/
example : (1/5 : Rat) / bluff 1 0 0 = 1/5 ∧ (1/5 : Rat) / bluff 1 (3/4) 0 = 4/5 := by decide +kernel
example : Eqm (1/4 : Rat) (1/10) (1/5) 1 0 0 1 1 1 ((1/4 * 1) / ((1 - 1/4) * 1)) ((1/5) / bluff 1 0 0) := by
  refine bound_reached ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ <;> first | (unfold Unknown; decide +kernel) | decide +kernel

end Lockout

#print axioms Lockout.unknown_bound
#print axioms Lockout.lockout
#print axioms Lockout.lockout_plain
#print axioms Lockout.bound_reached
#print axioms Lockout.known_is_read
#print axioms Lockout.stake_or_check_is_read
#print axioms Lockout.reader_gains_nothing
#print axioms Lockout.door_closes
#print axioms Lockout.honest_iff
#print axioms Lockout.no_checks_nobody_honest
