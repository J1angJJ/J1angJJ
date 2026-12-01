# Profile artwork

## Hero

`resources/physical-ai-hero.gif` is an offline-rendered, looping particle animation.
`resources/physical-ai-hero-mobile.gif` uses the same motion with a vertical layout
selected by a native `<picture>` media query on screens up to 600 px wide.
It cycles through four photo-derived robot silhouettes. Each transition moves
7,000 spatially matched particles with individually staggered departure times
and randomized curved paths. Category labels identify each body. It does not
crossfade two images or require
JavaScript in GitHub's README.

The illustrations are two-dimensional samples of product photographs, not
measured 3D point clouds. The robots are visual references for interaction with
the physical world; their inclusion does not imply ownership, a project,
affiliation, or endorsement.

Official photograph sources:

- [Unitree G1](https://shop.unitree.com/products/unitree-g1)
- [AgileX PiPER](https://global.agilex.ai/products/piper)
- [Sharpa Wave](https://www.sharpa.com/pages/wave)
- [Unitree Go2](https://shop.unitree.com/products/unitree-go2)

The photograph copyrights remain with their respective owners. Sampled points
and precomputed cyclic correspondences are kept in `art/particle-shapes.json.gz`
to reproduce the animation without downloading photographs again.

To render locally with Python 3 and the `fonts-inter` / `fonts-dejavu-core` fonts:

```sh
python3 -m venv .venv
.venv/bin/pip install -r readme/scripts/requirements.txt
.venv/bin/python readme/scripts/render-profile.py
.venv/bin/python readme/scripts/render-profile.py --mobile
```

An optional `--stills /path/to/previews` writes stationary and mid-transition
frames. The renderer makes no network requests and needs no GitHub token.
The hero is committed as an asset; it is not rebuilt by scheduled Actions.

## Technology icons

`resources/tech-icons.svg` is a locally stored row from
[Skill Icons](https://github.com/tandpfun/skill-icons) (MIT license), in this order:
ROS, Linux, Python, C++, PyTorch. Product marks belong to their respective owners.

## Contributions

GitHub already displays a native contribution calendar below the profile.
The README therefore omits the duplicate terrain and language dashboard and
keeps the contribution snake in an optional disclosure. It is generated daily
by [Platane/snk](https://github.com/Platane/snk).
