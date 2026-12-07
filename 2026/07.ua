# AB ? A B
MatMul ← ⊞(/+×) ⊙⍉

# Mp ? i:int j:int M
Swap ← ⍜⊏⇌⊟

# Give the swap rows so the ith row
# has the largest value in the ith column
# from rows i onwards
# Mp ? i M
Pivot ← (
  # Move largest remaining row for pivot
  ⟜⍜⟜↘(
    Swap 0⊢⍖⌵⊸≡⊡
  )
  # Normalise pivot row
  ⟜(
    ⟜(⤙⊡˙⊟)
    ⍜⊡˜÷
  )
  # Eliminate entries below pivot
  #   (
  #     ˙⊟
  #     ⍜↘(
  #       ⍜°⊂(
  #         ⟜(-×⊙⊸≡⊢)dump△¤
  #       )
  #     )
  #   )
  # Alternative approach: Eliminate above and below
  ⍜⟜≡↘(
    =⊙°⊏
    ⟜¬
    # I should swap this for something that masks out the current row
    ⍜∩⌟₁▽(
      ⟜(-×⊙⊸≡⊢)
    )
    ◌
  )
)

# Solve Gw=b
# w ? G b
SolveSquare ← (
  ⍜⍉⊂ # Form [G|b]
  ∧Pivot⇡⊸⧻
  ≡⊣
)

# x ? A b
SolveWide ← (
  ⊓$A$b
  ⟜($G MatMul⟜($At⍉)
    ¤$w SolveSquare)
  MatMul∩⍉
  ≡⊢
)

# ----------------------

ExtractNames ← ⍣([□⊙⋅◌]°$"_ is at _,_"|[∩□⊙⋅⋅∘]°$"_ is _,_ from _"|⊟₃∩₃□°$"_ is between _ and _")

$ A is at 10606,13707
$ B is +17,-161 from A
$ C is -91,+60 from D
$ E is at 10379,13888
$ G is +0,-0 from H
$ SHOVEL is between F and C
$ F is at 9960,13817
$ D is between E and B
$ X is at 100,200
⍣(&fras"../inputs/2026/07.txt"◌|∘)

⊜□⊸≠@\n
⊸≡(⍜°□ ExtractNames)
⍆◴/◇⊂
Names ←
LineToEq ← ⍣(
  °$"_ is at _,_"
  ⊓(¯=Names□|∩⋕)
| °$"_ is _,_ from _"
  ⊓(×₋₁=Names□|∩⋕|=Names□)
  ⊃(+⊙⋅⋅∘|⋅⊙∘)
| °$"_ is between _ and _"
  ∩₃(=Names□)
  ⊓×₋₁∩÷₂
  ⊓(++|∩0)
)

≡LineToEq

# $ A is at 10606,13707
# °$"_ is at _,_"

# $ B is +17,-161 from A
# °$"_ is _,_ from _"

# $ D is between E and B
# °$"_ is between _ and _"

# ∩₃⌞₁⊏⍏¯⊸⌵

∩⌞₁SolveWide
⊗Names {"SHOVEL" "X"}
∩⌞₁⊏
⍜⊟(⁅¯⍉)
∩/$"_,_"
⊓$Part₁$Part₂
