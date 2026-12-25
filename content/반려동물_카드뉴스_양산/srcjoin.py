import re
def split_src(s):
    out, depth, cur = [], 0, ""
    for ch in s:
        depth += ch == "("; depth -= ch == ")"
        if ch == "," and depth == 0: out.append(cur.strip()); cur = ""
        else: cur += ch
    if cur.strip(): out.append(cur.strip())
    res = []
    for t in out:
        if res and t[:1].isdigit(): res[-1] += ", " + t
        else: res.append(t)
    return res
def join_srcs(lst):
    toks = list(dict.fromkeys(t for s in lst for t in split_src(s)))
    toks = [t for t in toks if not any(t != u and u.startswith(t) for u in toks)]
    return ", ".join(toks)
