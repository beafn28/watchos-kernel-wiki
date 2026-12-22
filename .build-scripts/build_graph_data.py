import re, json
from pathlib import Path

DOCS = Path("docs")
all_md = list(DOCS.rglob("*.md"))

def category(path):
    rel = path.relative_to(DOCS)
    parts = rel.parts
    if parts[0] == "paper":
        if len(parts) > 1 and parts[1] == "sec3":
            return "sec3"
        if len(parts) > 1 and parts[1] == "sec83":
            return "sec83"
        return "paper"
    if parts[0] == "blog":
        return "blog"
    return "root"

def get_title(text):
    m = re.search(r'^#{1,4}\s+(.+)$', text, re.MULTILINE)
    if not m:
        return None, None
    raw = m.group(1).strip()
    raw = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', raw)
    full = re.sub(r'`', '', raw)

    num_m = re.match(r'^(\d+(?:\.\d+)*)\.?\s+(.*)$', raw)
    section = num_m.group(1) if num_m else None
    rest = num_m.group(2) if num_m else raw

    code_m = re.search(r'`([^`]+)`', rest)
    if code_m:
        return code_m.group(1), full

    plain = re.sub(r'`', '', rest).strip()
    colon_m = re.match(r'^([^:]{3,30}):', plain)
    if colon_m:
        return colon_m.group(1).strip(), full
    if len(plain) <= 24:
        return plain, full
    words = plain.split()
    short = words[0]
    for w in words[1:]:
        if len(short) + 1 + len(w) > 24:
            break
        if w.startswith("(") or w.startswith("["):
            break
        short += " " + w

    STOPWORDS = {"de", "del", "y", "el", "la", "los", "las", "en", "con", "a", "un", "una"}
    short_words = short.split()
    while len(short_words) > 1 and short_words[-1].lower() in STOPWORDS:
        short_words.pop()
    short = " ".join(short_words)
    return short, full

nodes = {}
id_for_path = {}
nid = 0
for f in all_md:
    text = f.read_text(encoding="utf-8")
    short, full = get_title(text)
    short = short or f.stem
    full = full or f.stem
    rel = str(f.relative_to(DOCS))
    cat = category(f)
    nodes[rel] = {
        "id": nid,
        "label": short,
        "title": full,
        "group": cat,
        "path": rel,
        "connections": 0,
    }
    id_for_path[str(f.resolve())] = rel
    nid += 1

edges = []
seen_edges = set()
for f in all_md:
    text = f.read_text(encoding="utf-8")
    src_rel = str(f.relative_to(DOCS))
    for m in re.finditer(r'§(\d+(?:\.\d+)*)\]\(([^)]+\.md)(#[^)]*)?\)', text):
        link = m.group(2)
        target = (f.parent / link).resolve()
        tgt_rel = id_for_path.get(str(target))
        if tgt_rel is None or tgt_rel == src_rel:
            continue
        key = tuple(sorted([src_rel, tgt_rel]))
        if key in seen_edges:
            continue
        seen_edges.add(key)
        edges.append({"from": nodes[src_rel]["id"], "to": nodes[tgt_rel]["id"]})
        nodes[src_rel]["connections"] += 1
        nodes[tgt_rel]["connections"] += 1

node_list = list(nodes.values())
# drop isolated nodes with 0 connections to keep the graph readable, except keep top-level hubs
node_list_connected = [n for n in node_list if n["connections"] > 0]
connected_ids = {n["id"] for n in node_list_connected}
edges_filtered = [e for e in edges if e["from"] in connected_ids and e["to"] in connected_ids]

out = {"nodes": node_list_connected, "edges": edges_filtered}
Path("docs/assets/graph_data.json").parent.mkdir(parents=True, exist_ok=True)
Path("docs/assets/graph_data.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
print(f"Nodes total: {len(node_list)}, connected: {len(node_list_connected)}, edges: {len(edges_filtered)}")
