"""Phân tích đa vũ trụ: chạy mọi tổ hợp lựa chọn trong docs/KE-HOACH-PHAN-TICH.md mục 4.

Chạy:  python src/multiverse.py do 60     đo thời gian trên 60 bộ ngẫu nhiên (không in xếp hạng)
       python src/multiverse.py           chạy tất cả (chạy tiếp được nếu bị ngắt)
Đầu ra: reports/data/results/da_vu_tru.parquet      mỗi dòng: 1 bộ lựa chọn × 1 phương pháp, tầm quan trọng 8 nhân tố
        reports/data/results/da_vu_tru_chieu.parquet  chiều tác động; da_vu_tru_do_khop.parquet  R² và n
"""
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from functools import lru_cache
from itertools import product

import core
import numpy as np
import pandas as pd
from core import COMMON, RES, TARGETS, dataset, load, rank_all

DIMS = {"target": TARGETS, "cell": [90, 120, 150, 300], "water": ["bo50", "giu", "bo_het"], "extent": ["tat_ca", "loi"],
        "isa": ["wc", "dw", "ghs", "vec"], "height": ["BLD_H", "BLD_VOL"], "variables": ["A", "B"]}
TMP = RES / "_dvt"
WORKERS = 18
grid_cached = lru_cache(None)(load)


def one(cfg):
    cfg = dict(cfg)
    rcv = cfg.pop("rcv")  # CV ngẫu nhiên chỉ để so R², chạy trên 1/5 số bộ rút ngẫu nhiên
    X, y, xy, G = dataset(grid_cached(cfg["cell"]), **{k: v for k, v in cfg.items() if k != "cell"})
    X = X.loc[:, X.nunique() > 1]
    imp, sign, fit = rank_all(X, y, xy, G, 1500, random_cv=rcv)
    a = imp.reindex(columns=COMMON + ["PHO"]).rename_axis("phuong_phap").reset_index().assign(**cfg)
    ten = {f"ISA_{cfg['isa']}": "ISA", cfg["height"]: "CAO_KHOI"}
    s = sign.rename(columns=ten).rename_axis("phuong_phap").reset_index().assign(**cfg)
    return a, s, {**cfg, **fit}


def batch(args):
    i, cfgs = args
    f = TMP / f"{i:04d}.pkl"
    if not f.exists():
        r = [one(c) for c in cfgs]
        pd.to_pickle((pd.concat([x[0] for x in r]), pd.concat([x[1] for x in r]), pd.DataFrame([x[2] for x in r])), f)
    return i


def main():
    allc = [dict(zip(DIMS, v)) for v in product(*DIMS.values())]
    rng = np.random.default_rng(2026)
    rng.shuffle(allc)
    for i, c in enumerate(allc):
        c["rcv"] = i % 5 == 0
    if len(sys.argv) > 1:
        n, t = int(sys.argv[2]), time.time()
        with ProcessPoolExecutor(WORKERS) as ex:
            list(ex.map(one, allc[:n]))
        s = time.time() - t
        print(f"{n} bộ mất {s:.0f} giây -> {len(allc)} bộ ước tính {s / n * len(allc) / 60:.0f} phút")
        return
    TMP.mkdir(exist_ok=True)
    jobs, t = [(i, allc[i * 16:(i + 1) * 16]) for i in range(-(-len(allc) // 16))], time.time()
    with ProcessPoolExecutor(WORKERS) as ex:
        for k, f in enumerate(as_completed([ex.submit(batch, j) for j in jobs]), 1):
            f.result()
            if k % 20 == 0:
                print(k, "/", len(jobs), round((time.time() - t) / 60, 1), "phút", flush=True)
    parts = [pd.read_pickle(TMP / f"{i:04d}.pkl") for i, _ in jobs]
    for name, j in (("da_vu_tru", 0), ("da_vu_tru_chieu", 1), ("da_vu_tru_do_khop", 2)):
        pd.concat([p[j] for p in parts], ignore_index=True).to_parquet(RES / f"{name}.parquet", index=False)
    print("xong", len(allc), "bộ")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
