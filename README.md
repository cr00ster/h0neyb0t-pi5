# h0neyb0t · Raspberry Pi 5 rack case

Case design and print files by **[Chris Russell (@cr00ster)](https://github.com/cr00ster) and the h1ve**.

A 1U slide-out case for the 10-inch Tecmojo SBC shelf. Pull out the faceplate, Pi and adapter together. The steel shelf and rack screws stay in place.

**[View the illustrated guide (PDF)](docs/h0neyb0t-visual-guide.pdf)** · [Download the Bambu Studio project](print/h0neyb0t-Whole-Unit-A1.3mf?raw=true) · [Assembly and hardware](ASSEMBLY.txt) · [STL files](stl/)

![Black h0neyb0t case with turquoise bee, turbine vents and front ports](docs/images/hero.jpg)

*CAD preview of the slide-out prototype with the [optional turquoise stripe and 5 badge](print/03-Striped-sled-AMS.3mf). The standard third plate prints a black sled and lid.*

## Gallery

**Front panel** — The 249 × 43 mm face has a turbine grille on the left. The opening on the right exposes USB-C, full-size HDMI, Ethernet and four USB-A ports.

![The front panel with its inlaid bee and wordmark opposite the connector opening](assembly.jpg)

**Lid off** — The curved spring arms grip the shelf walls. The Pi sits on the right, next to the Tecmojo adapter. The shelf carries the weight.

![Top view of the sled with both side springs, the port adapter and the Raspberry Pi](docs/images/inside.jpg)

**Exploded view** — Four screws hold the vented lid to the sled. The faceplate attaches from inside, leaving the front clear of fasteners.

![Vented lid lifted above the sled, with the faceplate attached](docs/images/exploded.jpg)

## Start with the fit check

This is a prototype. Print the gauge first and check the empty assembly before installing electronics. The shelf and adapter still need a physical fit check.

| Plate | What to print | What to check |
| --- | --- | --- |
| 1 | [Shelf gauge](print/00-Shelf-fit.3mf) | Insert the chamfered corners first. Look for light drag without snagging on the vent slots. |
| 2 | [Front panel](print/01-h0neyb0t-front.3mf) | The artwork faces the bed. Keep both parts aligned. |
| 3 | [Sled and turbine cover](print/02-Sled-and-cover.3mf) | Attach the face to the three posts on the sled. Slide the empty assembly into the shelf. |

The project targets the full-size **Bambu Lab A1**, 0.4 mm nozzle, 0.20 mm layers and PETG. Open it as a project, keep the original orientations and use 100% scale. Choose the actual bed and filament presets before slicing.

- **Two colors** — assign black to slot 1 and turquoise to slot 2. The inlay uses both colors in the first three layers. Use an AMS Lite or equivalent multicolor setup.
- **One spool** — use the [engraved face](stl/01-Front-engraved.stl) rotated 45° on the bed. Fill the lettering with a paint pen after printing.
- **Optional accents** — substitute the [striped sled, cover and badge](print/03-Striped-sled-AMS.3mf) for plate 3.
- **STL color pair** — import `Pair-1.stl` and `Pair-2.stl` together as one multipart object. The two meshes share an origin.

## Fit and hardware

Designed for shelf H and one Tecmojo adapter G. The front opening provides access to USB-C, full-size HDMI, Ethernet and USB-A. The turbine patterns are fixed vents.

| Item | Target |
| --- | --- |
| Clear shelf width | 212–216 mm |
| Clear deck depth | At least 95 mm |
| Vertical clearance | At least 35 mm plus airflow |
| Front attachment | Three M3 × 10 mm button heads, inside the case |
| Pi mounting | Four M2.5 × 6 mm pan heads |
| Cover | Four low-profile M3 × 30 mm button heads |

Verify the adapter hole positions and spacer height on the actual boards. [Optional insulating spacers](print/04-Adapter-spacers.3mf) are included. Confirm the adapter's power rating before use. Brace the front when disconnecting cables and remove the unit before moving the rack.

## Edit the design

Run the following in a Python 3.12 environment from the repository root.

```sh
cd cad
python -m pip install -r requirements.txt
python check.py
python combine.py
```

`whole.py` defines the sled, spring arms and front mounts. `rackpi5.py` defines the enclosure, Pi supports and vents. `front.py` and `facets.json` define the artwork. The exporter reads generic print settings from the included three-plate project.

The scripts write to `cad/Print/`. The checks cover solid meshes, nominal connector clearance, modeled spring travel and layer continuity. Inspect regenerated files in the slicer after changing dimensions.

The included JetBrains Mono Regular font is distributed under its [SIL Open Font License](cad/JetBrainsMono-OFL.txt).

## Earlier designs

These PDFs show how the mounting system changed. Their templates and fastener lists apply only to those revisions. For the current print files, follow the [slide-out guide](docs/h0neyb0t-visual-guide.pdf).

- [01 · Shelf-mounted case with direct ports](docs/archive/01-direct-ports.pdf)
- [02 · Fixed mount with front HDMI and USB-C](docs/archive/02-fixed-adapter.pdf)
- [03 · Removable case with front latches](docs/archive/03-front-latches.pdf)
