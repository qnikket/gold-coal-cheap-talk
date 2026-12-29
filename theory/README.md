# Equal Output, Unequal Trust: the proofs in Lean

*Working paper in progress.*

When anyone can produce work that looks good, who gets believed? In this model, cheap faking locks out honest people nobody knows yet, while known people are still read. The same technology first helps newcomers and then shuts them out.

## The model

One author, one reader, one paper that looks good. The reader can't tell real work from a fake.

| Symbol | Meaning |
|---|---|
| `p` | chance the author is honest, judged by their name |
| `e`, `c` | cost of honest work; cost of a fake that looks the same |
| `b` | what being read is worth |
| `r`, `W` | chance a fake that is read gets caught; what the faker then loses |
| `g`, `l` | reader's gain from real work; loss from a fake |
| `B = (1-r)b - rW` | what being read is worth to a faker |
| `k = (1-p)l / (pg)` | real papers per fake the reader needs; an unknown author has `k > 1` |
| `rho = (c/B) / (e/b)` | how much harder faking is than doing |

## What is proved

| Result | Theorem |
|---|---|
| An unknown author is read with chance at most `c/B`, in every equilibrium | `Lockout.unknown_bound` |
| Once `c/B < e/b`, no unknown author does honest work in any equilibrium | `Lockout.lockout` |
| A known author can be read for certain however cheap faking gets | `Lockout.known_is_read`, `Door.known_stays` |
| Better checks, or enough to lose, make it possible for anyone to be read | `Lockout.stake_or_check_is_read` |
| When doing and faking get cheaper at the same rate, unknown authors gain access and then lose it | `Door.the_door` |
| When faking is as easy as doing, good-looking work says nothing beyond the name | `Door.cheap_talk` |

`the_door` takes as given a turning point `U`, up to which honest work is common enough for reading to pay. `the_door_even` assumes nothing of the kind: when costs are spread evenly, the turning point exists and equals `rho / k`.

## Check it yourself

No libraries are needed, only Lean 4.33.0. Each file takes a few seconds:

```
lean Lockout.lean
lean Door.lean
```

No errors means every proof is accepted. The last lines list the axioms each result uses, which are only Lean's three standard ones. Nothing is left as `sorry`.

Lean checks that the conclusions follow from the assumptions. It doesn't check that the world looks like the model.
