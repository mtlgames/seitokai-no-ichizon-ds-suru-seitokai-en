"""gap_paths.py: for each unwaived line of work/qa/cover/gaps.txt, the branch decisions on a shortest path from
command 0 to its command (BFS), to pick tour.py forcing (--choice 021 --if 01 --eye/--switch):

    python -X utf8 tools/gap_paths.py    # "<id> I1@6 S2@233 C1@339": If at 6 true, Switch entry 2, option 1

C = Choice option, I = If result (1 = first label), E = eye entry, S = Switch entry (Sd = default/fall),
R = RandJump. Static: an If's real result and Room eye loops may differ at runtime."""
import sys, os, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT + "/tools")
os.chdir(ROOT)
import extract, script as sc

gaps = [l.strip() for l in open("work/qa/cover/gaps.txt", encoding="utf-8") if l.strip()]
waived = {l.split("\t")[0] for l in open("docs/text_unshown.tsv", encoding="utf-8")}
gaps = [g for g in gaps if g not in waived and "#" not in g]
want = collections.defaultdict(set)
for g in gaps:
    base, n = g.rsplit(":", 1)
    want[base].add(int(n.split(".")[0]))
rom = extract.load_rom()


def edges(cmds, i, where):
    op, parts = cmds[i]
    nxt = i + 1 if i + 1 < len(cmds) else None
    if op == 0x01:
        return [(where[parts[0][0]], None)]
    if op == 0x02:
        return [(where[parts[0][0]], "I1"), (where[parts[0][1]], "I0")]
    if op == 0x2F:
        return [(where[t], f"C{k}") for k, t in enumerate(parts[1])]
    if op == 0x31:
        return [(where[t], f"R{k}") for k, t in enumerate(parts[1])]
    if op == 0xB8:
        body = parts[1]
        return [(nxt, None)] + [(where[body[k + 1]], f"E{k // 3}") for k in range(0, len(body), 3)]
    if op == 0x73:
        body = parts[1]
        return [(where[body[k + 3]], f"S{k // 4}") for k in range(0, len(body), 4)] + [(nxt, "Sd")]
    return [(nxt, None)]


for path, data in extract.nitro_files(rom, "_Data/Script/").items():
    base = path[len("_Data/Script/"):-4]
    if base not in want:
        continue
    for idx, s in sc.parse_file(path, data):
        where = {parts[0][0]: i for i, (op, parts) in enumerate(s.cmds) if op == 0x00}
        prev = {0: None}
        q = collections.deque([0])
        while q:
            i = q.popleft()
            for j, d in edges(s.cmds, i, where):
                if j is not None and j not in prev:
                    prev[j] = (i, d)
                    q.append(j)
        for n in sorted(want[base]):
            if n not in prev:
                print(base, n, "UNREACHED"); continue
            ds, k = [], n
            while prev[k]:
                k, d = prev[k]
                if d:
                    ds.append(f"{d}@{k}")
            print(f"{base}:{n:04d}", " ".join(reversed(ds)))
