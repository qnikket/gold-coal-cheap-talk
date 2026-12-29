# Equal Output, Unequal Trust

**How cheap imitation locks out newcomers.** Working paper in progress, by Aniket Singh.

When anyone can produce work that looks good, who gets believed?

Good-looking work used to be hard to fake, so it spoke for its author, even an unknown one. AI makes it cheap to fake. This paper shows what follows. Honest people nobody knows yet stop being read, while known people still are. And the same technology first helps newcomers, then shuts them out.

![The door opens for unknown authors, then shuts](figures/door.png)

*Made-up numbers, to show the shape.* A short version is in the [slides](slides.pdf).

## The model

One author, one reader, one paper that looks good. The reader can't tell real work from a fake.

| Symbol | Meaning |
|---|---|
| $p$ | chance the author is honest, judged by their name |
| $e$, $c$ | cost of honest work; cost of a fake that looks the same |
| $b$ | what being read is worth |
| $r$, $W$ | chance a fake that is read gets caught; what the faker then loses |
| $g$, $\ell$ | reader's gain from real work; loss from a fake |

Three combinations do all the work:

- $B=(1-r)\,b-r\,W$ is what being read is worth to a faker.
- $k=\dfrac{(1-p)\,\ell}{p\,g}$ is how many real papers the reader needs for each fake. An unknown author has $k>1$.
- $\rho=\dfrac{c/B}{e/b}$ is how much harder faking is than doing.

## Results

| | Result | Proof |
|---|---|---|
| 1 | Cheap faking caps how often an unknown author is read: $\Pr(\text{read})\le c/B$ in every equilibrium | `Lockout.unknown_bound` |
| 2 | Once $c/B<e/b$, no unknown author does honest work in any equilibrium | `Lockout.lockout` |
| 3 | A known author can still be read every time, however cheap faking gets | `Lockout.known_is_read` |
| 4 | Let AI cut $e$ and $c$ at the same rate. Unknown authors gain access, then lose it: $\Pr(\text{read})=\min(1,\,Ue/b)$ | `Door.the_door` |
| 5 | At $\rho=1$, good-looking work says nothing beyond the author's name | `Door.cheap_talk` |

In result 4, people differ in their costs, and $U$ is the turning point up to which honest work is common enough for reading to pay. `the_door` takes $U$ as given. `Door.the_door_even` doesn't need to: when costs are spread evenly, it proves that $U$ exists and equals $\rho/k$.

## Check the proofs

All five results are proved in [Lean 4](https://lean-lang.org), a computer proof checker. The files need Lean 4.33.0 and no libraries. Each takes a few seconds:

```
cd proofs
lean Lockout.lean
lean Door.lean
```

No errors means every step was accepted. The last lines list the axioms each result uses, which are only Lean's three standard ones. Nothing is left unproved.

Lean checks that the conclusions follow from the assumptions. It doesn't check that the world looks like the model.

## What is here

| | |
|---|---|
| [`proofs/Lockout.lean`](proofs/Lockout.lean) | the basic model: lockout, names, checks |
| [`proofs/Door.lean`](proofs/Door.lean) | people with different costs: the door opens, then shuts |
| [`figures/door.py`](figures/door.py) | draws the figure above |
| [`slides.pdf`](slides.pdf) | six-slide summary |

Released under the [MIT License](LICENSE).
