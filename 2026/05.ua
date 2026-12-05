# x:int ? x:int a:int b:int
Rep ← ⍜⊥₁₀(⍜▽◌⤚=)
# x:int ? op:str x:int
Op ← ⨬(
  +⋕⊓⊡₁×₁₀        # [A] Append
| ⌊⨬×÷=@/⊃⊡₁(⋕⊡₂) # [*A] mul or [/A] div
| ⋕°⋕₈◌           # [oct]
| ⨬(⌊÷₁₀◌
    #   | ≡₀⍜⊥₁₀(⍜▽◌⤚=)⍜⊟₃↻₂∩⋕°$"[_->_]" # Doesn't handle 0->1 0
  | ≡₀(⍜°⋕(⍜▽◌⤚=)⊃⋅⋅∘⊙∘)∩⊡₀°$"[_->_]"
  )=@-⊸⊡2 # [bksp] backspace or [A->B] replace
)-₃⊸⧻

┌─╴test
  ˙⍤ =3 Op "[/3]" 9
  ˙⍤ =7 Op "[7]" 0
  ˙⍤ =17 Op "[7]" 1
  ˙⍤ =0 Op "[*9]" 0
  ˙⍤ =9 Op "[*9]" 1
  ˙⍤ =1 Op "[0->1]" 0 # This will be the death of me
└─╴

$ [9] [*9] [/2] [1->9] [oct] [bksp]
⍣(&fras"../inputs/2026/05.txt"◌|∘)
⊜□⊸>@ 
∩⌟₂⍥(▽⊸<10000⍆◴⊂♭◡≡⌞◇˜Op) 3 ∞ 0
⊓$Part₁$Part₂∩⊓/+◌
# ⍥(▽⊸<10000⍆◴⊂♭◡≡⌞◇˜Op) ∞
# /+
