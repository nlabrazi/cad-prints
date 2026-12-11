<a id="readme-top"></a>

<!-- PROJECT SHIELDS -->
[![License: MIT][license-shield]][license-url]
[![LinkedIn][linkedin-shield]][linkedin-url]

<!-- TABLE OF CONTENTS -->
<details>
  <summary>Table of Contents</summary>
  <ol>
    <li>
      <a href="#about-the-project">About The Project</a>
      <ul>
        <li><a href="#description">Description</a></li>
        <li><a href="#models">Models</a></li>
        <li><a href="#planned-features">Planned Features</a></li>
        <li><a href="#built-with">Built With</a></li>
      </ul>
    </li>
    <li>
      <a href="#getting-started">Getting Started</a>
      <ul>
        <li><a href="#prerequisites">Prerequisites</a></li>
        <li><a href="#installation">Installation</a></li>
        <li><a href="#configuration">Configuration</a></li>
        <li><a href="#usage">Usage</a></li>
        <li><a href="#tests">Verification &amp; DFM</a></li>
      </ul>
    </li>
    <li>
      <a href="#contributing">Contributing</a>
      <ul>
        <li><a href="#license">License</a></li>
        <li><a href="#contact">Contact</a></li>
      </ul>
    </li>
  </ol>
</details>

<!-- ABOUT THE PROJECT -->
<a id="about-the-project"></a>
# 🧠 About The Project — CAD Prints

<p align="center">
  <a href="https://github.com/nlabrazi/cad-prints">
    <img src="odyssey-g9-support/preview.png" alt="Samsung Odyssey G9 OLED Adjustable Desk Stabilizer" width="60%" />
  </a>
</p>

<a id="description"></a>
### ℹ️ Description

**CAD Prints** is a personal collection of parametric 3D-printable mechanical parts written as **CAD-as-Code** in Python with [`build123d`](https://github.com/gumyr/build123d) (OpenCASCADE B-Rep kernel) and [`cad`](https://github.com/earthtojake/text-to-cad), designed for **support-free FDM printing** on a **Bambu Lab A1** (`256×256×256 mm`, `0.4 mm` nozzle).

- 📐 **100% parametric Python**: edit a dimension in code or via live viewer sliders and regenerate exact `.step` and `.3mf` files in seconds.
- 🛡️ **Verified before slicing**: every model is checked for 3D assembly interference (`cad model interference`) and FDM printability (`cad model dfm`, walls, overhangs `< 45°`, build volume).
- 🖨️ **Support-free FDM focus**: 45° printable threads, chamfered bed-contact edges, and quick calibration test prints before committing to full multi-hour prints.
- 📦 **Lightweight Git history**: generated binaries (`exports/*.step`, `*.3mf`, `*.stl`, `*.xbf`) stay out of Git and are rebuilt deterministically from Python sources.

<a id="models"></a>
### 🧩 Models

| Project | Description | Target Material & Printer | Status |
|---|---|---|---|
| [`odyssey-g9-support`](odyssey-g9-support/support.py) | 3-piece non-rotating adjustable desk stabilizer for Samsung Odyssey G9 OLED (`140–172 mm`, M24×4 45° threads, `16 mm` padded cradle channel, + 20-min `thread_test` print) | PLA · Bambu Lab A1 (0 supports) | Printed & verified on Bambu Lab A1 (`0.30` / `0.35 mm`) |

---

<a id="planned-features"></a>
## 🚀 Planned Features

- [x] Adjustable 3-piece non-rotating Samsung Odyssey G9 OLED desk stabilizer (`odyssey-g9-support`)
- [ ] Additional desk, homelab, and everyday utility mounts/enclosures
- [ ] Optional GitHub Releases packaging pre-exported `.step` / `.3mf` files for validated parts

---

<a id="built-with"></a>
### 🏗️ Built With

* [![Python][Python.io]][Python-url]
* [![build123d][Build123d.io]][Build123d-url]
* [![OpenCASCADE][OCCT.io]][OCCT-url]

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- GETTING STARTED -->
<a id="getting-started"></a>
# ✅ Getting Started

<a id="prerequisites"></a>
### 📋 Prerequisites

- Python `3.11+` and [`uv`](https://docs.astral.sh/uv/)
- Local `cad` CLI (`earthtojake/text-to-cad` — pinned `cad==0.11.24`, telemetry & auto-updates disabled)
- On Linux/WSL2: `libgl1` (`libGL.so.1`)
- A slicer supporting `.step` / `.3mf` (e.g. **Bambu Studio** or **OrcaSlicer**)

<a id="installation"></a>
### 💻 Installation

```bash
# Clone the repository
git clone https://github.com/nlabrazi/cad-prints.git
cd cad-prints

# Install pinned cad runtime (telemetry and auto-updates disabled)
uv tool install --python 3.12 cad==0.11.24
cad telemetry off
cad update auto off
```

<a id="configuration"></a>
### 🧩 Configuration

Each model exposes top-level `model.param(...)` constants that can be edited directly in Python or tuned live inside the local `cad` browser viewer (`http://127.0.0.1:3245`). Default print tolerances are calibrated for a **Bambu Lab A1** (`0.4 mm` nozzle, `0.20 mm` layer height, Generic PLA):

- Printable 45° M24×4 thread radial clearance: `0.30 mm`
- Non-rotating sliding guide radial clearance: `0.35 mm`

<a id="usage"></a>
### ▶️ Usage

```bash
# Start the local warm CAD daemon
cad server start

# Build a model and get interactive local viewer URLs
cad run odyssey-g9-support/support.py

# Export exact STEP / 3MF files for Bambu Studio (replace <ID> with printed model ID)
mkdir -p odyssey-g9-support/exports
cad model export <ID> odyssey-g9-support/exports/odyssey_g9_support_plate.step odyssey-g9-support/exports/odyssey_g9_support_plate.3mf
```

<a id="tests"></a>
### 🧪 Verification & DFM

```bash
# Check 3D assembly clearances (zero overlapping volume)
cad model interference <ASSEMBLY_ID>

# Run FDM printability check for Bambu Lab A1 (256x256x256 mm, PLA)
cad model dfm <PLATE_ID> --process printing --technology fdm --material pla --build-volume 256x256x256
```

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- CONTRIBUTING -->
<a id="contributing"></a>
# 🙌 Contributing

Suggestions, tolerance feedback for other printers, and Pull Requests targeting `staging` are welcome.

- Personal 2-branch workflow: development and prototyping happen on `staging`; `master` holds parts physically printed and verified.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- LICENSE -->
<a id="license"></a>
### 📄 License

Distributed under the **MIT License**. See [`LICENSE`](LICENSE) for more information.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- CONTACT -->
<a id="contact"></a>
### 📬 Contact

- 💼 [LinkedIn][linkedin-url]
- 🌐 [Portfolio](https://www.nabster.dev/)

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- MARKDOWN LINKS & IMAGES -->
[license-shield]: https://img.shields.io/badge/license-MIT-blue.svg?style=for-the-badge
[license-url]: LICENSE
[linkedin-shield]: https://img.shields.io/badge/-LinkedIn-black.svg?style=for-the-badge&logo=linkedin&colorB=555
[linkedin-url]: https://www.linkedin.com/in/nabil-labrazi/
[Python.io]: https://img.shields.io/badge/Python_3.12-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54
[Python-url]: https://www.python.org/
[Build123d.io]: https://img.shields.io/badge/build123d-0.13-2b5b84?style=for-the-badge
[Build123d-url]: https://github.com/gumyr/build123d
[OCCT.io]: https://img.shields.io/badge/OpenCASCADE-B--Rep-1f2937?style=for-the-badge
[OCCT-url]: https://dev.opencascade.org/
