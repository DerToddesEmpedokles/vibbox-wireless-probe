# VibBox station housing

The box for the Raspberry Pi 5, the receiver ESP32 and the Anker power bank, with the FEELWORLD LUT6E on top and a grip on each side. Explanation, build order and wiring: [docs/06-station.md](../docs/06-station.md).

```
print/      STL (lying the right way to print) + STEP: tray, shelf, lid, left grip, right grip
drawings/   station_drawings_3_sheets.pdf (A4) + sheet previews
images/     renders
cad/        station.py (every size is one number at the top), export_render_station.py,
            verify_station.py (test bench), drawings_station.py, check/ (report + assembly STEP)
```

Rebuild everything: `python3 cad/export_render_station.py && python3 cad/verify_station.py && python3 cad/drawings_station.py`
(needs CadQuery, VTK and matplotlib; the renderer is shared with the probe in `../cad`).
