/-
  Equal Output, Unequal Trust. Part 2: the door opens, then shuts.

  People differ in what honest work and faking cost them. The main result is `the_door`, near the end.

  If an unknown is read with chance `s`, a share `G s` of honest authors finds the work worth doing and a
  share `F s` of bluffers finds faking worth doing. `p` is the author's public name, `g` the reader's gain
  from honest work, `l` the loss from a fake. The reader reads only when that pays on average.
-/
namespace Door

set_option linter.unusedSectionVars false

variable {R : Type} [Lean.Grind.Field R] [LE R] [LT R] [Std.LawfulOrderLT R]
  [Std.IsLinearOrder R] [Lean.Grind.OrderedRing R]

theorem mul_nn {a b : R} (ha : 0 ≤ a) (hb : 0 ≤ b) : 0 ≤ a * b := Lean.Grind.OrderedRing.mul_nonneg ha hb
theorem mul_p {a b : R} (ha : 0 < a) (hb : 0 < b) : 0 < a * b := Lean.Grind.OrderedRing.mul_pos ha hb

/-- What the reader expects from an unknown's good-looking paper, given the shares showing up. -/
def gain (p g l honest fake : R) : R := p * honest * g - (1 - p) * fake * l

/-- **The name you need.** Suppose honest authors are never more than `M` times as likely to show up as bluffers.
    If `p * g * M < (1 - p) * l`, then whenever reading pays, no honest work is being done at all. -/
theorem name_needed {p g l M honest fake : R} (hp : 0 ≤ p) (hg : 0 ≤ g) (hh : 0 ≤ honest) (hf : 0 ≤ fake)
    (atMost : honest ≤ M * fake) (weak : p * g * M < (1 - p) * l) (reads : 0 ≤ gain p g l honest fake) : honest = 0 := by
  unfold gain at reads
  have a := mul_nn (mul_nn hp hg) (show 0 ≤ M * fake - honest by grind)
  have z : fake = 0 := by
    refine Classical.byContradiction fun hn => ?_
    have := mul_p (show 0 < fake by grind) (show 0 < (1 - p) * l - p * g * M by grind)
    grind
  rw [z] at atMost; grind

/-- The same condition written as a minimum name: `p < l / (l + g * M)`. -/
theorem bar_formula {p g l M : R} (h : 0 < l + g * M) : p * g * M < (1 - p) * l ↔ p < l / (l + g * M) := by
  have e : l / (l + g * M) * (l + g * M) = l := by grind
  constructor
  · intro a
    refine Classical.byContradiction fun hn => ?_
    have := mul_nn (show 0 ≤ p - l / (l + g * M) by grind) (show 0 ≤ l + g * M by grind)
    grind
  · intro a
    have := mul_p (show 0 < l / (l + g * M) - p by grind) h
    grind

/-- **Lockout for everybody unknown.** Once bluffers are at least as likely to show up as honest authors at every
    reading rate, no unknown does honest work that is read, whatever the exact numbers. -/
theorem crossing {S : Type} (G F : S → R) {p g l : R} (hp : 0 ≤ p) (hg : 0 ≤ g) (hG : ∀ s, 0 ≤ G s) (hF : ∀ s, 0 ≤ F s)
    (cross : ∀ s, G s ≤ F s) (unknown : p * g < (1 - p) * l) (s : S) (reads : 0 ≤ gain p g l (G s) (F s)) : G s = 0 :=
  name_needed (M := 1) hp hg (hG s) (hF s) (by have := cross s; grind) (by grind) reads

/-- **Cheaper faking never helps an unknown.** Any reading rate that pays when more bluffers show up
    also pays when fewer do. -/
theorem cheaper_faking_hurts {p g l honest fake fake' : R} (hp1 : p ≤ 1) (hl : 0 ≤ l) (more : fake ≤ fake')
    (reads : 0 ≤ gain p g l honest fake') : 0 ≤ gain p g l honest fake := by
  unfold gain at *
  have := mul_nn (mul_nn (show 0 ≤ 1 - p by grind) hl) (show 0 ≤ fake' - fake by grind)
  grind

/-- **Cheaper honest work never hurts them.** -/
theorem cheaper_doing_helps {p g l honest honest' fake : R} (hp : 0 ≤ p) (hg : 0 ≤ g) (more : honest ≤ honest')
    (reads : 0 ≤ gain p g l honest fake) : 0 ≤ gain p g l honest' fake := by
  unfold gain at *
  have := mul_nn (mul_nn hp hg) (show 0 ≤ honest' - honest by grind)
  grind

/-- **A better name never hurts.** -/
theorem better_name_helps {p p' g l honest fake : R} (hg : 0 ≤ g) (hl : 0 ≤ l) (hh : 0 ≤ honest) (hf : 0 ≤ fake) (more : p ≤ p')
    (reads : 0 ≤ gain p g l honest fake) : 0 ≤ gain p' g l honest fake := by
  unfold gain at *
  have a := mul_nn (mul_nn (show 0 ≤ p' - p by grind) hh) hg
  have d := mul_nn (mul_nn (show 0 ≤ p' - p by grind) hf) hl
  grind

/-! ### Doing and faking get cheaper at the same rate

  Costs are a common level times a personal multiple. A share `H u` of people have a multiple below `u`.
  If honest work costs `e` times the multiple and faking costs `c` times it, then at reading rate `s` the honest
  share is `H (s*b/e)` and the bluffing share is `H (s*B/c)`. `rho = (c/B)/(e/b)` says how much harder faking is.
  `k` is how many honest papers per fake the reader needs, given the name: `(1-p)*l / (p*g)`. -/

/-- Reading pays at `u = s*b/e`. -/
def Pays (H : R → R) (k rho u : R) : Prop := k * H (u / rho) ≤ H u

/-- With `rho` fixed, the bluffers' position is the honest position divided by `rho`, whatever the cost level. -/
theorem same_rate {s b B c e rho : R} (hB : 0 < B) (he : 0 < e) (hr : 0 < rho) (fixed : c * b = rho * e * B) :
    s * B / c = s * b / e / rho := by
  have hc : c ≠ 0 := by
    intro z; have := mul_p (mul_p hr he) hB; grind
  grind

/-- **The door narrows.** If reading never pays beyond `U`, an unknown's chance of being read is at most `U*e/b`,
    in every equilibrium. It falls in step with the cost of honest work even though faking is no easier relative to it. -/
theorem narrows {H : R → R} {k rho s b e U : R} (hb : 0 < b) (he : 0 < e) (limit : ∀ u, Pays H k rho u → u ≤ U)
    (reads : Pays H k rho (s * b / e)) : s ≤ U * e / b := by
  have a := limit _ reads
  have q : s * b / e * e = s * b := by grind
  have q' : U * e / b * b = U * e := by grind
  have d := mul_nn (show 0 ≤ U - s * b / e by grind) (show 0 ≤ e by grind)
  refine Classical.byContradiction fun hn => ?_
  have := mul_p (show 0 < s - U * e / b by grind) hb
  grind

/-- **And shuts.** Pick any chance `t`. Once honest work is cheap enough (`U*e < t*b`), unknowns are read less often than that. -/
theorem shuts {H : R → R} {k rho s b e U t : R} (hb : 0 < b) (he : 0 < e) (limit : ∀ u, Pays H k rho u → u ≤ U)
    (cheap : U * e < t * b) (reads : Pays H k rho (s * b / e)) : s < t := by
  have a := narrows hb he limit reads
  have q' : U * e / b * b = U * e := by grind
  refine Classical.byContradiction fun hn => ?_
  have := mul_nn (show 0 ≤ s - t by grind) (show 0 ≤ b by grind)
  have := mul_nn (show 0 ≤ U * e / b - s by grind) (show 0 ≤ b by grind)
  grind

/-- While the door narrows, the share of honest unknowns who do the work does not move: it is `H U` at every cost level. -/
theorem work_goes_on {H : R → R} {b e U : R} (hb : 0 < b) (he : 0 < e) : H (U * e / b * b / e) = H U := by
  have : U * e / b * b / e = U := by grind
  rw [this]

/-- **The door opens first.** While everyone who shows up is read, cheaper work brings more honest unknowns in. -/
theorem opens {H : R → R} (up : ∀ x y, x ≤ y → H x ≤ H y) {b e e' : R} (hb : 0 < b) (he' : 0 < e') (less : e' ≤ e) : H (b / e) ≤ H (b / e') := by
  apply up
  have q : b / e * e = b := by grind
  have q' : b / e' * e' = b := by grind
  refine Classical.byContradiction fun hn => ?_
  have d := mul_p (show 0 < b / e - b / e' by grind) he'
  have pos : 0 ≤ b / e := by
    refine Classical.byContradiction fun hn' => ?_
    have := mul_p (show 0 < -(b / e) by grind) (show 0 < e by grind)
    grind
  have := mul_nn pos (show 0 ≤ e - e' by grind)
  grind

/-- **Known authors stay in.** If the name is good enough and faking is no easier than doing, reading always pays. -/
theorem known_stays {H : R → R} (up : ∀ x y, x ≤ y → H x ≤ H y) (nn : ∀ x, 0 ≤ H x) {k rho u : R} (hu : 0 ≤ u) (hr : 1 ≤ rho)
    (known : k ≤ 1) : Pays H k rho u := by
  unfold Pays
  have q : u / rho * rho = u := by grind
  have le : u / rho ≤ u := by
    refine Classical.byContradiction fun hn => ?_
    have := mul_nn (show 0 ≤ u / rho by grind) (show 0 ≤ rho - 1 by grind)
    grind
  have := up _ _ le
  have := mul_nn (show 0 ≤ 1 - k by grind) (nn (u / rho))
  grind

/-- **Collapse into cheap talk.** What the reader believes after seeing good-looking work is the prior times how much
    more often the honest show up. When faking costs the same as doing (`rho = 1`), that is exactly the prior. -/
theorem cheap_talk {H : R → R} {p u : R} (hH : 0 < H u) : p * H u / (p * H u + (1 - p) * H (u / 1)) = p := by
  have a : u / 1 = u := by grind
  rw [a]
  have q : p * H u + (1 - p) * H u = H u := by grind
  rw [q]; grind

/-- Below that point good-looking work from an unknown counts against them: belief is no higher than before it was seen. -/
theorem counts_against {H : R → R} {p u v : R} (hp : 0 ≤ p) (hp1 : p ≤ 1) (hH : 0 < H u) (more : H u ≤ H v) :
    p * H u / (p * H u + (1 - p) * H v) ≤ p := by
  have a := mul_nn (show 0 ≤ 1 - p by grind) (show 0 ≤ H v - H u by grind)
  have D : 0 < p * H u + (1 - p) * H v := by grind
  have q : p * H u / (p * H u + (1 - p) * H v) * (p * H u + (1 - p) * H v) = p * H u := by grind
  refine Classical.byContradiction fun hn => ?_
  have := mul_p (show 0 < p * H u / (p * H u + (1 - p) * H v) - p by grind) D
  have := mul_nn hp a
  grind

/-! ### The whole theorem, in one place

  `Eqm` is the game with many kinds of people. An honest person with multiple `x` works when `e*x ≤ s*b`, so a share
  `H (s*b/e)` works; a share `H (s*B/c)` of bluffers fakes. The reader reads when it pays and skips when it doesn't. -/

/-- `s` is an equilibrium chance of being read. -/
structure Eqm (H : R → R) (p g l b B e c s : R) : Prop where
  s0 : 0 ≤ s
  s1 : s ≤ 1
  read_yes : (1 - p) * H (s * B / c) * l < p * H (s * b / e) * g → s = 1
  read_no  : p * H (s * b / e) * g < (1 - p) * H (s * B / c) * l → s = 0

/-- Honest work is over-represented enough up to the point `U`, and not beyond it. -/
structure Crossing (H : R → R) (k rho U : R) : Prop where
  pos   : 0 < U
  below : ∀ u, 0 < u → u < U → k * H (u / rho) < H u
  exact : H U = k * H (U / rho)
  above : ∀ u, U < u → H u < k * H (u / rho)

theorem div_p {a b : R} (ha : 0 < a) (hb : 0 < b) : 0 < a / b := by
  have q : a / b * b = a := by grind
  refine Classical.byContradiction fun hn => ?_
  have := mul_nn (show 0 ≤ -(a / b) by grind) (show 0 ≤ b by grind)
  grind

/-- Comparing `x / y` with `z` is comparing `x` with `z * y`. -/
theorem div_lt {x y z : R} (hy : 0 < y) : x / y < z ↔ x < z * y := by
  have q : x / y * y = x := by grind
  constructor
  · intro h; have := mul_p (show 0 < z - x / y by grind) hy; grind
  · intro h
    refine Classical.byContradiction fun hn => ?_
    have := mul_nn (show 0 ≤ x / y - z by grind) (show 0 ≤ y by grind); grind

theorem lt_div {x y z : R} (hy : 0 < y) : z < x / y ↔ z * y < x := by
  have q : x / y * y = x := by grind
  constructor
  · intro h; have := mul_p (show 0 < x / y - z by grind) hy; grind
  · intro h
    refine Classical.byContradiction fun hn => ?_
    have := mul_nn (show 0 ≤ z - x / y by grind) (show 0 ≤ y by grind); grind

/-- The chance an unknown is read: `min 1 (U*e/b)`. -/
def chance [DecidableLE R] (U b e : R) : R := if b ≤ U * e then 1 else U * e / b

/-- Share of honest unknowns whose work is both done and read. -/
def access [DecidableLE R] (H : R → R) (U b e : R) : R := chance U b e * H (chance U b e * b / e)

/-- The reader's comparison, rewritten with `k`. -/
theorem compare {p g l x y : R} (hp : 0 < p) (hg : 0 < g) :
    ((1 - p) * y * l < p * x * g ↔ (1 - p) * l / (p * g) * y < x) ∧ (p * x * g < (1 - p) * y * l ↔ x < (1 - p) * l / (p * g) * y) := by
  have hpg := mul_p hp hg
  have q : (1 - p) * l / (p * g) * y = (1 - p) * y * l / (p * g) := by grind
  rw [q]
  have a := div_lt (x := (1 - p) * y * l) (z := x) hpg
  have d := lt_div (x := (1 - p) * y * l) (z := x) hpg
  constructor
  · rw [a]; constructor <;> intro h <;> grind
  · rw [d]; constructor <;> intro h <;> grind

/-- **Equilibrium.** At every cost level there is exactly one equilibrium in which unknowns are read at all,
    and in it they are read with chance `min 1 (U*e/b)`. -/
theorem equilibrium [DecidableLE R] {H : R → R} {p g l b B e c rho U s : R} (hp : 0 < p) (hg : 0 < g) (hb : 0 < b) (hB : 0 < B) (he : 0 < e)
    (hr : 0 < rho) (fixed : c * b = rho * e * B) (x : Crossing H ((1 - p) * l / (p * g)) rho U) :
    (0 < s ∧ Eqm H p g l b B e c s) ↔ s = chance U b e := by
  have same : ∀ t : R, t * B / c = t * b / e / rho := fun t => same_rate hB he hr fixed
  have hUe := mul_p x.pos he
  constructor
  · rintro ⟨s0, h⟩
    have cmp := compare (l := l) (x := H (s * b / e)) (y := H (s * B / c)) hp hg
    have pos : 0 < s * b / e := div_p (mul_p s0 hb) he
    have notAbove : ¬ U < s * b / e := fun hn => by
      have := x.above _ hn; rw [← same] at this
      have := h.read_no (cmp.2.2 this); grind
    have full : s * b / e < U → s = 1 := fun hn => by
      have := x.below _ pos hn; rw [← same] at this
      exact h.read_yes (cmp.1.2 this)
    have a := div_lt (x := s * b) (z := U) he
    have d := lt_div (x := s * b) (z := U) he
    have q : U * e / b * b = U * e := by grind
    unfold chance
    split
    · rename_i open_
      refine Classical.byContradiction fun hn => ?_
      have lt := mul_p (show 0 < 1 - s by have := h.s1; grind) hb
      exact hn (full (a.2 (by grind)))
    · rename_i shut
      have eq : s * b = U * e := by
        refine Classical.byContradiction fun hn => ?_
        by_cases w : s * b < U * e
        · have := full (a.2 w); grind
        · exact notAbove (d.2 (by grind))
      have : (s - U * e / b) * b = 0 := by grind
      grind
  · intro hs
    have cmp := compare (l := l) (x := H (s * b / e)) (y := H (s * B / c)) hp hg
    unfold chance at hs
    split at hs
    · rename_i open_
      subst hs
      have le : 1 * b / e ≤ U := by
        have := lt_div (x := 1 * b) (z := U) he
        grind
      refine ⟨by grind, by grind, by grind, fun _ => rfl, fun h => ?_⟩
      have bad := cmp.2.1 h
      rw [same] at bad
      by_cases w : 1 * b / e < U
      · have := x.below _ (div_p (by grind) he) w; grind
      · have w' : 1 * b / e = U := by grind
        rw [w'] at bad; have := x.exact; grind
    · rename_i shut
      have q : U * e / b * b = U * e := by grind
      have u : s * b / e = U := by grind
      have s0 : 0 < s := by rw [hs]; exact div_p hUe hb
      have s1 : s < 1 := by rw [hs]; exact (div_lt hb).2 (by grind)
      refine ⟨s0, by grind, by grind, fun h => ?_, fun h => ?_⟩
      · have bad := cmp.1.1 h; rw [same, u] at bad; have := x.exact; grind
      · have bad := cmp.2.1 h; rw [same, u] at bad; have := x.exact; grind

/-- **The door.** Doing and faking get cheaper at the same rate, so `rho` never moves. For an unknown author:
    1. they are read with chance `min 1 (U*e/b)`, in the only equilibrium in which they are read at all;
    2. while work is still costly (`b ≤ U*e'`), cheaper work means more of them get through;
    3. after that, access falls in step with the cost of work;
    4. and it goes to zero: below any `t` you pick, once work is cheap enough. -/
theorem the_door [DecidableLE R] {H : R → R} (up : ∀ x y, x ≤ y → H x ≤ H y) {p g l b B rho U : R} (hp : 0 < p) (hg : 0 < g)
    (hb : 0 < b) (hB : 0 < B) (hr : 0 < rho) (x : Crossing H ((1 - p) * l / (p * g)) rho U) :
    (∀ e c s, 0 < e → c * b = rho * e * B → ((0 < s ∧ Eqm H p g l b B e c s) ↔ s = chance U b e)) ∧
    (∀ e e', 0 < e' → e' ≤ e → b ≤ U * e' → access H U b e ≤ access H U b e') ∧
    (∀ e e', 0 < e' → e' ≤ e → U * e ≤ b → access H U b e' = e' / e * access H U b e) ∧
    (∀ e t, 0 < e → U * e < t * b → chance U b e < t) := by
  refine ⟨fun e c s he fixed => equilibrium hp hg hb hB he hr fixed x, ?_, ?_, ?_⟩
  · intro e e' he' le still
    have m := mul_nn (show 0 ≤ e - e' by grind) (show 0 ≤ U by have := x.pos; grind)
    have a : chance U b e = 1 := by unfold chance; grind
    have d : chance U b e' = 1 := by unfold chance; grind
    unfold access; rw [a, d]
    have := opens up hb he' le
    have q : 1 * b / e = b / e := by grind
    have q' : 1 * b / e' = b / e' := by grind
    rw [q, q']; grind
  · intro e e' he' le past
    have he : 0 < e := by grind
    have val : ∀ z, 0 < z → U * z ≤ b → chance U b z = U * z / b := by
      intro z hz h; unfold chance; split
      · have : b = U * z := by grind
        grind
      · rfl
    have m := mul_nn (show 0 ≤ e - e' by grind) (show 0 ≤ U by have := x.pos; grind)
    unfold access
    rw [val e he past, val e' he' (by grind), work_goes_on (H := H) (U := U) hb he, work_goes_on (H := H) (U := U) hb he']
    grind
  · intro e t he cheap
    unfold chance; split
    · refine Classical.byContradiction fun hn => ?_
      have := mul_nn (show 0 ≤ 1 - t by grind) (show 0 ≤ b by grind); grind
    · exact (div_lt hb).2 cheap

/-! ### A case with nothing left to assume: costs spread evenly -/

/-- Personal multiples spread evenly between 0 and 1. -/
def even [DecidableLE R] (u : R) : R := if u ≤ 0 then 0 else if u ≤ 1 then u else 1

theorem even_up [DecidableLE R] : ∀ x y : R, x ≤ y → even x ≤ even y := by
  intro x y h; unfold even; grind

/-- With evenly spread costs the turning point exists and is `rho / k`, for any unknown (`1 < k`) whose reader
    can be won over at all (`k < rho`). -/
theorem even_crossing [DecidableLE R] {k rho : R} (hk : 1 < k) (hr : k < rho) : Crossing (even (R := R)) k rho (rho / k) := by
  have k0 : 0 < k := by grind
  have r0 : 0 < rho := by grind
  have q : rho / k * k = rho := by grind
  have big : 1 < rho / k := (lt_div k0).2 (by grind)
  have small : 1 / k < 1 := (div_lt k0).2 (by grind)
  have small0 : 0 < 1 / k := div_p (by grind) k0
  refine ⟨by grind, fun u u0 h => ?_, ?_, fun u h => ?_⟩
  · have h1 : u * k < rho := (lt_div k0).1 h
    have a : 0 < u / rho := div_p u0 r0
    have d : u / rho < 1 := (div_lt r0).2 (by have := mul_p u0 (show 0 < k - 1 by grind); grind)
    have v : even (u / rho) = u / rho := by unfold even; grind
    have w : k * (u / rho) < 1 := by
      have := (div_lt (x := u * k) (z := 1) r0).2 (by grind); grind
    have w' : k * (u / rho) < u := by
      have := (div_lt (x := u * k) (z := u) r0).2 (by have := mul_p u0 (show 0 < rho - k by grind); grind); grind
    rw [v]; unfold even; grind
  · have v : rho / k / rho = 1 / k := by grind
    have v' : even (1 / k) = 1 / k := by unfold even; grind
    have v'' : even (rho / k) = 1 := by unfold even; grind
    rw [v, v', v'']; grind
  · have h1 : rho < u * k := (div_lt k0).1 h
    have w : 1 < k * (u / rho) := by
      have := (lt_div (x := u * k) (z := 1) r0).2 (by grind); grind
    have a : 0 < u / rho := div_p (by grind) r0
    have v : even u = 1 := by unfold even; grind
    rw [v]
    by_cases z : u / rho ≤ 1
    · have : even (u / rho) = u / rho := by unfold even; grind
      rw [this]; exact w
    · have : even (u / rho) = 1 := by unfold even; grind
      rw [this]; grind

/-- **The door, with nothing assumed about the turning point.** -/
theorem the_door_even [DecidableLE R] {p g l b B rho : R} (hp : 0 < p) (hg : 0 < g) (hb : 0 < b) (hB : 0 < B)
    (unknown : 1 < (1 - p) * l / (p * g)) (winnable : (1 - p) * l / (p * g) < rho) :
    let U := rho / ((1 - p) * l / (p * g))
    (∀ e c s, 0 < e → c * b = rho * e * B → ((0 < s ∧ Eqm even p g l b B e c s) ↔ s = chance U b e)) ∧
    (∀ e e', 0 < e' → e' ≤ e → b ≤ U * e' → access even U b e ≤ access even U b e') ∧
    (∀ e e', 0 < e' → e' ≤ e → U * e ≤ b → access even U b e' = e' / e * access even U b e) ∧
    (∀ e t, 0 < e → U * e < t * b → chance U b e < t) :=
  the_door even_up hp hg hb hB (by grind) (even_crossing unknown winnable)

/-! Sanity check with ordinary fractions. Name 1/4, prize 1, faking six times as hard as doing, so `U = 2`.
    Honest work costing 1, 1/2, 1/4, 1/8: access is 1, 1, 1/2, 1/4. At cost 2 it is only 1/2. -/
example : access even (2 : Rat) 1 2 = 1/2 ∧ access even (2 : Rat) 1 1 = 1 ∧ access even (2 : Rat) 1 (1/2) = 1 ∧
    access even (2 : Rat) 1 (1/4) = 1/2 ∧ access even (2 : Rat) 1 (1/8) = 1/4 := by decide +kernel

end Door

#print axioms Door.name_needed
#print axioms Door.bar_formula
#print axioms Door.crossing
#print axioms Door.cheaper_faking_hurts
#print axioms Door.cheaper_doing_helps
#print axioms Door.better_name_helps
#print axioms Door.same_rate
#print axioms Door.narrows
#print axioms Door.shuts
#print axioms Door.work_goes_on
#print axioms Door.opens
#print axioms Door.known_stays
#print axioms Door.cheap_talk
#print axioms Door.counts_against
#print axioms Door.equilibrium
#print axioms Door.the_door
#print axioms Door.even_crossing
#print axioms Door.the_door_even
