# Gold, Coal, and Cheap Talk: research plan

Status: proposal, 28 December 2026. No project code has been written. Section 4 holds the decision that needs your yes.

## 1. The short version

The blueprint asks whether generative AI is good or bad for science on net. That number can't be credibly estimated in 2026, and the theory around it has been written several times this year. But the blueprint contains a smaller question that nobody seems to have answered with data:

> **When arXiv capped submitters at two papers a month on 1 October 2026, which papers disappeared, where did they go, and were they the bad ones?**

This is one shock on one platform, using public data, and any answer is publishable. It keeps your title, your gold/coal language and your mechanism-design punchline. It also replaces the infeasible parts of the blueprint (cross-venue DiD, a dollar value for ΔW) with things we can measure.

Working title: *Gold, Coal, and Cheap Talk: Who Does a Submission Cap Screen Out?*

## 2. What I checked, and what it changes

**Theory is crowded.** These 2026 papers are missing from your Table 1, or are bigger threats than it suggests:

| Paper | What it already does |
|---|---|
| Achim, *The Verification Bottleneck* (arXiv 2611.02265) | Your Section 2, in general equilibrium. Cheaper production erodes single crossing, the editor pools types, reviewers withdraw, and verified knowledge falls past a threshold. Also shows total surplus can still *rise*, because production gets cheaper. |
| Lopez-Lira & Seyfi, *One Prompt, One Paper* (SSRN 6337880) | Planner sets fees and capacity; welfare collapses without policy and rises with optimal fees. Finance authors. (Abstract only.) |
| Gondhi, Shen & Zou, *AI and Quantity Traps* (FTG, Fall 2026) | Noisier screening leads researchers to submit more. Caps control quantity, thresholds control selection. (Summary only.) |
| Bichler & Gopal (arXiv 2611.38915) | When certification still rewards substance once polish is cheap. |
| Fourie (arXiv 2608.14760); Atasu; Bergstrom & Gross | Fees in a journal hierarchy; congestion; submission-quality feedback loops. |
| Shah (arXiv 2606.10293); Mumcu & Yilmaz (arXiv 2606.30285) | How quotas should count co-authors. |

I found no empirical evaluation of any cap, quota or fee. That is the opening.

**The raw counts hold up, and they are striking.** I recovered monthly totals from arXiv's ID sequence on its public Google Cloud mirror. They match your figures exactly.

| Month | 2025 | 2026 | Growth |
|---|---|---|---|
| August | 21,825 | 31,173 | +43% |
| September | 26,646 | 40,363 | +51% |
| **October (cap starts)** | 27,692 | 42,152 | +52% |
| **November** | 23,478 | 41,912 | **+79%** |
| December (2026 to the 28th) | 25,075 | 41,457 | +65% so far |

Growth *accelerated* after the cap. That alone doesn't show the cap failed, but it says the flood isn't coming from the people the cap restrains.

**The cap does bind, but on a thin slice.** I pulled arXiv metadata for every paper posted from September to December 2026 and counted papers per submitter name:

| | Sept (before) | Oct | Nov | Dec (partial) |
|---|---|---|---|---|
| Submitters | 32,836 | 36,622 | 34,881 | 33,693 |
| Share posting exactly 2 | 10.6% | 13.5% | 13.7% | 13.2% |
| Share posting exactly 3 | 2.6% | 0.8% | 0.7% | 0.8% |
| **Papers above the cap** | **5.4%** | **2.1%** | **2.0%** | **2.2%** |

- *It binds.* Submitters pile up at two, as a binding cap predicts. In 2017–2019 only 2.6–2.9% of papers sat above two, so heavy submitting had about doubled.
- *It is small.* The drop is worth about 1,400 papers a month. October alone ran about 14,500 papers above the previous October. The cap offset roughly a tenth of one year's growth.
- *Some papers were only delayed.* Before the cap, people with two or more papers in a month were slightly more likely than one-paper people to post on the 1st or 2nd of the next month (12.7% against 10.9%). After it, the gap widened to 15.9% against 10.1% in November, and 16.6% against 10.9% in December.
- *Solo authors may be hit harder.* From September to October, above-cap solo papers fell 68% and above-cap team papers fell 55%.

Treat all of this as a first look. It is a raw before-and-after comparison with one pre-cap month and no seasonal adjustment. The remaining 2% above the cap is probably shared names and exemptions, which I haven't separated.

**The obvious design would have failed.** In the 2017–2019 data, among submitters with three or more papers in a month, the average the next month is 0.66, and only 5.8% exceed two again. So "compare heavy submitters before and after October" would show a huge drop with no policy at all. It is the Renault–Bergeaud–Bosquet critique in mirror image, and it rules out the exposure DiD in your Section 4.

**Corrections to the blueprint**

- *Kusumegi et al.* The authors replied to the critique (arXiv 2607.28968) with four designs that avoid first-detection timing, and still find a positive association. Table 1 currently gives one side only.
- *Lawford.* Quotas do not generally beat fees. They win only if $\sigma_d^2 + 2\gamma \ge \frac{K(M-K)}{M^2(M+1)}$, meaning authors differ enough in how strongly fees deter them. If everyone responds alike, the **fee strictly wins**.
- *JPART.* The pilot began 1 July 2026, but the three-per-year limit starts 1 January 2027. There is no 2026 outcome to study.
- *The Accounting Review.* The cap exists (eight first-round submissions per 24 months), but I couldn't find when it began. Don't call it a 2026 shock yet.
- *California Management Review.* It adopted fees because its caps had proved insufficient, so its fee is a response to cap failure and not a clean comparison.
- *Zhao et al.* The 46% persistence figure is 62 of 134 hand-checked citations, bioRxiv to PMC only. The preprint version said 85.3%, and 146,932 fakes rather than 128,193. Cite the Nature version and state the scope.
- *NeurIPS.* The 89 citation rejections were in the main track, not the position track. Sources conflict on appeals (3 granted, or about 25 of 463). Also, "12.7%" appears in your notes for two different things; check both.

I read Achim, Lawford, the Kusumegi exchange and the Zhao preprint in part or in full. I have **not** independently verified Topaz, Hao, Cowgill or the *Journal of Informetrics* paper.

## 3. The propositions, steelmanned

### P1. Polish used to be a Spence signal

**Strongest version.** A paper is testimony. Its author asserts something and vouches for having done the work. Readers can't check most of it, so they lean on craftsmanship as evidence of care. Ellison (2002) already separates a paper's importance from its craftsmanship. Kusumegi et al. supply the best evidence: writing complexity predicts publication for human-written papers, and the sign *flips* for LLM-assisted ones.

**Where it breaks.** Polish was never purely a signal of quality. It was partly an index of native English, training and money. So its collapse destroys information and removes an unfair tax at the same time. Any fix that restores costly signals risks restoring the tax.

**What we do.** Take P1 as motivation, cite the reversal, and don't re-prove it. Ask who pays for the replacement screen.

### P2. AI kills single crossing, so authors pool

**Strongest version.** When everyone can produce fluent text for almost nothing, fluency can't separate anyone.

**Where it breaks.** As written, this doesn't follow. Let an author of type $\theta$ choose polish $s$, with $U = b\,\pi(s,\theta) - c(s,\theta)$. Sorting needs

$$U_{s\theta} = b\,\pi_{s\theta} - c_{s\theta} > 0 .$$

AI sends $c_{s\theta} \to 0$, but separation survives if $\pi_{s\theta} > 0$, that is, if polish pays off more for authors whose work is real. That happens exactly when someone checks. With checking intensity $r$ and $\pi = p(s)\,[1 - r(1-\theta)]$, we get $\pi_{s\theta} = r\,p'(s)$, which is zero without verification and positive with it.

**What we do.** Turn the flaw into the paper's one theoretical idea: **AI moves sorting from the cost side to the consequences side.** After AI, a screen can work only through (a) checking plus penalties, (b) scarcity within an author's own portfolio, or (c) wealth. Audits are (a), quotas are (b), fees are (c). That organises your mechanism table in one line.

### P3. It is "toxic cheap talk"

**Strongest version.** In Crawford–Sobel the receiver can ignore the message. An editor can't ignore a submission: each one is a claim on someone's attention. The harm comes from the obligation to look, not from the talk.

**Where it breaks.** A theorist will object that a manuscript is checkable at a cost, so this is costly verification (Townsend; Ben-Porath, Dekel & Lipman), not cheap talk. Your quote-stuffing analogy has a similar problem: stuffers want to slow the exchange, authors don't.

**What we do.** Keep the title and define the term once: *spam with an inspection obligation*. Use the finance link where it is strongest, which is rationing messages by quantity or by price (order-to-trade caps versus message fees). One paragraph, no more.

### P4. Papers are gold or coal

**Strongest version.** Some work adds to knowledge and some subtracts from it, and a welfare account must net them.

**Where it breaks.** This is the deepest problem, in three parts.

1. *Coal isn't a type of author.* Zhao et al. explicitly reject "a few bad apples": fake references are thinly spread through otherwise legitimate papers. That looks like hidden *action* (skipping the check), not hidden *type*.
2. *Coal isn't falsehood.* An honest paper that turns out wrong still serves science. What harms it is indifference to whether a claim is true, which is Frankfurt's definition of bullshit. A fabricated reference is a rare direct trace of that: proof that nobody looked.
3. *The thermometer is in the fire.* Citations and acceptances are produced by the signalling system we say has broken. They can't also be the neutral measure of gold.

**What we do.** Define coal as **unwarranted** work, observed through references that don't exist. Model it at the level of the *draft*, not the author. That is also the level at which a quota acts, so theory, measurement and policy line up.

### P5. Net welfare can be written as ΔW and estimated

**Strongest version.** Without a common ledger, optimists count discoveries, pessimists count slop, and nobody is answerable to the other side.

**Where it breaks.**

- The equation uses $\Delta N_L$ for both submissions (which cost referee time) and publications (which contaminate). Those are different populations.
- $\Delta M$ double-counts, since wrongly rejected gold already lowers $\Delta N_H$.
- It omits the time authors save, which Achim shows can flip the sign.
- Gold is slow and heavy-tailed; coal is fast and visible. One AlphaFold outweighs a great many junk papers, and it won't show up in a 12-month window. Any 2026 ledger is biased toward coal by construction.

A corrected version, with $S$ for submissions and $A$ for accepted papers:

$$\Delta W = \underbrace{\Delta A_H v_H}_{\text{gold}} - \underbrace{\Delta A_L |v_L|}_{\text{contamination}} - \underbrace{\kappa\,\Delta S}_{\text{checking}} + \underbrace{\Delta C}_{\text{author time saved}}$$

**What we do.** Stop estimating $dW/d\text{AI}$. Estimate the ingredients of $dW/d\text{policy}$ and report a **break-even ratio**. If a rule removes $L_R$ coal papers and $G_R$ clean ones, it helps if and only if

$$\frac{v_H}{|v_L|} < \frac{L_R + (\kappa/|v_L|)(L_R + G_R)}{G_R}.$$

Counting every clean paper as gold overstates $G_R$, which stacks the deck against the rule. The reader supplies the values; we supply the threshold.

### P6. Quotas screen on quality, fees screen on wealth

**Strongest version.** A quota makes authors rank their own work, using information no referee has. ICML evidence suggests authors do this well: their self-rankings predict later citations better than review scores do (Su et al. 2026, via Lawford).

**Where it breaks.** A cap only restrains people who submit a lot. Zhao et al. find fake references concentrated among small teams and inexperienced authors; on arXiv, 32% of those citing them had no prior publications. If coal arrives one paper at a time from newcomers, a cap can't touch it. And because arXiv charges only whoever clicks submit, a five-person team effectively has ten slots and a solo author has two. **The cap may be screening on team size, not quality.**

**What we do.** This is the paper. It gives sharp predictions that could go either way.

### P7. Staggered venue policies identify the effects

**Strongest version.** Venues changed rules on different dates for reasons unrelated to any one author. That is rare and useful.

**Where it breaks.** arXiv stacked five rules in twelve months. The cap covered every category at once, so no category is untreated. Journals adopted rules *because* they were flooded, and their submission data are private.

**What we do.** Use the one shock with a sharp numerical threshold and public microdata, and let its shape do the identifying. The policy post is dated the day the rule took effect, which limits anticipation.

## 4. Three ways to do it

| | A. The cap paper | B. The full blueprint | C. Theory-led |
|---|---|---|---|
| Question | Who does a cap screen out? | Is AI net good for science? | Quotas, fees or audits? |
| Data | Public, one source | Five or more sources, several private | None |
| Main risk | Someone else gets there first | No credible identification | Achim and others are already out |
| Draft | Mid-February | Late 2027, realistically | Spring, into a crowd |

**I recommend A.** B's best parts survive inside it: the welfare logic becomes the break-even ratio, and the mechanism comparison becomes the policy frontier below. The rest of B is a natural second paper once 2026 papers have had time to earn or lose a reputation.

## 5. Design of the cap paper

**Data.** arXiv metadata gives submitter name, author list, category and timestamp for each paper. PDFs are free on Google Cloud. OpenAlex, also free in bulk, supplies prior records and reference matching; its next release is due 13 January.

**Step 1. How much does it bite?** Measure the share of papers above two per submitter-month just before the cap. Split the 2025–26 growth into *more submitters* and *more papers per submitter*. If growth is mostly new submitters, caps are aimed at the wrong margin.

**Step 2. Where did the missing papers go?** Compare the distribution of papers per submitter before and after, and look for bunching at two. Then account for every missing paper:

- *Deferred*: a spike on the 1st of the next month, among people who had hit the cap
- *Rotated*: a co-author submits in place of the team's usual submitter
- *Diverted*: posted to another server
- *Gone*: none of the above

The counterfactual is the July–September 2026 distribution, adjusted for the seasonal change in earlier years. We test it by predicting the fourth quarters of 2024 and 2025, when there was no cap.

**Step 3. Were they the bad ones?** Compare the fabricated-reference rate of an author's third-and-later papers in a month with that of all papers, before the cap:

$$\rho = \frac{\Pr(\text{coal} \mid \text{above the cap})}{\Pr(\text{coal})}$$

The cap is well aimed if $\rho > 1$. Then test self-ranking: do capped authors' remaining papers get cleaner?

**Step 4. Would another rule do better?** Apply each real rule to the same pre-cap papers: arXiv's per-submitter cap, a per-author cap, TMLR's harmonic quota and ICLR's newcomer rule. Plot coal removed against clean papers removed, with break-even ratios. This replaces the cross-venue DiD. Only arXiv's cap is checked against real behaviour; the others are simulations and will be labelled that way.

**Step 5. Who pays?** Show the burden by team size, prior record and country.

**Is there enough data?** January–September 2026 has about 270,700 papers. Between 7,500 (at the 2017–19 share) and 14,700 (at September's share) sit above the cap. Taking the low end: if 8% of papers have an unmatched reference, comparing 7,500 with 40,000 others detects a gap of about 1 percentage point (80% power). The 8% is my assumption, to be replaced in week 1.

**What each result would mean**

| Finding | Message |
|---|---|
| $\rho \le 1$ | The flagship anti-slop policy hits the wrong people. |
| $\rho > 1$, papers mostly gone | Self-screening works; first field evidence. |
| $\rho > 1$, papers mostly rotated or deferred | Right target, leaky rule; count co-authors. |
| Burden falls on solo and newcomer authors | The cap rebuilds the tax AI had removed. |

### Threats to take seriously

1. **Only posted papers are visible.** Rejected ones use up a slot but never appear, so "gone" includes "rejected". Ask arXiv for aggregates.
2. **Submitters are names, not IDs.** Common names merge people and exaggerate heavy use. Re-run on rare names. Also confirm that the field doesn't change when a co-author uploads a revision.
3. **Mean reversion.** Never define treatment by a recent busy month.
4. **Overlapping events.** ICLR 2027 brought in its own limits that autumn. Re-run without machine learning categories.
5. **Circularity.** An automated reference check can't be scored on a coal measure built from references. Leave it off the frontier and discuss it separately.
6. **Goodhart.** Once platforms check references, fakes vanish and careless work remains. The measure has a shelf life, which is another reason to move now.
7. **Naming people.** Report aggregates only, never individuals. Ask Utah's IRB for an exemption determination early.

**Validation gate.** Before any headline result, every estimator must return zero on (i) pretend caps in October 2024 and October 2025 and (ii) simulated data with realistic mean reversion and no policy. Post a time-stamped analysis plan before looking at reference outcomes.

## 6. Getting it out fast

**The real competitor** is the Cornell–Berkeley group behind the *Science* and *Nature* papers. It includes arXiv's founder, already has a working reference checker, and has data on rejected submissions. Assume they can count things faster than we can. Our edge is economics: bunching, displacement, self-screening and the break-even logic.

| Dates | Work | Done when |
|---|---|---|
| 28 Dec – 3 Jan | Pull 2022–25 metadata for seasonal baselines; separate shared names; finish Step 1 | Bite and growth split are final |
| 4 – 10 Jan | Post analysis plan; placebo gate; Step 2 | Placebos are flat |
| 11 – 24 Jan | Reference checking on sampled PDFs; Step 3 | $\rho$ has a confidence interval |
| 25 Jan – 7 Feb | Steps 4–5; full draft | Five exhibits, complete text |
| 8 – 14 Feb | Advisor and one hostile reader; revise | Objections answered |
| ~15 Feb | Post to SSRN and arXiv | Public and time-stamped |
| By 1 Mar | Submit | |

That is seven weeks instead of twelve. Coding and drafting on my side take hours, not weeks. The calendar is set by download limits, the 13 January OpenAlex release and human reading time.

**Go / no-go: passed on 28 December.** The bar was at least 2% of September 2026 papers above the cap, plus visible bunching at two. We got 5.4% and clear bunching. The next gate is 10 January: if the same estimator finds "bunching" in October 2024 or 2025, when there was no cap, drop Step 2 and write a shorter paper from Steps 1, 3 and 4, *where the coal is, and which rules would find it.*

**Shape.** Write it short: about 6,000 words and five exhibits. Short papers are quicker to write, referee and revise.

1. Introduction: record submissions in the first month of a cap
2. Setting: the rule and its loophole
3. One-page model: the P2 result, plus a cap's limits when growth comes from new entrants
4. Data and the coal measure
5. Bite and displacement
6. Targeting and the policy frontier
7. What this can't tell you: net welfare, and why

**Where to send it.** First *AER: Insights*, whose format fits. Then *Management Science*, which published Cowgill et al. and counts in finance departments. Then *AEJ: Economic Policy* or *Research Policy*. Check current length limits before formatting.

**Practical snags**

- arXiv suspended new registrations in late December (reportedly until the 28th), and since January 2026 new authors need an endorsement. If you don't have an account that can post in economics, line up an endorser now. SSRN is the backup.
- We are writing about fabricated references. Every citation gets opened and checked by hand, and AI assistance gets disclosed.

## 7. What I need from you

1. **Approve A**, or tell me what you'd miss from B.
2. **Is this solo or with your advisor?** It affects the February read and the outlet, not the design.
