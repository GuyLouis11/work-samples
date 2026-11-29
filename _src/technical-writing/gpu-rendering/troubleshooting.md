# Troubleshooting

Problems I hit while building and running the pod toolkit, with the cause and the fix for each. Use the symptom headings to find yours.

## Setup

### `npm ci` fails with "Missing: @emnapi/core from lock file"

**Cause:** the lock file was written by npm on Windows. It leaves out optional packages that only Linux needs.

**Fix:** none needed if you use `setup_pod.sh`. It falls back to `npm install`, which adds only the missing packages and keeps every locked version. If you install by hand, run `npm install --no-audit --no-fund` after the failed `npm ci`.

### Every Remotion command stops with "Maximum for --concurrency is 7"

**Cause:** the project's `remotion.config.ts` sets concurrency to 8. On a pod whose CPU quota gives Remotion fewer cores, every command refuses to start, even `bundle`.

**Fix:** pass `--config=tools/pod/pod.config.ts` (it sets no concurrency) and give `--concurrency` on the command line. The toolkit scripts already do both.

!!! warning "Don't size concurrency with `nproc`"
    On a pod, `nproc` reports the host's cores (96 in testing), not your pod's quota. Use the vCPU count from the pod's details instead.

### Packages or fonts are gone after a stop and start

**Cause:** only `/workspace` survives a restart, and only when the pod has a volume. System packages and fonts live on the container disk, which is wiped.

**Fix:** run `setup_pod.sh` again. Node.js, `node_modules`, and the browser are on `/workspace`, so the re-run takes 20 to 40 seconds.

### A stopped pod will not start: "not enough free GPUs on the host machine"

**Cause:** a stopped pod keeps its place on one physical host. If that host's GPUs are rented by someone else, the pod cannot start. In testing this happened 2 minutes after a stop.

**Fix:** delete it and create a new pod. Setup takes about 78 seconds, so a fresh pod is the dependable route. Keep anything you need on your PC, not on the pod.

## Rendering

### "WebGL context could not be created"

**Cause:** the renderer cannot reach the GPU. In testing, `--gl=egl` and `--gl=angle` both failed this way on a pod.

**Fix:** use `--gl=vulkan --chrome-mode=chrome-for-testing` (the toolkit default) or `--gl=angle-egl`. Also check that the pod was created with `NVIDIA_DRIVER_CAPABILITIES=all`.

### Pale rectangles appear behind cut-out sprites, from the second frame on

**Cause:** with `--gl=angle-egl`, sprites drawn with `alphaTest` write their full rectangle into the depth buffer, and depth of field shows the edges. The first frame is correct, so a single still looks fine. Only clips show it.

**Fix:** render with `--gl=vulkan --chrome-mode=chrome-for-testing`. Set `GL` and `CHROME_MODE` for `render_parts.sh`, or `RRGL` for `rr.sh`, only if you know your scene has no such sprites.

### `npx remotion gpu` says "WebGL: Disabled", but the render is fast

**Cause:** the report and the render use the GPU differently. With the default headless browser, `npx remotion gpu` cannot run on Linux at all, and with `--gl=vulkan` it reports "Disabled" even though the render uses the GPU.

**Fix:** trust `nvidia-smi`. During a GPU render, it shows several GB of video memory in use. A software render shows 0 MiB and was 23 times slower in testing.

### Raising `--concurrency` does not make the render faster

**Cause:** one Remotion process drives one Chrome, and Chrome's GPU work runs on one thread. Concurrency 4, 8, 12, and 16 all gave the same speed. At 96, video memory filled up and the render failed.

**Fix:** run more processes instead. `render_parts.sh 0 <last> 4` with `CONC=2` was the fastest setting on a 12 vCPU pod. Plan for about one process per 3 vCPUs.

### Captions look heavier or sit a few pixels higher than on the PC

**Cause:** Linux has no Arial Black. The setup maps it to Archivo Black, which has the same widths but different letter shapes. Measured: same width and position within about 5 px, letters 5 to 10 px higher.

**Fix:** for identical captions, put a licensed `ariblk.ttf` in `/workspace/fonts/` and run `setup_pod.sh`. A real Arial Black always wins over the substitute.

!!! note "Why the setup replaces the family name"
    A fontconfig `<alias>` rule is not enough. Chrome ignores fallbacks that are not metric-compatible and drops to the next CSS family, so the setup assigns the family name outright.

## Joining parts

### Colors jump at the join between a pod part and a PC part

**Cause:** Remotion feeds FFmpeg raw frames on Linux and JPEG frames on Windows. With the default color space, Linux parts are tagged limited-range `yuv420p` and Windows parts full-range `yuvj420p`. `-c copy` keeps both tags, so the picture shifts at the join.

**Fix:** render every part with `--color-space=bt709`. `render_parts.sh` does this by default.

### One join is off by a fraction of a frame

**Cause:** FFmpeg's concat demuxer uses each container's duration, rounded to 1 ms. Measured: one step of 3,030 ticks instead of 3,000 at the 90 kHz timebase.

**Fix:** use `join_parts.sh`. It writes an exact duration for each part and reports `distinct frame steps: 1` when timing is even across the whole file.

### Audio clicks or gaps at the joins

**Cause:** AAC audio cannot be joined without gaps.

**Fix:** render parts with `--muted` (the script default) and add the full soundtrack once, after the join:

```bash
ffmpeg -i video.mp4 -i mix.wav -c:v copy -c:a aac -b:a 320k -shortest final.mp4
```

## Still stuck?

1. Read the part logs in `out/parts/<NAME>/`. `render_parts.sh` prints their last lines when a part fails.
2. Time a short range on the same pod with `bench.sh` and watch `gpu_util_avg`. A value of 0% means a software render.
3. Compare one frame from the pod and the PC with `remotion still` at the same frame number.
