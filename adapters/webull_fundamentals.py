"""Webull fundamentals adapter (stub) with CSV fallback in _fundamentals/{SYMBOL}.csv"""
from __future__ import annotations
from pathlib import Path
import csv
from typing import Optional, Dict

class WebullFundamentals:
    def _from_local(self, symbol: str) -> Optional[Dict[str, float]]:
        p = Path("_fundamentals")/f"{symbol}.csv"
        if not p.exists(): return None
        out = {}
        with p.open() as f:
            r = csv.reader(f)
            for k,v in r:
                try: out[k.strip().lower()] = float(v)
                except Exception: out[k.strip().lower()] = None
        return out

    def snapshot(self, symbol: str) -> Dict[str, float]:
        # TODO: replace with Webull SDK calls
        d = self._from_local(symbol) or {}
        return {
            "pe": d.get("pe"),
            "ev_ebitda": d.get("ev/ebitda") or d.get("ev_ebitda"),
            "fcf_yield": d.get("fcf_yield"),
            "debt_to_equity": d.get("debt_to_equity"),
        }