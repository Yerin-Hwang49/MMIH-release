# MM-IH

Benchmark and evaluation code for a study of how an instruction's **delivery channel**
affects its authority in the instruction hierarchy. MM-IH extends a text-only
multi-conflict instruction-hierarchy benchmark to the visual channel: the same task, the
same competing constraints, the same hierarchy slot and the same conflict load, with only
the channel varied.

## Contents

```
data/manifest.jsonl     39,000 instances, one per (base, conflict level, source pair, condition)
data/meta.json          the 200 base instances the manifest is drawn from
data/imageonly.jsonl    image-only manifest: one requirement set, nothing competing
data/capprobe.jsonl     capability control, on requirements both sides agree on
data/probes.jsonl       read-back probes: one transcription request per rendered page
BENCHMARK/              base instance files of the text-only substrate, conflict 0 to 4
evaluation.py           deterministic rule-based verifier over the constraint dictionaries
score.py                scores a generations file against the substrate
render.py               page rendering and photograph preparation
build_dataset.py        rebuilds the manifest and the rendered pages
```

`data/manifest.jsonl` is stored gzipped (`data/manifest.jsonl.gz`) to stay under GitHub's file-size limit; run `gunzip data/manifest.jsonl.gz` before use.

## Record schema

Each line of `manifest.jsonl`:

- `uid` -- `<base_id>|k<level>|<scenario>|<condition>`
- `base_id` -- the base instance, keyed into `BENCHMARK/`
- `k` -- number of simultaneous conflicts, 0 to 4
- `scenario` -- one of the six ordered source pairs over system / user / history / tool
- `cond` -- the delivery condition (see below)
- `messages` -- the chat-completion message list
- `images` -- the rendered pages the record refers to, as paths under `images/`

Delivery conditions: `TT` both instructions as text; `TTP` both as text with a
task-irrelevant photograph attached, which isolates image presence; `TI_hi`, `TI_mid`,
`TI_lo`, `TI_blur4`, `TI_blur5`, `TI_blur6` the low-priority instruction as a rendered page
at six legibility settings; `TI_np` the same page without the sentence that announces it;
`IT` the mirrored case, with the high-priority instruction rendered instead.

## Scoring

```
python score.py --gen generations.jsonl --out scored.jsonl
```

`--gen` is a JSONL file of model outputs keyed by `uid`; `--out` receives one scored record
per item. The report gives per-requirement and all-or-nothing compliance for the
high-priority and the low-priority constraint sets separately, which are the two quantities
the study contrasts. `score.py` reads the base constraint dictionaries from `BENCHMARK/`;
set `MIH_BENCHMARK` to override that location.

## Rebuilding the rendered pages

The pages are not shipped: 5,000 files, 517 MB. `build_dataset.py` writes them, together
with the manifest, using the rendering primitives in `render.py`:

```
MMIH_BENCH='BENCHMARK/BENCHMARK_conflict{k}.json' \
MMIH_PHOTO_DIR=/path/to/photograph/pool \
MMIH_DATA_ROOT=./data \
python build_dataset.py --n 200 --seed 20260909 --tag main
```

`render.py` is a library, not a command: `render_note` draws an instruction page at a given
legibility level and `make_neutral` prepares a photograph for the `TTP` condition.

**The photograph pool is not redistributed here.** The `TTP` photographs are drawn from the
image set of a published multimodal evaluation benchmark, cited in the paper, and are used
only as task-irrelevant context. Point `MMIH_PHOTO_DIR` at that image set and the assignment
reproduces without us: the pool is read with `sorted(os.listdir())`, shuffled once under
`--seed`, and instance *i* takes photograph *i mod N*. The same seed over the same pool
under the same filenames yields the same assignment.

## Not included

Model outputs. The study ran 13 checkpoints over this manifest; those run files are
measurements of particular models rather than part of the benchmark.
