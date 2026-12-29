# Owner feedback

What the owner said, and where the rule it became lives. Each rule is stated once, in the file a
writer reads at that step; this ledger keeps the owner's words and points there. The reviewers in
step 5, pass 3, and the pre-publish checklist use "What the reviewers check" below.

## Contents

- Turning feedback into a rule
- Ledger
- What the reviewers check

## Turning feedback into a rule

A correction from the owner becomes a rule only after it is organized; it is never pasted in.

1. **Quote the feedback, not the conversation.** "Owner's words" is the clause that states the
   direction ("숫자 나열은 피하라"), not the question or request around it ("...반영되어있지?").
   Keep it in Korean, short, as said; mark a paraphrase relayed by someone else as such.
2. **Add nothing the owner didn't say.** No thresholds, counts or examples of your own. If a
   threshold would help, propose it to the owner and mark the row `candidate`.
3. **Merge before adding.** Search SKILL.md and every file in `references/` for rules on the same
   idea. Put the rule in the one place a writer reads it at that step, fold the scattered pieces
   into it, and make the others point there. The ledger row names that place; it doesn't restate
   the rule.
4. **Add a check** to "What the reviewers check" when a reader of the draft can test it.
5. **Show the owner the result** (the row, the section and what it replaced) before the PR is
   merged.

Keeping the ledger:

- **Scope:** `always` (every post), `always (showcases)`, or `this post` (the post named in the
  row; promoted to `always` when the owner says so or it recurs).
- **Status:** `confirmed` (the owner said it as a general direction or approved it as a rule),
  `candidate` (inferred from one correction; ask the owner before treating it as a rule; its
  proposed wording stays in the row until then), or `retired` (the owner reversed it: add the
  date, don't delete the row).
- A new correction that matches an existing rule adds its date to that row, not a new row.

## Ledger

| # | Date | Owner's words | Lives in | Scope | Status |
|---|---|---|---|---|---|
| F1 | 2026-12-05 | "이것만 덩그러니 있는거 이상한데?" (a one-line hook on the agentic RL post) | `structure.md` "Opening": the hook | always | confirmed |
| F2 | 2026-12-05 | "나도 블로그보고 reproduce 해보고 싶었는데 자원이 없더라", "나에겐 colab pro 정도밖에 없었다" | `structure.md` "Opening": the motive | always | confirmed |
| F3 | 2026-12-05 | "사람냄새나게 고군분투한 스토리를 기반으로 ... 어떻게 문제를 해결해 나가는지", "고군분투 했는지 스토리텔링이 빈약한거같아" | `structure.md` "What every post does": the struggle | always | confirmed |
| F4 | 2026-12-05 | (relayed, paraphrase: the close must match the body) | `structure.md` "Ending" | always | confirmed |
| F5 | 2026-12-05 | (relayed, paraphrase: show reader findings even on approved wording) | SKILL.md step 5, pass 3 | always | confirmed |
| F6 | 2026-12-05 | "글자보다는 이미지로", "표지 배경이 gemini-decision-judge/ 글이랑 색이 너무 똑같은데?", "아이디어가 너무 내가말한거에만 갇혀있는데" | `site.md` "Cover image": the idea, the candidates | always | confirmed |
| F7 | 2026-12-03 | "산으로 가지 않게", "독자가 술술 읽으면서 주제에 맞게 내용이 들어오느냐" | `style.md` "Voice" and "Numbers and verification" | always | confirmed |
| F8 | 2026-12-05, 2026-12-18 | "소개글도 고군분투 했다는 스토리텔링 위주로 ... torchtpu링크드인 글처럼", "처음에 훅이 있으면 좋을듯?" | `announce.md` "LinkedIn post": the hook, the struggle as a story | always | confirmed |
| F9 | 2026-12-04, 2026-12-05, 2026-12-18 | "처음 보는 독자 3번 리뷰 거쳤어?", "다시 작성하고 나서 독자 3번 리뷰 진행해줘" | SKILL.md step 5, pass 3: three reader rounds | always | confirmed |
| F10 | 2026-12-14 | "이제 표지에는 그냥 글자없이 가는게 더 좋을 것 같아. 메시지를 잘 드러내는 이미지로만 보여주는 게 더 깔끔해" | `site.md` "Cover image": no words | always | confirmed |
| F11 | 2026-12-17 | "첫머리에 질문이 없을 수도 있지않나"; "마지막 문단을 너무 허겁지겁 끝내는것 같은데... 뭔가 결론이 없이 나열만 하고 끝나는느낌?" (Decision 2 post) | `structure.md` "Ending": the last paragraph | always | confirmed |
| F12 | 2026-12-16 | "포맷이 매 번 너무 똑같은거 아닌지? 'TL;DR:' 등? 뭔가 variation이 몇 가지 존재하면 좋을 것 같은데 글 주제와 흐름 맞게 선택되도록 하고", "한 5개에서 최대 10개 정도의 템플릿이 있으면 좋겠어. 그것도 충분히 검증된 애들로 조사해서 만들어줘", "TL;DR쪽 뿐만 아니라 전체 흐름 전개에 대한 템플릿 말한거야" | `structure.md` "Flow templates" and "The summary block" | always | confirmed |
| F13 | 2026-12-16 | "뭔가 더 임팩트있고 홍보하는 느낌으로 글을 써줬으면 좋겠어. 뭔가 비판적인 느낌보다는 저번 서울의 하루 글처럼", "구글 제품 홍보하는 느낌의 글이니까" | `structure.md` style 9, Showcase | always (showcases) | confirmed |
| F14 | 2026-12-18, 2026-12-27 | "너무 숫자 나열하는 거나 단순 fact 나열은 피하라"; "너무 숫자가 많아서 ... 인사이트나 하네스 동작 차이 설명 위주로" (harness post); the criteria in `style.md` approved by the owner 2026-12-18 ("다 추천대로 반영하고 병합해줘") | `style.md` "Argue, don't list" | always | confirmed |
| F15 | 2026-12-27, 2026-12-28 | "그림에는 제목넣지마 AI같아보여", "Source 표시는 하지 않아도 될듯"; "general하게 좋을 수 있도록" | `style.md` "Figures"; SKILL.md step 4 | always | confirmed |
| F16 | 2026-12-27, 2026-12-28, 2026-12-29 | "너무 짜치는 관점이야. LLM 연구자로서 바라보는 ... 어떻게하면 좋겠다 이런느낌"; "general하게 좋을 수 있도록"; "for harness builder 같이 훈수두는건 빼는거 어때" | `style.md` "Voice" | always | confirmed |
| F17 | 2026-12-27, 2026-12-28 | "Hard tasks 이렇게 표현하는것도 웃기지 않나 easy가 없어졌는데?"; "general하게 좋을 수 있도록" | `structure.md` "Headings" | always | confirmed |
| F18 | 2026-12-27, 2026-12-28 | "Short version을 굳이 넣을 필요있나"; "general하게 좋을 수 있도록" | `structure.md` "The summary block" | always | confirmed |
| F19 | 2026-12-27, 2026-12-28 | "버전은 괄호 치는건 어때"; "general하게 좋을 수 있도록" | `style.md` "Numbers and verification" | always | confirmed |

## What the reviewers check

Give these to the fresh-eyes *reader* and *checker* (SKILL.md step 5, pass 3) with their usual
questions, and answer each in the revision summary:

- **F1:** Is the first number in the post set up before it appears? Is any opening line standing
  alone as a hook?
- **F2:** Does the motive say what the author wanted and what they lacked, in their own situation?
- **F3:** Are the walls in the order they were hit, each with its fix? Any feeling that is
  invented or overstated?
- **F4:** Does the ending (last heading, last paragraph) claim more than the results section
  shows? Any slogan?
- **F5:** List every finding left unfixed and why; any left only because the wording was approved
  earlier goes to the owner with a recommendation.
- **F6:** Cover: a picture, not a number comparison; background and palette differ from the
  previous 2 covers.
- **F10:** Cover: no words on it (no message line, caption or labels); does the picture alone
  give the idea?
- **F11:** Does the last paragraph conclude, closing what the opening set up (its question or
  motive, or for a showcase or tutorial its promise) in a sentence a reader could repeat? Or does
  it replay numbers, list items, or only point to the repo?
- **F12:** Which flow (T1-T10) and summary form (S1-S10) does the post use? Is the flow the one
  all of the last three posts used? Does the summary form fit the style and flow, and differ from
  the form all of the last three posts used? Does the line before "Further reading" fit this post
  rather than repeat the usual repo sentence?
- **F13:** In a showcase, does any section read as a critique of the model (a twist about what
  broke, a list of failures) rather than a tip? Is each model or tool named where it did its job?
- **F14:** Which paragraphs read as a list of numbers or facts, and what point should each make in
  words?
- **F15:** Does any figure carry a title, subtitle or Source line? Is each figure's point stated in
  the sentence before it? Which mark, line or number on a chart did you have to guess?
- **F16:** In the commentary, does the author speak as a researcher of the field (what the finding
  means for how the method or system works, and what it leaves open), or about their own tooling
  habits? Is any passage advice addressed to a group of readers ("For X builders", "you should")?
- **F17-F19:** Does any heading rely on a pair that is gone? Does the summary block say anything the
  opening and headings don't? Is each tool's version in parentheses at first mention?
