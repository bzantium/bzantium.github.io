# Owner feedback ledger

The owner's corrections, turned into rules. Read it before drafting (step 3), check every
**confirmed / always** rule in the revision passes (step 5) and the pre-publish checklist, and give
the fresh-eyes reviewers the confirmed rules to check against.

How to keep it:

- One row per piece of feedback: the date, the owner's words (Korean, short, quoted as said; mark a
  paraphrase relayed by someone else as such), the rule in English, scope and status.
- **Scope:** `always` (applies to every post) or `this post` (applies to the post named in the
  rule; it can be promoted to `always` when the owner says so or it recurs).
- **Status:** `confirmed` (the owner said it as a general direction or approved it as a rule) or
  `candidate` (inferred from one correction; ask the owner before treating it as a rule).
- A new correction that matches an existing rule: add the date to that row instead of a new row.
  A rule the owner reverses: mark it `retired` with the date, don't delete it.
- Rules that already live elsewhere in the skill link there instead of restating them.

Before adding a row, turn what the owner said into a rule; don't paste it in:

- **Quote the feedback, not the conversation.** "Owner's words" is the clause that states the
  direction ("숫자 나열은 피하라"), not the question or request around it ("...반영되어있지?").
- **Add nothing the owner didn't say.** No thresholds, counts or examples of your own in the
  rule. If a threshold would help, propose it to the owner and mark the row `candidate`.
- **Merge before adding.** Search the skill for rules on the same idea (SKILL.md, `style.md`,
  `structure.md`, `announce.md`, this ledger). Put the rule in the one place a writer reads it,
  reword or fold in the scattered pieces, and make the others point there. The row then names
  that place in one line.
- **Show the owner the result** (the row, the section and what it replaced) before the PR is
  merged.

## Rules

| # | Date | Owner's words | Rule | Scope | Status |
|---|---|---|---|---|---|
| F1 | 2026-12-05 | "이것만 덩그러니 있는거 이상한데?" (a one-line hook on the agentic RL post) | No lone hook line at the top of a post. The hook sits inside the narrative, and any number in it is set up first (what the recipe needed, what I had) so the reader knows what it is measuring. | always | confirmed |
| F2 | 2026-12-05 | "나도 블로그보고 reproduce 해보고 싶었는데 자원이 없더라", "나에겐 colab pro 정도밖에 없었다" | First-person motive grounded in the author's real situation (I wanted to reproduce X; I didn't have Y; so I tried Z), never abstract curiosity ("I wanted to know how much hardware it really needs"). Only motives the owner stated (SKILL.md, first person). | always | confirmed |
| F3 | 2026-12-05 | "사람냄새나게 고군분투한 스토리를 기반으로 ... 어떻게 문제를 해결해 나가는지", "고군분투 했는지 스토리텔링이 빈약한거같아" | Tell the human struggle: the walls in the order they were hit, each with how it was solved. Plain feelings, no melodrama, nothing invented (every event comes from the journal, logs or the owner). | always | confirmed |
| F4 | 2026-12-05 | (relayed by the coordinator, paraphrase: the close must match the body) | Endings without slogans or overclaims. The close is earned by the body: if the body says "most of the way", the close can't say the hardware was "optional". Check the last paragraph and the last heading against the results section. | always | confirmed |
| F5 | 2026-12-05 | (relayed by the coordinator, paraphrase: show reader findings even on approved wording) | A reader or checker finding is never dropped because the owner approved that wording earlier. Bring it to the owner with the finding, a recommendation and the alternative wording, and let the owner decide. | always | confirmed |
| F6 | 2026-12-05 | "글자보다는 이미지로", "표지 배경이 gemini-decision-judge/ 글이랑 색이 너무 똑같은데?", "아이디어가 너무 내가말한거에만 갇혀있는데" | Covers: a picture of the story's idea over a numeric comparison (no numbers on the cover). Never the same background color or palette as the covers of the previous 2 posts (look at them on the home page or in `img/posts/`). Candidate ideas go beyond the owner's first suggestion. | always | confirmed |
| F7 | 2026-12-03 | "산으로 가지 않게", "독자가 술술 읽으면서 주제에 맞게 내용이 들어오느냐" | Fewer side comparisons; verification lives in the companion repo. Already a rule: SKILL.md "Rules that cost a rewrite" and `style.md` "Numbers and verification". | always | confirmed |
| F8 | 2026-12-05 | "소개글도 고군분투 했다는 스토리텔링 위주로 ... torchtpu링크드인 글처럼", "처음에 훅이 있으면 좋을듯?" | The LinkedIn intro is a short story with a hook (the struggle, then the turn), like the TorchTPU post's intro (`announce.md`). | always | candidate |
| F9 | 2026-12-04, 2026-12-05 | "처음 보는 독자 3번 리뷰 거쳤어?", "다시 작성하고 나서 독자 3번 리뷰 진행해줘" | Three fresh-reader rounds on the rendered page before Gate B (or before saying a draft is done), each a new subagent, even when an earlier round already reads straight through. | always | candidate |
| F10 | 2026-12-14 | "이제 표지에는 그냥 글자없이 가는게 더 좋을 것 같아. 메시지를 잘 드러내는 이미지로만 보여주는 게 더 깔끔해" | Covers carry no words at all: no message line, caption or labels (it replaces the old "one message line" rule). The picture alone states the idea; lettering only when it is part of a drawn object and needed to recognize it. | always | confirmed |
| F11 | 2026-12-17 | "첫머리에 질문이 없을 수도 있지않나" (follow-up); "마지막 문단을 너무 허겁지겁 끝내는것 같은데... 뭔가 결론이 없이 나열만 하고 끝나는느낌?" (Decision 2 post) | The last paragraph concludes: it closes what the post set out to do, in a sentence the reader can carry away. That is the question or motive it opened with when there is one; otherwise the promise of the opening (for a showcase, what the thing adds up to or what the reader can now make; for a tutorial, what the reader can now do and where to go next). Not a replay of numbers, not a list, not only a pointer to the repo. "No slogan" (F4) is not a reason to end flat: a plain conclusion is neither. | always | confirmed |
| F12 | 2026-12-16 | "포맷이 매 번 너무 똑같은거 아닌지? 'TL;DR:' 등? 뭔가 variation이 몇 가지 존재하면 좋을 것 같은데 글 주제와 흐름 맞게 선택되도록 하고", "한 5개에서 최대 10개 정도의 템플릿이 있으면 좋겠어. 그것도 충분히 검증된 애들로 조사해서 만들어줘", "TL;DR쪽 뿐만 아니라 전체 흐름 전개에 대한 템플릿 말한거야" | The summary block (and the line before "Further reading") and the whole flow of the post are picked from established templates (flows T1-T10, summary forms S1-S10, each with its source) by the post's style and material, and don't repeat what all of the last three posts used: `structure.md` "Flow templates" and "The summary block". | always | confirmed |
| F13 | 2026-12-16 | "뭔가 더 임팩트있고 홍보하는 느낌으로 글을 써줬으면 좋겠어. 뭔가 비판적인 느낌보다는 저번 서울의 하루 글처럼", "구글 제품 홍보하는 느낌의 글이니까" | A post about something made with a new model is a showcase (`structure.md` style 9): upbeat, limits phrased as tips, verification in the repo, and every model that did a job named where it did it. | always (showcases) | confirmed |
| F14 | 2026-12-18 | "너무 숫자 나열하는 거나 단순 fact 나열은 피하라" | The body argues instead of listing numbers or facts: `style.md` "Argue, don't list". | always | confirmed |

## What the reviewers check

Give these to the fresh-eyes *reader* and *checker* (SKILL.md step 5, pass 3) along with their
usual questions, and answer each in the revision summary:

- **F1:** Is the first number in the post set up before it appears? Is any opening line standing
  alone as a hook?
- **F2:** Does the motive say what the author wanted and what they lacked, in their own situation?
- **F3:** Are the walls in the order they were hit, each with its fix? Any feeling that is
  invented or overstated?
- **F4:** Does the ending (last heading, last paragraph) claim more than the results section shows?
  Any slogan?
- **F11:** Does the last paragraph conclude, closing what the opening set up (its question or
  motive, or for a showcase or tutorial its promise) in a sentence a reader could repeat? Or does it replay numbers, list items, or only point to the repo?
- **F5:** List every finding left unfixed and why; any left only because the wording was approved
  earlier goes to the owner with a recommendation.
- **F6:** Cover: a picture, not a number comparison; background and palette differ from the
  previous 2 covers.
- **F10:** Cover: no words on it (no message line, caption or labels); does the picture alone
  give the idea?
- **F12:** Which flow (T1-T10) and summary form (S1-S10) does the post use; is the flow the one all
  of the last three posts used? Which summary form, does it fit the style and flow, and is it
  different from the form all of the last three posts used? Does the line before "Further
  reading" fit this post rather than repeat the usual repo sentence?
- **F13:** In a showcase, does any section read as a critique of the model (a twist about what
  broke, a list of failures) rather than a tip? Is each model or tool named where it did its job?
- **F14:** Which paragraphs read as a list of numbers or facts, and what point should each make in words?
