# TourForge

Phone or camera footage in, shareable property tour out.

| Your input | Step | GPU needed |
|---|---|---|
| Stitched 360 photo (2:1) | Upload straight to the builder | No |
| Phone panorama | `python scripts/phone_pano.py room.jpg panoramas/room.jpg --degrees 220` | No |
| Walk-around video of a room | `scripts/video_to_panorama.sh room.mp4 kitchen` | NVIDIA |

## Setup

    git submodule update --init
    pip install numpy pillow

* Tour builder: `cd external/tour-builder`, then follow its README (Docker is easiest), and open http://localhost:8080.
* Video route only: install nerfstudio from `external/nerfstudio` following its installation guide. It also needs COLMAP and FFmpeg.

## Notes

* The video route uses `nerfacto`, because equirectangular rendering does not work with Gaussian splatting (`splatfacto`).
* The model can only show what you filmed. Walk the room, point in every direction (including back across the middle), and expect blur where coverage is thin.
* A partial phone panorama leaves black areas for the angles you did not capture.
* Not yet tested end to end: the video route needs a GPU run.

## Licences

* TourForge scripts: AGPL-3.0 (see `LICENSE`).
* nerfstudio (submodule): Apache-2.0.
* robust-virtual-tour-builder (submodule): AGPL-3.0, or a commercial licence from its author.
* SushantSriv/3d-home-view is **not included**: it is all rights reserved.
