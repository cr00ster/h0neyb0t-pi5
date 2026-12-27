# h0neyb0t · Raspberry Pi 5 rack case

A 1U slide-out enclosure for the 10-inch Tecmojo SBC shelf. The 249 × 43 mm front, vented lid, Raspberry Pi 5 and port adapter slide out together. Two spring arms grip the sides of the shelf. The rack screws stay in place.

![CAD view of the black enclosure with turquoise bee, turbine vent and front ports](assembly.jpg)

*CAD preview with the optional striped sled. Electronics and shelf hardware are shown for fit.*

**[Download the three-plate Bambu Studio project](print/h0neyb0t-Whole-Unit-A1.3mf?raw=true)** · [Assembly and hardware](ASSEMBLY.txt) · [STL files](stl/)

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
