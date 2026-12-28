# The Star Glass room builders

The [first model](../README.md#rebuild-the-first-model) supplies the comparison frames. Mood displays [Atelier](../README.md#rebuild-the-expressive-room) when installed. Its [object table](../inventory/staged/README.md) follows the packed room.

## Resume an Atelier series

Keep the same backend and thread count for proofs, bake, resume and pack within a profile. [prints.cjs](prints.cjs) accepts `--threads` from 1 to 8 and defaults to 6. If a bake used `--threads 4`, pack it from Studio with `node scenes/trial/prints.cjs pack NAME --threads 4`. If the thread counts differ, use the value reported by the command or check `plan.threads` in `prints/NAME/final/0615-off.json` under the stage cache. Pack uses the final profile.

## Trace a change

[atelier.py](atelier.py) makes these substitutions during assembly and lighting. The lamp and atlas come from the studies copied at freeze time.

| First model | Atelier |
| --- | --- |
| `instrument.tape`, `instrument.mount` | `almanac.tape`, `binary.mount` |
| `reading.optics` | `lens.optics` |
| `room.plant`, `room.alcove` | `nook.ivy`, `nook.alcove` |
| `room.chair` | Calls the original chair builder, then replaces its throw with `nook.shawl` |
| `sky.strip` | `air.strip` during lighting |

The opening notes in `lighting.py` and `reading.py` describe the first model, where only the lights and sky respond to the hour. In Atelier, `direct()` calls `tune()` to adjust the rig and [pigment.paint](pigment.py) to vary surface colour with daylight and haze. The geometry stays fixed.

[stage.cjs](stage.cjs) records all eight Atelier Python files at freeze time. On reuse it compares the common [room fingerprint](render.cjs) and the current `atelier.py`, `stage.py`, `pigment.py` and `air.py` hashes. It reads `almanac.py`, `binary.py`, `nook.py` and `lens.py` but skips comparing their hashes because the geometry is already in `Room.blend`. Freeze under a new name to include changes to those builders.
