# Analysis plan: bite and displacement

Written 28 December 2026, before the estimators below were run on the full 2022–2026 data.

**What I had already seen.** Raw September–December 2026 distributions of papers per submitter name (above-cap share 5.4% in September, about 2% after), the first-two-days shares for the same months, and 2017–2019 distributions. Nothing on references, quality, or 2022–2025. The estimators were therefore chosen knowing that a drop exists, but not knowing how large pseudo-effects are in other years.

## Definitions

- **Paper**: one arXiv id. Its month $t$ is the UTC calendar month of its first version.
- **Submitter** $s$: the normalised name in arXiv's submitter field.
- $n_{st}$: papers by $s$ in month $t$.
- $B_t = \sum_s \min(n_{st}, 2)$ papers inside the cap; $X_t = \sum_s \max(n_{st}-2, 0)$ papers above it.
- **Above-cap ratio**: $x_t = X_t / B_t$. The denominator is not cut by the cap itself, unlike a share of all papers.

## Counterfactual (primary)

For a cap starting in month $c$ and horizon $h \in \{0,1,2\}$, take the ratio pooled over the three months before $c$, and add the average seasonal change over the same months of up to three earlier years:

$$\log x^{cf}_{c+h} = \log \bar x_{[c-3,\,c-1]} + \frac{1}{|Y|}\sum_{y \in Y}\left(\log x_{c+h-12y} - \log \bar x_{[c-3-12y,\,c-1-12y]}\right)$$

- **Effect**: $T_c = \frac13 \sum_h \log(x_{c+h}/x^{cf}_{c+h})$
- **Missing papers**: $\text{Miss}_{c+h} = (x^{cf}_{c+h} - x_{c+h})\,B_{c+h}$

*Shared names.* Two people with the same name, each inside the cap, look like one person above it. They do so before and after, so they cancel in $\text{Miss}$ but inflate the *level* of $x$. Hence the cap's bite is $\text{Miss}$, not $x$.

## Bunching

Apply the same counterfactual to $N_2/N_1$ and $N_{3+}/N_1$, where $N_k$ is the number of submitters with exactly $k$ papers. Report the excess at two relative to the shortfall above two.

## Inference and the gate

Re-estimate $T_c$ for every pseudo-cap month whose three-month window ends before October 2026 and which has at least one earlier year of data. These placebo estimates are the main measure of uncertainty.

**The gate passes only if both hold:**

1. For October 2023, 2024 and 2025, $|T_c| < \tfrac13 |T_{\text{Oct 2026}}|$.
2. $T_{\text{Oct 2026}}$ is more extreme than every placebo estimate.

If it fails, Step 2 of the research plan is dropped, as already stated there.

## Displacement

- **Rotated.** Assign each paper a *predicted* submitter: the listed author who most often submitted in the 12 months before the reference window, or the first author if nobody has a history. This never uses who actually clicked submit. Compute missing papers under predicted submitters. If co-authors merely swap, nothing is missing by this count. Because prediction is imperfect, scale by $a$: the fall in $X$ under predicted submitters when above-cap papers are deleted by hand from pre-cap months, divided by the fall under actual submitters.

$$\text{Rotated share} = 1 - \frac{\text{Miss}^{pred}/a}{\text{Miss}}$$

- **Deferred (lower bound).** Among papers from days 1–21 of month $t$, compare the share posted on days 1–2 between people with two or more papers in $t-1$ and people with exactly one. Subtract the average gap in months before October 2026.
- **Unaccounted.** The remainder. It includes papers dropped, merged, rejected, held, posted elsewhere, or deferred past day 2.

## Robustness, fixed in advance

1. Submitter defined as name × archive group (cs, math, physics, other).
2. Names active in three or more archive groups dropped (likely shared names).
3. Machine learning categories dropped (cs.LG, cs.AI, cs.CL, cs.CV, stat.ML), because of ICLR 2027's own limits.
4. Months counted in US Eastern time.
5. December 2026 dropped, since it is incomplete.
6. Whether the submitter field changes when papers are revised, checked against the August 2020 metadata dump.

## Growth split

$\Delta \log(\text{papers}) = \Delta \log(\text{submitters}) + \Delta \log(\text{papers per submitter})$, for July–September 2026 against July–September 2025, plus the share of growth from names not seen since January 2022.

Any departure from this document is listed in the results with a reason.
