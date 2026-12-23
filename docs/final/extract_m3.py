"""Reads 'm3 humanized text.pdf' and returns its lines and paragraphs unchanged (no wording edits)."""
import re
import fitz

SRC = "m3 humanized text.pdf"


def lines():
    d = fitz.open(SRC)
    out = []
    for pn, p in enumerate(d):
        for b in p.get_text("dict")["blocks"]:
            if b["type"]:
                continue
            for l in b["lines"]:
                t = "".join(s["text"] for s in l["spans"]).strip()
                if t:
                    out.append({"p": pn + 1, "y": l["bbox"][1], "x0": l["bbox"][0], "x1": l["bbox"][2], "t": t})
    out.sort(key=lambda r: (r["p"], round(r["y"], 1), r["x0"]))
    return out


def join(parts):
    s = ""
    for t in parts:
        if not s:
            s = t
        elif s.endswith("-") and t[:1].islower():
            s += t
        else:
            s += " " + t
    return s


if __name__ == "__main__":
    L = lines()
    print(len(L))
    for i, r in enumerate(L[:40]):
        print(i, r["p"], round(r["y"]), round(r["x0"]), round(r["x1"]), r["t"][:60])
