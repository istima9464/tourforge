#!/usr/bin/env python3
"""Render a 360 panorama from a trained nerfacto model (uses ns-render)."""
import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np


def model_position(transforms, dataparser, frame=None):
    """Capture position, converted into the trained model's coordinates."""
    frames = sorted(transforms["frames"], key=lambda f: f["file_path"])
    pos = np.array([np.array(f["transform_matrix"])[:3, 3] for f in frames])
    p = pos.mean(axis=0) if frame is None else pos[frame]
    t = np.array(dataparser["transform"])
    return dataparser["scale"] * (t[:3, :3] @ p + t[:3, 3])


def camera_path(position, width):
    c2w = np.eye(4)
    c2w[:3, :3] = [[1, 0, 0], [0, 0, -1], [0, 1, 0]]  # level, world Z is up
    c2w[:3, 3] = position
    return {
        "camera_type": "equirectangular",
        "render_width": width,
        "render_height": width // 2,
        "seconds": 1,
        "camera_path": [{"camera_to_world": c2w.flatten().tolist()}],
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("config", type=Path, help="config.yml of the trained run")
    p.add_argument("data", type=Path, help="folder holding transforms.json")
    p.add_argument("output", type=Path, help="panorama to write (.jpg)")
    p.add_argument("--frame", type=int, help="stand at this capture (default: average)")
    p.add_argument("--width", type=int, default=4096)
    a = p.parse_args()
    transforms = json.loads((a.data / "transforms.json").read_text())
    dataparser = json.loads((a.config.parent / "dataparser_transforms.json").read_text())
    with tempfile.TemporaryDirectory() as tmp:
        path_file = Path(tmp) / "path.json"
        path_file.write_text(json.dumps(
            camera_path(model_position(transforms, dataparser, a.frame), a.width)))
        frames = Path(tmp) / "render"
        subprocess.run([
            "ns-render", "camera-path",
            "--load-config", str(a.config),
            "--camera-path-filename", str(path_file),
            "--output-path", str(frames),
            "--output-format", "images",
        ], check=True)
        a.output.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(next(frames.glob("*.jpg")), a.output)


if __name__ == "__main__":
    main()
