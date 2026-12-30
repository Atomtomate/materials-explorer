# Outline for the people and animals notes

[Guide](README.md) · [Agent guide](AGENT-GUIDE.md) · [Study page](index.html)

This is a proposal. It says what each document is for, what is written and what still waits for a decision or a render. Delete it when the set is complete.

## One subject, three readers

| Reader | Document | State |
| --- | --- | --- |
| A person who needs a figure in a scene | [README.md](README.md) and [the page](index.html). Size in the picture, model, finishing steps, visual check, known limits. | Written. To be reordered into that path. |
| A language model doing the work | [AGENT-GUIDE.md](AGENT-GUIDE.md). Decisions in order, exact names, code, checks and what to report. | Written. Its code was run as printed. |
| Anyone asking why | `INVESTIGATION.md`. What was tried, what it showed and what was rejected. | Not started. The sections are proposed below. |

[People](PEOPLE.md), [Animals](ANIMALS.md) and [Skin, hair, fur and eyes](FINISH.md) stay as reference. Trials and rejected tools move from them into the investigation, so each fact has one home.

## Proposed investigation

Each entry gives the question, what was held fixed, the picture or number, the decision and what would change it.

1. **Why the people look artificial.** Faults by distance, each marked on a picture: stance, hands, cloth without folds, face, hair outline.
2. **Choosing a body.** Size in the picture against result, with the range from 10% to 40% filled in.
3. **Clothes.** The skirt, the first check that missed render-time smoothing, the jagged collar and the notched hem.
4. **Hair.** Mesh against strands, the hair pack, and strands that still come through a hat.
5. **Skin.** The 200-times error in depth, the corrected value and why it made almost no visible difference.
6. **Eyes.** The invisible shell, trapped light and the black iris.
7. **Animals.** Rat, fish, fox, and scans that were only read about.
8. **Rejected tools and models**, with the reason: licence, quality or not opened.

Several earlier trials left a note but no picture. The record will mark those as “noted, picture not kept”.

## Renders needed

| Question | Render |
| --- | --- |
| Where does MPFB stop working? | The same figure and light with the head at 15%, 25% and 35% of the picture height |
| Which fault matters most? | One figure at 9% with a single change each time: pose, cloth folds, skin, light |
| Does the hat hold the hair? | The portrait after a repair to `tuck` in [`groom.py`](bench/groom.py) |
| Does the noise filter erase the pores? | The portrait with and without it, at a higher sample count |
