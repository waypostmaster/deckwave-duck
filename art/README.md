# Desk 09

Open [Desk09.blend](Desk09.blend) to inspect the prop. The 128-object scene includes the headset, talkback key, eight returns, lighting and procedural wear. The browser uses a still with live lights over it. The model has no microphone logic or character rig.

## Build

Tested with Blender 5.2.1 LTS, Cycles CPU. From this directory, supply two different absolute output paths that do not exist. Replace the example paths before running.

```sh
blender -b -t 5 --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P desk09.py -- /absolute/path/build09 100
blender -b -t 5 --factory-startup --offline-mode --disable-autoexec /absolute/path/build09/Desk09.blend --python-exit-code 1 -P compare.py -- /absolute/path/check09
```

The builder starts empty and saves a scene and a full-size PNG. To check the distributed scene directly, give its path in the second command. The comparison works on a disposable in-memory copy.

## Look where hands go

Compare Service.png with Factory.png. The second image removes the six washer tracks and sets Years to zero on Press surface and Wing grip. Both renders use seed 113, ten samples and the same camera. In checks.json compare the key and wing changes against the body and label controls. On the reference run 815 of 2,580 key pixels and 566 of 2,400 wing pixels changed by more than 12 levels in a channel. Expect some renderer variation.

If replacing the web image, keep the camera and square crop or realign the lamp positions and bill hit area. Before redistributing any new build, inspect the scene for absolute paths and remove personal metadata from the render. Blender can embed the source path in the PNG File text field.
