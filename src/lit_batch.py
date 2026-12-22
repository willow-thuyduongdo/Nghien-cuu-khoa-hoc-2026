"""Chia lô bài cho agent đọc và kiểm tra bảng mã hóa trả về.

Chạy:  python src/lit_batch.py make            -> 02-research-data/tai-lieu/lo/lo-XX.txt + rut-gon/<mã>.txt
       python src/lit_batch.py check lo-XX     -> kiểm tra cột, mã nhóm và câu bằng chứng có thật trong bài
"""
import json
import re
import sys

import pandas as pd

from lit_select import TEXT
from literature import CACHE, OUT

BASE = CACHE.parent
SHORT, LOT, CODED = BASE / "rut-gon", BASE / "lo", BASE / "ma-hoa"
KEEP = re.compile(r"abstract|method|material|data|study area|variable|indicator|result|driv|factor|import|effect|influenc|relationship|scale|discussion|limit|conclu|shap|model", re.I)
KEYS = ["ma", "loai", "du_dieu_kien", "thanh_pho", "quoc_gia", "cam_bien", "so_ngay_anh", "cach_gop", "ngay_dem", "mua",
        "don_vi", "co_o_m", "xu_ly_nuoc", "mo_hinh", "do_quan_trong", "cv", "r2", "nhan_to", "nhom", "chieu", "do_nhay",
        "ket_qua_chinh", "han_che", "bang_chung", "vi_tri", "do_tin"]
GROUPS = {"CAY", "NDVI", "ISA", "NDBI", "MATDO", "CAO", "NUOC", "MNDWI", "CAUTRUC", "DIAHINH", "KTXH", "VITRI", "KHAC"}


def shorten(t):
    head, _, body = t.partition("## TÓM TẮT")
    if len(body) < 26000:
        return t
    parts = re.split(r"\n(?=## )", body)
    if len(parts) > 4:
        keep, used = [parts[0]], len(parts[0])
        picks = [p for p in parts[1:] if KEEP.search(p[:120]) and not re.search("introduc|background|literature", p[:120], re.I)]
        room = max(1200, 24000 // max(1, len(picks)))
        for p in picks:
            keep.append(p[:room * 2 if re.search("result|import|conclu|shap|driv", p[:120], re.I) else room])
        body = "\n".join(keep)[:30000]
    else:
        body = body[:14000] + "\n[...]\n" + body[-12000:]
    return head + "## TÓM TẮT" + body


def make(size=24):
    for p in (SHORT, LOT, CODED):
        p.mkdir(exist_ok=True)
    c = pd.read_csv(OUT / "chon.csv", keep_default_na=False)
    for ma in c.ma:
        f = TEXT / f"{ma}.txt"
        if f.exists():
            (SHORT / f"{ma}.txt").write_text(shorten(f.read_text(encoding="utf-8")), encoding="utf-8")
    a = c[c.nhom_chinh.isin(["VN", "SEA", "HINHTHAI"])].ma.tolist()
    b = c[~c.nhom_chinh.isin(["VN", "SEA", "HINHTHAI"])].ma.tolist()
    for tag, ids in (("A", a), ("B", b)):
        for i in range(0, len(ids), size):
            part = ids[i:i + size]
            (LOT / f"lo-{tag}{i // size + 1}.txt").write_text("\n".join(part), encoding="utf-8")
            print(f"lo-{tag}{i // size + 1}", len(part), "bài,", sum((SHORT / f"{m}.txt").stat().st_size for m in part if (SHORT / f"{m}.txt").exists()) // 1000, "KB")


norm = lambda s: re.sub(r"\W+", " ", s.lower()).strip()


def check(lot):
    ids = (LOT / f"{lot.split('-lai')[0]}.txt").read_text(encoding="utf-8").split()
    bad, rows = [], []
    for n, line in enumerate((CODED / f"{lot}.jsonl").read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            r = json.loads(line)
        except ValueError as e:
            bad.append((n, f"JSON hỏng: {e}"))
            continue
        rows.append(r)
        miss = [k for k in KEYS if k not in r]
        if miss:
            bad.append((r.get("ma"), f"thiếu {miss}"))
        wrong = [g for g in (r.get("nhom") or []) if g not in GROUPS]
        if wrong:
            bad.append((r.get("ma"), f"nhóm lạ {wrong}"))
        f = TEXT / f"{r.get('ma')}.txt"
        if not f.exists() or not r.get("bang_chung") or norm(r["bang_chung"]) not in norm(f.read_text(encoding="utf-8")):
            bad.append((r.get("ma"), "câu bằng chứng KHÔNG có trong bài"))
    got = [r["ma"] for r in rows]
    print(lot, "đã mã hóa", len(set(got)), "/", len(ids), "| thiếu", sorted(set(ids) - set(got)), "| trùng", len(got) - len(set(got)))
    print("lỗi:", bad or "không")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    make() if sys.argv[1] == "make" else check(sys.argv[2])
