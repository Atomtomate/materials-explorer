# Outline for the people and animals notes

[Guide](README.md) · [Agent guide](AGENT-GUIDE.md) · [Study page](index.html)

This is a proposal. It says what each document is for, what is written and what still waits for a decision or a render. Delete it when the set is complete.

## One subject, three readers

| Reader | Document | State |
| --- | --- | --- |
| A person who needs a figure in a scene | [README.md](README.md) and [the page](index.html). Size in the picture, model, finishing steps, visual check, known limits. | Written. To be reordered into that path. |
| A language model doing the work | [AGENT-GUIDE.md](AGENT-GUIDE.md). Decisions in order, exact names, code, checks and what to report. | Rewritten. A general method comes first, then the newer recipe. Its pictures are still to come. |
| Anyone asking why | [INVESTIGATION.md](INVESTIGATION.md). What was tried, what it showed and what was rejected. | First version written. Sections 2, 3 and 7 wait for pictures. |

[People](PEOPLE.md), [Animals](ANIMALS.md) and [Skin, hair, fur and eyes](FINISH.md) stay as reference. Trials and rejected tools move from them into the investigation, so each fact has one home.

## Next change to the guides

The first question becomes what the scene needs. Size in the picture comes second. This waits for the pictures of Einar.

| Need | Proposed source |
| --- | --- |
| A film character who can be posed | Einar |
| Any age, build, costume or pose | MPFB, as a stand-in |

Scans of real people serve only as [a private reference](INVESTIGATION.md#7--would-a-finished-person-work-better) and are not offered as a source.

After that, the trials still described in [People](PEOPLE.md), [Animals](ANIMALS.md) and [Skin, hair, fur and eyes](FINISH.md) shrink to a link to the investigation.

## Renders needed

| Question | Render |
| --- | --- |
| Where does MPFB stop working? | The same figure and light with the head at 15%, 25% and 35% of the picture height |
| Which fault matters most? | One figure at 9% with a single change each time: pose, cloth folds, skin, light |
| Does the hat hold the hair? | The portrait after a repair to `tuck` in [`groom.py`](bench/groom.py) |
| Does the noise filter erase the pores? | The portrait with and without it, at a higher sample count |
