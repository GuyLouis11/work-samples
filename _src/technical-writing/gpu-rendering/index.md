# Render a Remotion video on a cloud GPU pod

This guide takes you from no pod to a finished MP4. You start a Runpod GPU pod, copy a Remotion project to it, render the video with several processes in parallel, and download the result. Expect about 10 minutes the first time. After that a fresh pod is ready in under 2 minutes.

!!! info "About this sample"
    I built this toolkit to keep long renders off my workstation, and I wrote this guide from its scripts and from my own timed test runs on 2026-11-10. Every number marked *measured* came from a real pod. Project names and paths are generic placeholders.

## How it works

```text
Your PC (Git Bash)                          Runpod GPU pod (Ubuntu)
──────────────────                          ───────────────────────
rp.sh ── REST API ──► create / stop / delete pod
tar | ssh ──────────► /workspace/studio     (project source)
ssh ────────────────► setup_pod.sh          (Node 22, fonts, browser)
ssh ────────────────► render_parts.sh       (N Remotion processes → join)
scp ◄─────────────── out/<name>_<first>-<last>.mp4
```

One Remotion process cannot keep a pod busy. Chrome renders WebGL on a single GPU thread, so raising `--concurrency` past 4 gave no extra speed in testing. `render_parts.sh` runs several Remotion processes side by side instead, each on its own frame range, and joins the parts without re-encoding.

## Before you start

| You need | Details |
|---|---|
| A Runpod account and API key | Store the key in the Windows user environment variable `RUNPOD_API_KEY`. `rp.sh` reads it from there and never prints it. |
| An SSH key pair | `~/.ssh/id_ed25519` and `~/.ssh/id_ed25519.pub`. The public half goes into the pod's `PUBLIC_KEY` variable. |
| Git Bash | Every PC-side command below runs in Git Bash from the project folder. |
| A Remotion project | With `package.json`, `package-lock.json`, and the toolkit in `tools/pod/`. |
| FFmpeg on your PC | Only if you join parts from several pods on the PC. |

!!! warning "Pods bill by the second while they run"
    Stop or delete the pod when the render is done (step 6). A pod with no volume costs nothing once it is stopped.

## Step 1: Create a pod

1. Write the request body. The GPU list is a preference order; take whichever is in stock.

    ```bash
    PUB=$(tr -d '\r\n' < ~/.ssh/id_ed25519.pub)
    cat > /tmp/pod.json <<EOF
    {"name": "render-1",
     "imageName": "runpod/pytorch:2.4.0-py3.11-cuda12.4.1-devel-ubuntu22.04",
     "gpuTypeIds": ["NVIDIA GeForce RTX 4090", "NVIDIA GeForce RTX 5090", "NVIDIA L40S", "NVIDIA RTX A6000"],
     "gpuTypePriority": "custom", "gpuCount": 1, "cloudType": "COMMUNITY",
     "containerDiskInGb": 30, "volumeInGb": 0, "ports": ["22/tcp"],
     "env": {"PUBLIC_KEY": "$PUB", "NVIDIA_DRIVER_CAPABILITIES": "all"}}
    EOF
    ```

    `NVIDIA_DRIVER_CAPABILITIES=all` exposes the graphics driver, which headless Chrome needs for WebGL. `volumeInGb: 0` means nothing is kept, and nothing is billed, after the pod stops.

2. Create the pod:

    ```bash
    tools/pod/rp.sh POST /pods /tmp/pod.json
    ```

    The response includes the pod `id`. If it says no instances are available, change `COMMUNITY` to `SECURE` and try again.

3. Wait for the SSH address. Repeat this call every few seconds until `publicIp` and `portMappings["22"]` both have values:

    ```bash
    tools/pod/rp.sh GET /pods/<id>
    ```

4. Save the SSH command in a variable for the next steps:

    ```bash
    POD="ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o LogLevel=ERROR -i ~/.ssh/id_ed25519 -p <port> root@<ip>"
    ```

!!! tip "Several pods at once"
    `tools/pod/mkpods.sh <prefix> <count>` creates `count` pods, falls back from community to secure cloud per pod, waits for each SSH address, and writes one line per pod (`name id ip port gpu cost`) to `tools/pod/pods_new.txt`.

## Step 2: Copy the project

Send the source as a tar stream over SSH. `node_modules`, `out`, and `.git` stay behind; the pod installs its own dependencies.

```bash
tar -cf - --exclude=./node_modules --exclude=./out --exclude=./.git --exclude='./public/*' . \
  | $POD 'mkdir -p /workspace/studio && tar -xf - --no-same-owner -C /workspace/studio'
```

If the video reads files from `public/` (audio, images, timing data), drop `--exclude='./public/*'` or send that folder separately.

## Step 3: Set up the pod

```bash
$POD 'bash /workspace/studio/tools/pod/setup_pod.sh'
```

The script installs the system libraries Chrome needs, FFmpeg, fonts, Node.js 22, the project's npm packages, and Remotion's headless browser. It is safe to run again: each step checks what is already there. It ends with the GPU name and the total time.

*Measured:* 78 seconds from the create call to a pod ready to render (32 s boot, 46 s copy and setup).

## Step 4: Render

Render frames 0 to 1330 with 4 processes:

```bash
$POD 'ENTRY=src/film/Film.tsx COMP=MyFilm NAME=myfilm bash /workspace/studio/tools/pod/render_parts.sh 0 1330 4'
```

The script bundles the project once, starts 4 Remotion processes on equal frame ranges, waits for all of them, and joins the parts. The last line is a summary:

```text
RESULT procs=4 conc=2 frames=1331 (file has 1331) bundle=…s render=…s concat=…s total=81.2s s/frame=0.061 fps=16.40 gpu_util_avg=…% max=…% gpu_mem_max=…MiB -> out/myfilm_000000-001330.mp4
```

If the frame count in the file does not match the range, the script prints `ERROR: frame count mismatch` and exits with code 1.

How many processes: about one per 3 vCPUs. On a 12 vCPU pod, 4 processes with `--concurrency=2` each was the fastest setting measured. More processes did not help.

## Step 5: Download the video

```bash
scp -P <port> -i ~/.ssh/id_ed25519 root@<ip>:/workspace/studio/out/myfilm_000000-001330.mp4 ./renders/
```

*Measured:* a 58 MB film downloaded in 4 seconds.

Parts are rendered with `--muted`. Add the soundtrack once, at the end, so there are no audio gaps at the joins:

```bash
ffmpeg -i myfilm_000000-001330.mp4 -i mix.wav -c:v copy -c:a aac -b:a 320k -shortest final.mp4
```

## Step 6: Stop or delete the pod

```bash
tools/pod/rp.sh POST /pods/<id>/stop      # repeat GET /pods/<id> until desiredStatus is EXITED
tools/pod/rp.sh DELETE /pods/<id>         # a pod without a volume has nothing worth keeping
```

Treat pods as disposable. In testing, two stopped pods refused to restart because their host had no free GPU, and a fresh pod takes only 78 seconds.

## Results

Same 1,331-frame film (1080 × 1920, 30 fps), all *measured*:

| Where | How | Total time | Frames per second |
|---|---|---|---|
| Workstation (RTX 5080) | 1 process, concurrency 8 | 127 s | 10.5 |
| Workstation (RTX 5080) | 4 processes × concurrency 4 | 90 s | 14.8 |
| Pod (RTX 4090, 12 vCPU) | 1 process, concurrency 8 | 190.7 s | 7.0 |
| Pod (RTX 4090, 12 vCPU) | **4 processes × concurrency 2** | **81.2 s** | **16.4** |
| Pod (A40, 9 vCPU) | 3 processes × concurrency 2 | 120.3 s | 11.1 |

The render is limited by CPU, not GPU: the 4090 never averaged above 66% use. When you pick a pod type, compare vCPUs, not GPU models.

## Next steps

- [Command reference](cli-reference.md): every script, argument, and environment variable.
- [Troubleshooting](troubleshooting.md): errors seen on real pods and how to fix them.
- To split one long render across several pods, see [Split a render across pods](cli-reference.md#split-a-render-across-pods).
