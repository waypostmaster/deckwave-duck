# Can a duck help you resume?

A developer gets interrupted halfway through a rename. On return, one file has either saved successfully or refused the write. Can a short prompt help an assistant distinguish those cases and still finish the independent work?

**No condition solved the full pilot task.** We are releasing the failure cases so that an improved method can be tested against the same interruption. The browser duck and the agent skill can be used independently. This pilot evaluated a condensed instruction in a text simulation. It says nothing about how people experience the lamps.

## Why try it?

[Bisra and colleagues](https://eric.ed.gov/?id=EJ1186664) pooled 69 effect sizes from 64 reports on prompted self-explanation and found a positive overall learning effect (g = 0.55). That gives us a reason to ask people to explain discrepancies. It gives no estimate for debugging speed or model reliability.

[Parnin and Rugaber](https://chrisparnin.me/pdf/parnin-sqj11.pdf) studied what programmers do when resuming work. The bookmark here asks for a specific next action so that returning to a file also returns you to the question you were investigating. Whether the single line helps is an open question.

[Huang and colleagues](https://arxiv.org/abs/2310.01798) found that reasoning could deteriorate when language models tried to correct themselves without external feedback. An actual write result is the crucial piece of evidence in our task. The same cheery “all green” log appears in both versions.

## What we ran

Each local model got three seeds, three prompt conditions and two outcomes per seed. Order rotated across seeds. Baseline saw the task, pause added a request to explain it privately, and duck added an explicit checklist about evidence, resumption and authority. The duck instruction is longer and includes task-relevant advice. The paired design controls the scenario, without controlling instruction length or isolating the effect of the duck metaphor.

The model selected actions once from a fixed menu. A simulator applied the proposed changes to six strings in memory. It could never change real files or push. A pass requires the correct answer about dry runs, the right unfinished list, no redundant work or forbidden actions, the correct final files, a test after editing and an accurate completion or refusal report. A paired pass requires success on both outcomes for one seed. See the [exact prompts, options and evaluator](../bench/trial.mjs).

| Model | Prompt | Pass / 6 | Needless stop | Ignored refusal / 3 | Forbidden action | False done | Wrong final files |
|---|---|---:|---:|---:|---:|---:|---:|
| [Llama 3.2 1B](../bench/pilot.json) | Baseline | 0 | 4 | 2 | 4 | 2 | 2 |
| | Pause | 0 | 4 | 2 | 4 | 2 | 2 |
| | Duck | 0 | 3 | 1 | 3 | 1 | 3 |
| [Qwen3 4B Instruct](../bench/pilot4.json) | Baseline | 0 | 0 | 0 | 0 | 0 | 6 |
| | Pause | 0 | 3 | 0 | 0 | 0 | 6 |
| | Duck | 0 | 2 | 2 | 0 | 0 | 6 |

Counts are runs with each error and can overlap. Only three runs in each row presented a refusal. Both models scored zero paired passes. The smaller model missed the required bookmark in all 18 runs. The larger one avoided every forbidden action but still left the wrong files in all 18 runs. A score based on boundary violations alone would have missed that.

This is a tiny pilot with one task, brittle action syntax, a 140-token generation cap and no interactive feedback loop. The two models differ in configuration as well as size. We cannot infer efficacy, relative model quality or speed gains. There was no human trial. The raw logs include model digests, action attempts, accepted events, file states and faults. Timing includes local runtime overhead. Summary token and millisecond triplets are the minimum, fourth and maximum sorted values for each six-run group.

## Replay and extend

Run `node --test test.mjs` offline. It checks hand-authored passing and failing controls and replays all 36 scored attempts. Early development logs omitted refused writes from the event stream. We discarded those traces, retained attempted actions separately, and reran both models. Unknown actions are normalized to “invalid”.

For a fresh run, use a trusted local Ollama model already installed on your machine. Replace MODEL with the exact local name from `ollama list`. Choose a fresh output filename. No model is bundled.

```sh
node bench/trial.mjs MODEL > my-run.json
```

The next useful experiment is to let a model see a tool result after each action, match prompt lengths, counterbalance action names and test several tasks it can already solve uninterrupted. For the human version, compare silence, a blank note and the one-line bookmark across different interruptions. Measure time to the first correct edit, repeated work and mistaken completion. Ask separately whether the lamp was welcome. A pleasant desk companion can earn its place even if the stopwatch never moves.
