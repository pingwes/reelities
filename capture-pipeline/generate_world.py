"""
Submit a video to the World Labs World API (Marble) and download the
resulting Gaussian Splat world.

Usage:
    python generate_world.py --video-url https://example.com/my-video.mp4 --out ../captures/scene1

The API takes a video by URL, not a local file upload, so a local video
must first be hosted somewhere reachable (e.g. a presigned S3/GCS URL or
any temporary public host) before calling this script.

Docs: https://docs.worldlabs.ai/api
"""

import argparse
import os
import sys
import time

import requests
from dotenv import load_dotenv

API_BASE = "https://api.worldlabs.ai/marble/v1"
POLL_INTERVAL_SECONDS = 5
POLL_TIMEOUT_SECONDS = 20 * 60


def generate_world(api_key: str, video_url: str, display_name: str, text_prompt: str | None) -> dict:
    payload = {
        "display_name": display_name,
        "world_prompt": {
            "type": "video",
            "video_prompt": {
                "source": "uri",
                "uri": video_url,
            },
        },
    }
    if text_prompt:
        payload["world_prompt"]["text_prompt"] = text_prompt

    resp = requests.post(
        f"{API_BASE}/worlds:generate",
        headers={"Content-Type": "application/json", "WLT-Api-Key": api_key},
        json=payload,
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()


def poll_operation(api_key: str, operation_name: str) -> dict:
    deadline = time.time() + POLL_TIMEOUT_SECONDS
    while time.time() < deadline:
        resp = requests.get(
            f"{API_BASE}/{operation_name}",
            headers={"WLT-Api-Key": api_key},
            timeout=30,
        )
        resp.raise_for_status()
        op = resp.json()
        if op.get("done"):
            return op
        print(f"  ...still generating ({operation_name})")
        time.sleep(POLL_INTERVAL_SECONDS)
    raise TimeoutError(f"Operation {operation_name} did not complete within {POLL_TIMEOUT_SECONDS}s")


def download_asset(asset_url: str, out_path: str) -> None:
    resp = requests.get(asset_url, stream=True, timeout=60)
    resp.raise_for_status()
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "wb") as f:
        for chunk in resp.iter_content(chunk_size=1 << 20):
            f.write(chunk)


def main() -> int:
    load_dotenv()
    api_key = os.environ.get("WORLDLABS_API_KEY")
    if not api_key:
        print("ERROR: set WORLDLABS_API_KEY in capture-pipeline/.env (see .env.example)", file=sys.stderr)
        return 1

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video-url", required=True, help="Publicly reachable URL to the source video")
    parser.add_argument("--display-name", default="Reelities Capture", help="Name for the generated world")
    parser.add_argument("--text-prompt", default=None, help="Optional hint text to steer reconstruction")
    parser.add_argument("--out", required=True, help="Output path prefix under captures/, e.g. ../captures/scene1")
    args = parser.parse_args()

    print("Submitting video for world generation...")
    operation = generate_world(api_key, args.video_url, args.display_name, args.text_prompt)
    operation_name = operation["name"]
    print(f"Operation started: {operation_name}")

    print("Polling for completion...")
    result = poll_operation(api_key, operation_name)

    if result.get("error"):
        print(f"ERROR: generation failed: {result['error']}", file=sys.stderr)
        return 1

    world = result.get("response", {})
    print("World generated:")
    print(world)

    # NOTE: exact field name for the downloadable splat asset URL depends on the
    # World API response schema at the time of use — check the World object returned
    # above and adjust this key if needed.
    asset_url = world.get("splat_url") or world.get("asset_url")
    if not asset_url:
        print("WARNING: no known asset URL field found in response; inspect the World object above"
              " and download manually, or update this script's field name.", file=sys.stderr)
        return 1

    out_path = f"{args.out}.ply"
    print(f"Downloading splat asset to {out_path}...")
    download_asset(asset_url, out_path)
    print("Done.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
