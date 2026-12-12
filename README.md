# Daily Finance Check-in · 每日财经打卡

**Archive of a discontinued product — 已停产品的渲染器存档。**

The A-share / US daily market summary cards were discontinued on 2026-12-09.
This repository keeps the last working renderer and its last data file as an archive.
It is not actively maintained and no new daily cards are produced from it.

A 股 / 美股日报已于 2026-12-09 停掉。本仓库仅存档最后一版渲染器与最后一期数据文件，不再维护、不再出新日报。

## Files

- `render.py` — renders the daily US market summary card (business template, 1080×1480 PNG) with Pillow: deep navy + gold header, Noto Sans CJK, up red / down green. Same visual style as the A-share daily card. Usage: `python3 render.py data.json out.png`
- `data-2026-12-09.json` — last data file, 2026-12-09 (US edition; drops the A-share-only sections: turnover, sectors, property)

## Note

`us-daily-2026-12-09.png` (the rendered card for 2026-12-09) is intentionally not included in this repository.
