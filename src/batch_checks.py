"""Run box rules and lot rules over a group's six lots, then write batch_report.json.

    python src/batch_checks.py data --out ket-qua/batch_report.json --flags ket-qua/flags.csv
    python src/batch_checks.py data --fixed ket-qua --out ket-qua/batch_report_sau_sua.json

`data` holds lo1 … lo6 from the coach's zip, each with prelabel.json and lidar/<frame>.bin.
With --fixed DIR, a lot whose DIR/lo<n>_fixed.json exists is read from that file instead.

Two kinds of rules, found by name:
  rule_*(box, ctx)        -> list of E codes for one box
  batch_rule_*(lot, ctx)  -> {"flag": bool, "type": "L-…", "evidence": {...}} for a whole lot
`lot` is the list of every box in the lot (all frames). `ctx` gives ctx.points_in(box),
ctx.ground_z(box) and ctx.neighbors(box, r), each read from the frame the box belongs to.
The starter ships three box rules from Day 24 and ONE lot rule (median box base per class).
The other lot rules, and the thresholds, are the group's work: write them from audit_plan.md.
"""

import argparse
import csv
import json
import math
from pathlib import Path
import re
import statistics
import sys

import numpy as np

# Table 4.3: (min, max) of length, width, height in metres
SIZES = {
    "Car": ((3.8, 5.3), (1.7, 2.1), (1.4, 2.1)),
    "Truck": ((2.0, 16.0), (1.5, 2.6), (0.8, 4.1)),
    "Bus": ((10.0, 18.5), (2.5, 3.1), (3.0, 3.5)),
    "Cyclist": ((1.6, 3.5), (0.5, 1.5), (1.4, 2.0)),
    "Pedestrian": ((0.3, 0.9), (0.3, 0.9), (0.9, 1.95)),
}
# Median box base (z - h/2) per class over the VF reference labels, in metres
REF_BASE = {"Car": -1.74, "Truck": -1.65, "Bus": -1.73, "Cyclist": -1.56, "Pedestrian": -1.46}
LOT_TYPES = ("L-YAW", "L-SIZE", "L-Z", "L-XY", "L-OTHER", "L-NONE")
MAX_RANGE = 50.0


class LotContext:
    """Point clouds and boxes of one lot. Every method takes a box and uses that box's frame."""

    def __init__(self, lot_dir, boxes):
        self.lot_dir = Path(lot_dir)
        self.by_frame = {}
        for box in boxes:
            self.by_frame.setdefault(box["frame"], []).append(box)
        self._points = {}

    def points(self, frame):
        if frame not in self._points:
            path = self.lot_dir / "lidar" / f"{frame}.bin"
            if not path.is_file() or not path.stat().st_size or path.stat().st_size % 16:
                raise ValueError(f"{path}: thiếu hoặc sai kích thước BIN (float32 x 4)")
            self._points[frame] = np.fromfile(path, dtype="<f4").reshape(-1, 4)
        return self._points[frame]

    def footprint(self, box):
        pts = self.points(box["frame"])
        dx, dy = pts[:, 0] - box["x"], pts[:, 1] - box["y"]
        c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
        return pts, abs(c * dx + s * dy), abs(-s * dx + c * dy)

    def points_in(self, box):
        pts, u, v = self.footprint(box)
        return pts[(u <= box["l"] / 2) & (v <= box["w"] / 2) & (abs(pts[:, 2] - box["z"]) <= box["h"] / 2)]

    def ground_z(self, box):
        """5th percentile of the ring 0–4 m around the footprint, or None when the ring is too sparse."""
        pts, u, v = self.footprint(box)
        l, w = box["l"] / 2, box["w"] / 2
        z = pts[(u <= l + 4) & (v <= w + 4) & ((u > l) | (v > w)), 2]
        if len(z) < 12:
            return None
        ground = float(np.percentile(z, 5))
        if np.count_nonzero((z >= ground - 0.1) & (z <= ground + 0.15)) < 12:
            return None
        return ground

    def neighbors(self, box, radius):
        return [o for o in self.by_frame.get(box["frame"], ()) if o is not box
                and math.hypot(o["x"] - box["x"], o["y"] - box["y"]) <= radius]


def base(box):
    return box["z"] - box["h"] / 2


# ---- Box rules (Day 24). Each returns a list of E codes. ----

def rule_base(box, ctx):
    ground = ctx.ground_z(box)
    return ["E2"] if ground is not None and abs(base(box) - ground) > 0.3 else []


def rule_size(box, ctx):
    bounds = [(low * 0.85, high * 1.15) for low, high in SIZES[box["label"]]]
    return ["E3"] if any(not low <= box[k] <= high for k, (low, high) in zip("lwh", bounds)) else []


def rule_points(box, ctx):
    # Few points are a reason to look for E6, but a real object far away or occluded also has few.
    return ["E6"] if len(ctx.points_in(box)) < 5 else []


# ---- Lot rules. Each returns {"flag", "type", "evidence"}. ----

def batch_rule_base(lot, ctx):
    """L-Z: check median box base against BOTH REF_BASE and local ground_z (avoids slope false positives)."""
    evidence, flag = {}, False
    for cls, ref in REF_BASE.items():
        grp = [b for b in lot if b["label"] == cls]
        if len(grp) < 5:
            continue
        med_base = round(statistics.median(base(b) for b in grp), 3)
        gz_diffs = [base(b) - g for b in grp if (g := ctx.ground_z(b)) is not None]
        med_bg = round(statistics.median(gz_diffs), 3) if len(gz_diffs) >= 5 else None
        key = cls.lower()
        evidence[f"median_base_{key}"] = med_base
        evidence[f"n_{key}"] = len(grp)
        if med_bg is not None:
            evidence[f"median_base_minus_ground_{key}"] = med_bg
            evidence[f"ng_{key}"] = len(gz_diffs)
        ref_exceeded = abs(med_base - ref) > 0.25
        ground_exceeded = (abs(med_bg) > 0.35) if med_bg is not None else ref_exceeded
        if ref_exceeded and ground_exceeded:
            flag = True
            evidence[f"ref_{key}"] = ref
    return {"flag": flag, "type": "L-Z" if flag else "L-NONE", "evidence": evidence}


def batch_rule_size(lot, ctx):
    """L-SIZE: check median (l, w, h) and Table 4.3 inside-rate per class."""
    evidence, flag = {}, False
    for cls, bounds in SIZES.items():
        grp = [b for b in lot if b["label"] == cls]
        if len(grp) < 5:
            continue
        meds = tuple(round(statistics.median(b[k] for b in grp), 3) for k in "lwh")
        inside = sum(
            all(lo <= b[k] <= hi for k, (lo, hi) in zip("lwh", bounds))
            for b in grp
        )
        in_rate = round(inside / len(grp), 3)
        e3_rate = round(sum(bool(rule_size(b, ctx)) for b in grp) / len(grp), 3)
        key = cls.lower()
        evidence[f"med_lwh_{key}"] = list(meds)
        evidence[f"in_table_4_3_{key}"] = in_rate
        evidence[f"e3_rate_{key}"] = e3_rate
        evidence[f"n_{key}"] = len(grp)
        if len(grp) >= 10 and in_rate < 0.50:
            outside_axes = 0
            far_outside = False
            for val, (lo, hi) in zip(meds, bounds):
                if val < lo:
                    outside_axes += 1
                    if (lo - val) / lo > 0.12:
                        far_outside = True
                elif val > hi:
                    outside_axes += 1
                    if (val - hi) / hi > 0.12:
                        far_outside = True
            if outside_axes >= 2 or far_outside:
                flag = True
                evidence[f"outside_axes_{key}"] = outside_axes
    return {"flag": flag, "type": "L-SIZE" if flag else "L-NONE", "evidence": evidence}


def batch_rule_xy(lot, ctx):
    """L-XY: detect uniform horizontal (dx, dy) offset via LiDAR centroid & vectorized point-capture gain."""
    evidence, flag = {}, False
    for cls in ("Car", "Cyclist", "Pedestrian"):
        grp = [b for b in lot if b["label"] == cls]
        if len(grp) < 5:
            continue
        dxs, dys = [], []
        for b in grp:
            pts = ctx.points_in(b)
            if len(pts) >= 5:
                dxs.append(b["x"] - float(np.median(pts[:, 0])))
                dys.append(b["y"] - float(np.median(pts[:, 1])))
        if len(dxs) >= 5:
            mx, my = round(statistics.median(dxs), 3), round(statistics.median(dys), 3)
            evidence[f"in_dxy_{cls.lower()}"] = [mx, my]
            evidence[f"in_dxy_norm_{cls.lower()}"] = round(math.hypot(mx, my), 3)

    # Vectorized coarse 2D shift search across all boxes (points above ground + 0.25 m)
    grid = np.linspace(-0.6, 0.6, 13)
    gx, gy = np.meshgrid(grid, grid, indexing="ij")
    gx_f, gy_f = gx.ravel(), gy.ravel()
    totals = np.zeros(len(gx_f), dtype=np.int64)
    for b in lot:
        pts = ctx.points(b["frame"])
        g = ctx.ground_z(b)
        z_lo = max((g + 0.25) if g is not None else -1.45, b["z"] - b["h"] / 2)
        z_hi = b["z"] + b["h"] / 2
        m = (
            (np.abs(pts[:, 0] - b["x"]) <= b["l"] / 2 + 0.8)
            & (np.abs(pts[:, 1] - b["y"]) <= b["l"] / 2 + 0.8)
            & (pts[:, 2] >= z_lo)
            & (pts[:, 2] <= z_hi)
        )
        p = pts[m]
        if len(p) == 0:
            continue
        if len(p) > 150:
            p = p[:: len(p) // 150]
        dx0, dy0 = p[:, 0] - b["x"], p[:, 1] - b["y"]
        c, s = math.cos(b["yaw"]), math.sin(b["yaw"])
        px = dx0[:, None] - gx_f[None, :]
        py = dy0[:, None] - gy_f[None, :]
        u = np.abs(c * px + s * py)
        v = np.abs(-s * px + c * py)
        totals += np.count_nonzero((u <= b["l"] / 2) & (v <= b["w"] / 2), axis=0)

    zero_idx = int(np.where((np.abs(gx_f) < 1e-9) & (np.abs(gy_f) < 1e-9))[0][0])
    best_idx = int(np.argmax(totals))
    base_pts = int(totals[zero_idx])
    best_pts = int(totals[best_idx])
    gain = round((best_pts - base_pts) / max(base_pts, 1), 3)
    fix_dx, fix_dy = round(float(gx_f[best_idx]), 2), round(float(gy_f[best_idx]), 2)
    shift_norm = round(math.hypot(fix_dx, fix_dy), 3)
    evidence.update({
        "base_fg_pts": base_pts,
        "best_fg_pts": best_pts,
        "point_gain_ratio": gain,
        "suggested_fix_dxy": [fix_dx, fix_dy],
        "shift_norm_m": shift_norm,
    })
    cyc_norm = evidence.get("in_dxy_norm_cyclist", 0.0)
    if (gain >= 0.25 and shift_norm >= 0.25) or cyc_norm > 0.25:
        flag = True
    return {"flag": flag, "type": "L-XY" if flag else "L-NONE", "evidence": evidence}


def batch_rule_yaw(lot, ctx):
    """L-YAW: check ratio of Cyclists facing opposite (>135 deg) to nearest Car within 8 m."""
    pairs = opp = aligned = 0
    for b in lot:
        if b["label"] != "Cyclist":
            continue
        cars = [o for o in ctx.neighbors(b, 8.0) if o["label"] == "Car"]
        if not cars:
            continue
        nearest = min(cars, key=lambda o: math.hypot(o["x"] - b["x"], o["y"] - b["y"]))
        diff = abs(b["yaw"] - nearest["yaw"]) % math.tau
        diff = min(diff, math.tau - diff)
        deg = math.degrees(diff)
        pairs += 1
        if deg > 135.0:
            opp += 1
        elif deg < 45.0:
            aligned += 1
    opp_rate = round(opp / pairs, 3) if pairs else 0.0
    par = opp + aligned
    opp_par_rate = round(opp / par, 3) if par else 0.0
    flag = pairs >= 5 and opp_rate > 0.40 and opp_par_rate > 0.60
    evidence = {
        "cyclist_car_pairs_8m": pairs,
        "opposite_gt_135": opp,
        "aligned_lt_45": aligned,
        "opposite_rate": opp_rate,
        "opposite_among_parallel": opp_par_rate,
    }
    return {"flag": flag, "type": "L-YAW" if flag else "L-NONE", "evidence": evidence}


def read_lot(path):
    """Boxes of one lot file. box_id is p<n>, the box's position in its frame, as prelabel.py push and to-csv use."""
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    boxes = []
    for frame, items in sorted(doc["frames"].items()):
        if re.fullmatch(r"s\d{2}f\d{2}", frame) is None:
            raise ValueError(f"{path}: tên frame không đúng dạng sSSfII: {frame}")
        for n, raw in enumerate(items, 1):
            box = {k: float(raw[src]) for k, src in
                   (("x", "x"), ("y", "y"), ("z", "z"), ("l", "length"), ("w", "width"), ("h", "height"))}
            box["yaw"] = float(raw["yaw"]) % math.tau
            if not all(map(math.isfinite, box.values())) or min(box["l"], box["w"], box["h"]) <= 0:
                raise ValueError(f"{path} frame {frame} hộp {n}: số không hữu hạn hoặc kích thước <= 0")
            if raw["label"] not in SIZES:
                raise ValueError(f"{path} frame {frame} hộp {n}: lớp lạ {raw['label']!r}")
            if math.hypot(box["x"], box["y"]) > MAX_RANGE:
                continue
            boxes.append(dict(box, frame=frame, label=raw["label"], score=raw.get("score"),
                              box_id=f"p{n}"))
    return boxes


def find_lots(data_dir, fixed_dir=None):
    lots = {}
    for lot_dir in sorted(Path(data_dir).glob("lo*"), key=lambda p: (len(p.name), p.name)):
        if re.fullmatch(r"lo\d+", lot_dir.name) and (lot_dir / "prelabel.json").is_file():
            fixed = Path(fixed_dir) / f"{lot_dir.name}_fixed.json" if fixed_dir else None
            lots[lot_dir.name] = (lot_dir, fixed if fixed and fixed.is_file() else lot_dir / "prelabel.json")
    if not lots:
        raise ValueError(f"{data_dir}: không thấy lo<n>/prelabel.json")
    return lots


def class_table(name, boxes):
    rows = []
    for cls in SIZES:
        group = [b for b in boxes if b["label"] == cls]
        if not group:
            continue
        med = {k: statistics.median(b[k] for b in group) for k in "lwh"}
        inside = sum(all(low <= b[k] <= high for k, (low, high) in zip("lwh", SIZES[cls])) for b in group)
        rows.append((name, cls, len(group), *(round(med[k], 2) for k in "lwh"),
                     round(inside / len(group), 2), round(statistics.median(base(b) for b in group), 2)))
    return rows


def run(lots):
    box_rules = [(n, f) for n, f in globals().items() if n.startswith("rule_") and callable(f)]
    lot_rules = [(n, f) for n, f in globals().items() if n.startswith("batch_rule_") and callable(f)]
    report, flags, table = [], [], []
    for name, (lot_dir, path) in lots.items():
        boxes = read_lot(path)
        ctx = LotContext(lot_dir, boxes)
        for box in boxes:
            for rule_name, rule in box_rules:
                flags.extend((name, box["frame"], box["box_id"], box["label"], code, rule_name)
                             for code in rule(box, ctx))
        entries = []
        for rule_name, rule in lot_rules:
            result = rule(boxes, ctx)
            if result.get("type") not in LOT_TYPES or not isinstance(result.get("evidence", {}), dict):
                raise ValueError(f"{rule_name} trả type ngoài {LOT_TYPES} hoặc evidence không phải dict")
            if result.get("flag"):
                entries.append({"lot": name, "flag": True, "type": result["type"],
                                "evidence": result.get("evidence", {}), "rule": rule_name})
        report.extend(entries or [{"lot": name, "flag": False, "type": "L-NONE", "evidence": {}}])
        table.extend(class_table(name, boxes))
    return report, flags, table


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("data", type=Path, help="thư mục chứa lo1 … lo6")
    parser.add_argument("--fixed", type=Path, help="thư mục có lo<n>_fixed.json để dùng thay prelabel.json")
    parser.add_argument("--out", type=Path, default=Path("batch_report.json"))
    parser.add_argument("--flags", type=Path, help="ghi cờ từng box ra CSV")
    args = parser.parse_args()
    try:
        report, flags, table = run(find_lots(args.data, args.fixed))
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.flags:
        with args.flags.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(("lot", "frame", "box_id", "class", "code", "rule"))
            writer.writerows(flags)
    print("lot | class | n | l | w | h | trong_bang_4_3 | base")
    for row in table:
        print(" | ".join(map(str, row)))
    flagged = [f"{e['lot']}:{e['type']}" for e in report if e["flag"]]
    print(f"{len(flags)} cờ box, lô có cờ: {', '.join(flagged) or 'không'} -> {args.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
