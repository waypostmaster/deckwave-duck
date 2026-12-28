# Deckwave Duck

A rubber duck for unfinished thoughts. Explain a bug, watch the eight lamps on the console respond to your voice, then write down the next thing you can actually check.

![Desk 09, a yellow enamel duck wearing a headset at a teal talkback console](web/duck.png)

## Try it

[Download the standalone duck](https://github.com/waypostmaster/deckwave-duck/releases/latest/download/Deckwave-Duck.html) or open **web/index.html** from a complete checkout. Click the bill or **Start mic**. The notebook works even if mic access is unavailable. Some browsers restrict microphones or storage in local files. For a consistent origin, run this from the project folder with Node.js 22 or later.

```sh
node server.mjs
```

Open [http://127.0.0.1:4309](http://127.0.0.1:4309). No package installation or account required. Stop the server with Ctrl+C. Set DUCK_PORT to choose another port.

### A two-minute debugging session

1. **Expect.** Tell the duck what should have happened. It helps to name a concrete input.
2. **Observe.** Describe what happened instead. Read the actual error aloud.
3. **Test.** Pick one safe test that could show your guess is wrong. Run it in your own tools.
4. **Come back.** The last lamp stays dim after a pause. Tap the lights and finish “I was about to…” before switching tasks. That single line is saved locally as you type. Clear it with **Clear desk**.

The lights respond to input volume, including background noise. They cannot tell speech from a kettle. The small lamps on the pedestal and the larger strip show the same signal. Once input falls below the threshold they step down once per second. The final lamp is a bookmark. Silence never sends anything.

## Optional local answers

If you have [Ollama](https://ollama.com/) running on this machine with a model already installed, start the companion this way instead.

```sh
node server.mjs --ollama
```

Open **Ask a model**, check the displayed model and type or paste a question. **Send question** sends that field alone as a single user message. The answer is plain text. The duck cannot run commands or act on the response. There is no automatic microphone transcription. Standalone mode offers **Copy notes** for a manual handoff.

The companion listens on loopback only. Model discovery happens when you open the panel. It checks the local model list again at send time and excludes entries marked as remote or cloud. Inspect your own installation, model configuration and logs before discussing anything sensitive. Use a trusted local model. The server requests CPU inference. No API key, model download or paid provider is bundled.

### Privacy and limits

- The page starts with the mic off. While enabled, Web Audio reads short sample buffers for volume. No audio file, transcript or audio network request is produced. Stop the mic explicitly or switch away from the page.
- The three notes and question are held in page memory. **Copy notes** deliberately writes the notes and bookmark to your system clipboard. Clear desk cannot clear other apps, a clipboard or a question already received by another process.
- The bookmark uses browser local storage for this origin. Avoid secrets on shared machines. A different port or browser can have a different bookmark.
- All logic and art are served locally. The app contains no telemetry or remote scripts. Following an external link opens another site.

## For builders

- [Portable agent skill](skill/deckwave-duck/SKILL.md) · copy the deckwave-duck folder into your agent’s skills directory or read it as a checklist.
- [Behavior specification](docs/behavior.md) · implement the method without the web app.
- [Research and pilot results](docs/study.md) · hypotheses, negative results and how to reproduce the experiment.
- [Desk 09](art/Desk09.blend) · editable Blender scene with original procedural materials. [Build and inspect the prop](art/README.md).

Run `node --test test.mjs` for the offline tests. Run `node standalone.mjs` to rebuild the single-file edition. The project has no npm dependencies. The [browser test](docs/browser-test.md) covers mic and model boundaries separately.

## Credits and license

Deckwave, with AI-assisted design, implementation and review. Tango supplied the idea for the held lamp and the interrupted rename challenge. Released under [AGPL-3.0-only](LICENSE), including the original model, render and documentation. Third-party runtimes, local language models and linked publications have their own terms.
