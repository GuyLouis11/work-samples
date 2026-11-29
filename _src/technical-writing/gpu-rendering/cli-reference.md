# Command reference

Every script in `tools/pod/`, what it runs on, and the options it reads. Defaults are the values in the scripts.

| Script | Runs on | Purpose |
|---|---|---|
| [`rp.sh`](#rpsh) | PC | Calls the Runpod REST API with your key. |
| [`mkpods.sh`](#mkpodssh) | PC | Creates several pods and records their SSH addresses. |
| [`setup_pod.sh`](#setup_podsh) | Pod | Installs everything a render needs. Safe to re-run. |
| [`render_parts.sh`](#render_partssh) | Pod | Renders a frame range with N processes and joins the parts. |
| [`join_parts.sh`](#join_partssh) | Pod or PC | Joins video parts without re-encoding and checks the result. |
| [`rr.sh`](#rrsh) | PC | Runs one `remotion still` or `remotion render` on a pod and copies the file back. |
| [`bench.sh`](#benchsh) | Pod | Times one render and samples GPU use. |
| `pod.config.ts` | Pod | Remotion config for pods, passed with `--config`. |

## rp.sh

```text
rp.sh METHOD PATH [BODY_FILE]
```

| Argument | Description |
|---|---|
| `METHOD` | HTTP method: `GET`, `POST`, or `DELETE`. |
| `PATH` | API path, for example `/pods` or `/pods/<id>/stop`. |
| `BODY_FILE` | Optional. A JSON file sent as the request body. |

The key comes from the Windows user environment variable `RUNPOD_API_KEY`. It is passed to `curl` through standard input, so it never appears in the process list or the output. The response body is printed, followed by a line `HTTP <status>`.

```bash
tools/pod/rp.sh GET /pods                  # list pods
tools/pod/rp.sh POST /pods /tmp/pod.json   # create a pod
tools/pod/rp.sh DELETE /pods/<id>          # delete a pod
```

## mkpods.sh

```text
mkpods.sh <name-prefix> <count>
```

Creates `count` pods named `<name-prefix>-1`, `<name-prefix>-2`, and so on. For each pod it tries community cloud first, then secure cloud. It then polls each pod until it has a public IP and an SSH port (up to 40 tries, 6 seconds apart).

**Output:** `tools/pod/pods_new.txt`, one line per pod:

```text
<name> <id> <ip> <ssh-port> <gpu-type> <cost-per-hour>
```

`mkpods.sh` does not run the setup. Copy the project and run `setup_pod.sh` on each pod. To use the pods with `rr.sh`, copy the lines into `tools/pod/pods.txt`.

## setup_pod.sh

```text
bash /workspace/studio/tools/pod/setup_pod.sh
```

Expects the project in `/workspace/studio`. Each step checks its own state first, so a second run only redoes what is missing.

| Step | What it does | Lives on |
|---|---|---|
| System packages | Chrome's libraries, Vulkan and EGL, FFmpeg, fontconfig. Skipped when all are present. | Container disk (lost on restart) |
| Fonts | Installs every `.ttf` and `.otf` in `/workspace/fonts`. If no real Arial Black is installed, maps the family to Archivo Black. | Container disk |
| Node.js 22 | Downloads the latest 22.x to `/workspace/node` and writes `/workspace/env.sh`. | `/workspace` |
| npm packages | `npm ci`, falling back to `npm install`. Skipped while `package-lock.json` is unchanged. | `/workspace` |
| Browser | `npx remotion browser ensure` | `/workspace` |

| Variable | Default | Description |
|---|---|---|
| `NODE_VERSION` | latest 22.x | Exact Node.js version, for example `v22.11.0`. |

## render_parts.sh

```text
render_parts.sh <first-frame> <last-frame> <processes> [extra Remotion flags]
```

Bundles the project once, splits the frame range into equal parts, renders each part in its own Remotion process, then calls `join_parts.sh`. Extra flags go to every `remotion render` call.

| Variable | Default | Description |
|---|---|---|
| `ENTRY` | project default | Remotion entry file, for example `src/film/Film.tsx`. |
| `COMP` | project default | Composition ID. |
| `NAME` | value of `COMP` | Name used for the output file and the parts folder. |
| `CONC` | `2` | `--concurrency` for each process. |
| `GL` | `vulkan` | `--gl` renderer. |
| `CHROME_MODE` | `chrome-for-testing` | `--chrome-mode`. |
| `CRF` | `14` | H.264 quality. Lower is better and larger. |
| `COLOR` | `bt709` | `--color-space`. Keep `bt709` if parts from different machines will be joined. |

**Output:** `out/<NAME>_<first>-<last>.mp4`, frame numbers zero-padded to 6 digits. Parts and logs stay in `out/parts/<NAME>/`.

**Exit codes:** `0` success. `1` if the bundle fails, any part fails (the last lines of each part log are printed), or the joined file has the wrong frame count.

### Split a render across pods

Give each pod a contiguous range. For `F` frames on `N` pods, pod `i` (counting from 0) renders frames `F*i/N` to `F*(i+1)/N - 1`. Example: 9,900 frames on 3 pods.

```bash
$POD1 'NAME=film bash /workspace/studio/tools/pod/render_parts.sh 0    3299 4' &
$POD2 'NAME=film bash /workspace/studio/tools/pod/render_parts.sh 3300 6599 4' &
$POD3 'NAME=film bash /workspace/studio/tools/pod/render_parts.sh 6600 9899 4' &
wait
# download the three files into one folder, then:
bash tools/pod/join_parts.sh film.mp4 parts/film_*.mp4
```

Zero-padded names sort in frame order, so the glob is already in the right order.

## join_parts.sh

```text
join_parts.sh <out.mp4> <part1.mp4> [<part2.mp4> ...]
```

Joins parts that share codec, size, frame rate, and flags, with FFmpeg's concat demuxer and `-c copy`. Nothing is re-encoded, so there is no quality loss at the joins. Needs `ffmpeg` and `ffprobe` on `PATH`; works in Git Bash on Windows.

Each part gets an exact `duration` line computed from its frame count. Without it, FFmpeg rounds each part's length to 1 ms, and a part whose length is not a whole number of milliseconds shifts the next part by a fraction of a frame.

**Output line:**

```text
joined 4 parts -> film.mp4 : 1331 frames (expected 1331), distinct frame steps: 1 (1 = perfectly even)
```

**Exit codes:** `0` success. `1` if a part cannot be read or the frame count does not match.

## rr.sh

```text
rr.sh still|render <entry> <composition> <output-path> [Remotion flags]
```

A drop-in for `npx remotion still` and `npx remotion render`: same arguments, but the work runs on a pod. Use it for previews and single renders while you edit.

1. Picks a pod from `tools/pod/pods.txt`. The choice is a hash of the composition ID plus the current minute, which spreads parallel callers across pods.
2. Sends `src/`, the pod config, and the timing data files the video reads, over SSH.
3. Runs the Remotion command on the pod in a job folder of its own.
4. Copies the output to `<output-path>` on your PC, then deletes the job folder.

```bash
bash tools/pod/rr.sh still  src/film/Film.tsx MyFilm previews/f120.png --frame=120 --scale=0.5
bash tools/pod/rr.sh render src/film/Film.tsx MyFilm previews/draft.mp4 --crf=18 --scale=0.5 --frames=0-299
```

Your `--gl` and `--concurrency` flags are ignored: the pod always uses `--concurrency=2` and the renderer below.

| Variable | Default | Description |
|---|---|---|
| `RRGL` | `--gl=vulkan --chrome-mode=chrome-for-testing` | Renderer flags used on the pod. |

| Exit code | Meaning |
|---|---|
| `0` | The file was copied back. Prints `rr.sh: <path> (rendered on <pod>)`. |
| `2` | `pods.txt` is empty. |
| `3` | Copying the source to the pod failed. |
| `4` | The render failed or the file could not be copied back. |

## bench.sh

```text
bench.sh <label> <first-last> <Remotion flags>
```

Times one plain render and samples `nvidia-smi` once a second. Always pass `--concurrency`; it cannot exceed the cores Remotion sees on the pod.

```bash
bash tools/pod/bench.sh vulkan-c4 0-299 --gl=vulkan --chrome-mode=chrome-for-testing --concurrency=4
```

**Output line:** `RESULT <label> rc=<exit code> frames=<n> wall=<s> s/frame=<s> fps=<n> gpu_util_avg=<%> gpu_util_max=<%> gpu_mem_start=<MiB> gpu_mem_max=<MiB>`. Files go to `out/bench/`.
