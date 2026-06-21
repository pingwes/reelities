# Reelities

Turn a short video into a walkable 3D Gaussian Splat scene, viewable on Meta Quest 3.

## Pipeline

```
phone video -> capture-pipeline (Luma AI API) -> .ply/.splat asset -> unity-app (Quest viewer)
```

## Repo layout

- `unity-app/` — Unity project for the Quest 3 viewer (Meta XR SDK + Gaussian Splatting renderer)
- `capture-pipeline/` — script(s) that take a video and produce a splat asset via Luma AI's API
- `captures/` — downloaded splat assets (`.ply`/`.splat`, gitignored — these are large binaries)
- `docs/` — setup/plan docs

## Status

Prototype phase. See [docs/PLAN.md](docs/PLAN.md) for the full implementation plan and setup steps.

## Setup quickstart

1. Install [Unity Hub](https://unity.com/download) + Unity 2022 LTS (see `docs/PLAN.md` for exact modules/steps)
2. Open `unity-app/` in Unity Hub once the project is initialized
3. `cd capture-pipeline && pip install -r requirements.txt`
4. Get a Luma AI API key, put it in `capture-pipeline/.env` (see `.env.example`)
