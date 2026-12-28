# Browser checks

Use disposable notes, a fresh browser profile and a clean download. Start with model access off. For the companion, run `node server.mjs` from the repository root and use the printed loopback URL. For the standalone check, open the HTML file offline.

1. Check widths of 320, 390, 840 and 1366 CSS pixels. Look for clipped controls, horizontal overflow and misaligned lights. Use Tab and Enter on the controls.
2. Decline the mic prompt. The notes should remain usable. Type something different on each step, switch steps and check that each keeps its own text.
3. With capture allowed, click the bill. Make a sound, pause, then make another. The lower strip and desk lamps should follow the same rise and decay. Check for one dim lamp after silence, zero activity on the live meter and immediate recovery on sound. Switch tabs and confirm capture stops. Return and restart explicitly.
4. Open the network inspector. While talking or writing, no audio or notes should leave the page. Click the lamps, set a bookmark and reload. Only the bookmark should be restored where local storage is available. Clear the desk and reload again.
5. Open the model panel. In standalone mode there is no model selector. On the default companion the model list is disabled. To test the opt-in path, restart with `node server.mjs --ollama` and use an installed local model. Enter a synthetic note and a different synthetic question. Opening the panel can fetch the model list. There should be no POST until Send question. Check that the one POST body contains exactly the model name and the question. Clear and confirm the answer disappears.

## Repeatable input

In an isolated Chromium test profile use `--use-fake-device-for-media-stream`, `--use-fake-ui-for-media-stream` and `--use-file-for-fake-audio-capture=/absolute/path/test.wav`. Keep these flags out of your regular browser. Use an 18-second, 48 kHz mono PCM16 file with five seconds of a steady tone at about 60 percent peak followed by silence. Expect six or more lit lamps during the tone and a single held lamp before the file loops. Test denial separately without auto-approval.

The release check used synthetic input in Chrome and a local model for one typed question. Real microphone gain, browser privacy settings and background noise vary. The [capture API](https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getUserMedia) requires a secure context. The [analyser](https://developer.mozilla.org/en-US/docs/Web/API/AnalyserNode/getFloatTimeDomainData) supplies volume samples. The companion uses [Ollama chat](https://docs.ollama.com/api/chat).
