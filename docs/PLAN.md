# Reelities — Implementation Plan

Goal: record a short video → reconstruct it as a Gaussian Splat → view/walk through it in VR on Meta Quest 3.

## Decisions made

- Headset: **Meta Quest 3**
- Reconstruction: **World Labs World API** (Marble) for the prototype. Verified to have a
  public, self-serve, documented endpoint that takes a video and returns a Gaussian-Splat
  world: `POST https://api.worldlabs.ai/marble/v1/worlds:generate` with
  `world_prompt.type: "video"` (docs: https://docs.worldlabs.ai/api). Luma AI's public API
  (docs.lumalabs.ai) is for Dream Machine *video generation*, not video-to-3D reconstruction —
  their video-to-splat "Interactive Scenes" capability isn't exposed as a documented
  self-serve API, so it's not a good fit for a fast prototype. Self-hosted COLMAP +
  gsplat/Nerfstudio remains a later option if API costs/control become an issue — the Quest
  viewer doesn't care which pipeline produced the splat file, only that it's a standard
  `.ply`/`.splat` Gaussian Splat.
- Engine: **Unity 2022 LTS** + Meta XR SDK + OpenXR
- Splat renderer: [aras-p/UnityGaussianSplatting](https://github.com/aras-p/UnityGaussianSplatting)
  (open source, actively maintained, has a path for mobile/standalone XR)

## Phase 0 — Environment setup (manual, GUI installers — can't be automated headlessly)

1. Install **Unity Hub**: https://unity.com/download
2. In Unity Hub, install **Unity 2022 LTS** (latest patch) with these modules:
   - Android Build Support (required for Quest, which runs Android-based runtime)
   - Android SDK & NDK Tools (usually bundled with Android Build Support)
   - OpenJDK (bundled)
3. Create a new Unity project (3D, URP template) inside `unity-app/` in this repo.
4. In Unity: `Window > Package Manager` → install:
   - **Meta XR All-in-One SDK** (via OpenUPM or Meta's package, or Asset Store)
   - **OpenXR Plugin** (via Package Manager, com.unity.xr.openxr)
5. `Edit > Project Settings > XR Plug-in Management` → enable OpenXR for Android, add the
   Meta Quest Support feature.
6. `File > Build Settings` → switch platform to **Android**.
7. On the Quest 3 (once it arrives):
   - Enable Developer Mode via the Meta Horizon mobile app (Settings → headset → Developer Mode)
   - Install **Meta Quest Developer Hub (MQDH)** on your PC for USB deploy + device logs
   - Connect via USB-C, accept the "allow USB debugging" prompt in the headset

## Phase 1 — Get a splat renderer working on Quest

1. Add the UnityGaussianSplatting package/source into `unity-app/`.
2. Load one of its sample `.ply` splats, confirm rendering in the Unity Editor (non-VR first).
3. Build for Android/OpenXR, deploy to Quest 3 via MQDH, confirm the sample splat renders in
   VR at an acceptable framerate. **This is the riskiest unknown — validate before investing
   further in the capture pipeline.**

## Phase 2 — Video-to-splat capture pipeline

Lives in `capture-pipeline/`.

1. Get a World Labs API key from https://platform.worldlabs.ai (Account/API settings).
2. Script: take a local video file (or a URL to one — the API takes a `uri`, so a local file
   needs to be uploaded somewhere reachable first, e.g. a presigned S3/GCS URL or a quick
   temporary host) → `POST /marble/v1/worlds:generate` with `world_prompt.type: "video"` →
   poll the returned Operation until `done: true` → download the resulting world/splat asset
   from the completed `response` into `captures/`.
3. Verify/convert the output format to a standard Gaussian `.ply` if World Labs' export format
   doesn't directly match what UnityGaussianSplatting expects.

## Phase 3 — End-to-end integration

1. Add simple in-app UI to list/load splat assets from `captures/` (or bundled in the Unity build).
2. Add basic VR locomotion (teleport or smooth movement) to walk through the captured scene.
3. Full loop test: shoot video on phone → run capture-pipeline → copy asset into Unity project
   (or load from device storage) → load on headset → walk through it.

## Phase 4 — Later / optional

- Self-hosted reconstruction (COLMAP + gsplat or Nerfstudio) to avoid per-use API costs.
- In-headset capture using Quest passthrough cameras instead of an external phone video.
- Asset streaming/loading from a backend instead of manual file copy.
