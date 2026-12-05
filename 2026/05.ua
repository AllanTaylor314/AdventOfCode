# x:int ? op:str x:int
Op ← ⨬(
  +⋕⊓⊡₁×₁₀        # [A] Append
| ⌊⨬×÷=@/⊃⊡₁(⋕⊡₂) # [*A] mul or [/A] div
| ⋕°⋕₈◌           # [oct]
| ⨬(⌊÷₁₀◌
  | ≡₀(⍜°⋕(⍜▽◌⤚=)⊃⋅⋅∘⊙∘)∩⊡₀°$"[_->_]"
  )=@-⊸⊡2 # [bksp] backspace or [A->B] replace
)-₃⊸⧻

$ [9] [*9] [/2] [1->9] [oct] [bksp]
⍣(&fras"../inputs/2026/05.txt"◌|∘)
⊜□⊸>@ 
∩⌟₂⍥(▽⊸<10000⍆◴⊂♭◡≡⌞◇˜Op) 3 ∞ 0
⊓$Part₁$Part₂∩⊓/+◌
