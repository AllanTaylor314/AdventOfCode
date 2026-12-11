# +- X <> Y

ParseLine ← ⍣(
  0⋕°$"acc + _"
| 1⋕°$"_ - acc"
)⍣(
  ⊙⊓(⊢=@>|⋕)°$"_ if acc _ _"
| ⊙(0 NaN)
)°$"acc = _"

# acc ? ins acc
Forward ← ⨬(
  ⋅⋅⋅⋅∘
| ⨬+˜-⊙⊙⋅⋅∘
)◡⋅⋅⨬<>°⊟₄

$ acc = acc + 48 if acc < 460
$ acc = 1538 - acc
$ acc = 2109 - acc if acc > 1055
$ acc = acc + 513
$ acc = acc + -8 if acc > 1554
$ acc = 3937 - acc
$ acc = 4773 - acc if acc > 2385
$ acc = acc + 1 if acc > 2380
$ acc = 4765 - acc if acc < 2382
$ acc = acc + -1 if acc < 2384
$ acc = 4769 - acc if acc < 2385
$ acc = acc + -359
⍣(&fras"../inputs/2026/11.txt"◌|∘)
⊜[ParseLine]⊸≥@ 
2026
˜∧Forward
