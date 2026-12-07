"""Coverage check for the printable sheets.

Expected ids for a template: every field listed in a section ("field:<id>") and every asset field
("asset:<key>"), the same set the previous builder printed. The sheet builder records an id each time a row
that prints it is drawn; this module compares the two. Any missing, duplicate or unknown id is an error.

Run alone:  python3 coverage.py <templates dir> <docs/printable dir>   (rebuilds nothing; reads the report)
"""
import collections
import sys


def expected_ids(t):
    fids = {f["id"] for f in t.get("fields", [])}
    out = []
    for s in t.get("sections", []):
        out += [f"field:{x}" for x in s.get("fields", []) if x in fids]
    out += [f"asset:{a['key']}" for a in t.get("asset_fields", [])]
    return out


def check(t, recorded):
    exp = expected_ids(t)
    cnt = collections.Counter(recorded)
    exp_set = set(exp)
    return {
        "id": t["id"],
        "expected": len(exp_set),
        "printed": len([x for x in cnt if x in exp_set]),
        "missing": [x for x in exp if x not in cnt],
        "duplicates": sorted(x for x, n in cnt.items() if n > 1),
        "unknown": sorted(x for x in cnt if x not in exp_set),
        "expected_dupes_in_data": sorted(x for x, n in collections.Counter(exp).items() if n > 1),
    }


def ok(res):
    return not (res["missing"] or res["duplicates"] or res["unknown"] or res["expected_dupes_in_data"])


def report(results, pages, master_pages, build_date):
    lines = [f"Printable coverage report, built {build_date}",
             "expected = fields in sections + asset fields; printed = ids the builder recorded as drawn", ""]
    hdr = f"{'template':32} {'expected':>8} {'printed':>8} {'missing':>8} {'dups':>6} {'unknown':>8} {'pages':>6}"
    lines += [hdr, "-" * len(hdr)]
    tot = collections.Counter()
    for r in results:
        p = pages[r["id"]]
        lines.append(f"{r['id']:32} {r['expected']:>8} {r['printed']:>8} {len(r['missing']):>8} {len(r['duplicates']):>6} "
                     f"{len(r['unknown']):>8} {p:>6}")
        tot.update({"expected": r["expected"], "printed": r["printed"], "missing": len(r["missing"]),
                    "dups": len(r["duplicates"]), "unknown": len(r["unknown"]), "pages": p})
    lines.append("-" * len(hdr))
    lines.append(f"{'TOTAL':32} {tot['expected']:>8} {tot['printed']:>8} {tot['missing']:>8} {tot['dups']:>6} "
                 f"{tot['unknown']:>8} {tot['pages']:>6}")
    lines += ["", f"MASTER-field-checklists.pdf: {master_pages} pages (cover + contents + sheets)", "",
              f"missing={tot['missing']} duplicates={tot['dups']} unknown={tot['unknown']}"]
    for r in results:
        for k in ("missing", "duplicates", "unknown", "expected_dupes_in_data"):
            if r[k]:
                lines.append(f"  {r['id']} {k}: {', '.join(r[k])}")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    print(open(f"{sys.argv[2]}/coverage-report.txt").read())
