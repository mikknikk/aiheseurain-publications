"""Build derived monitor feeds from topic/type feeds while preserving empty registered feeds."""
import copy
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import xml.etree.ElementTree as ET

ET.register_namespace("content", "http://purl.org/rss/1.0/modules/content/")
ET.register_namespace("dc", "http://purl.org/dc/elements/1.1/")
root = Path("feeds")
monitor_dir = root / "monitors"

# Keep monitor feeds provisioned at monitor-creation time even before they
# receive their first publication. The generated index is also the durable
# registry for these empty feeds.
index_path = root / "index.json"
try:
    previous_index = json.loads(index_path.read_text(encoding="utf-8"))
except (OSError, json.JSONDecodeError):
    previous_index = {}
previous_monitor_entries = [
    entry for entry in previous_index.get("feeds", [])
    if isinstance(entry, dict) and entry.get("monitor_id") and entry.get("path")
]

feeds = []
groups = {}
for path in sorted(root.glob("*/*.xml")):
    if path.parent == monitor_dir:
        continue
    rel = path.relative_to(root)
    topic, kind = path.parent.name, path.stem
    feeds.append({"topic_id": topic, "task_type_id": kind, "path": rel.as_posix()})
    doc = ET.parse(path)
    channel = doc.getroot().find("channel")
    if channel is None:
        continue
    for item in channel.findall("item"):
        monitor = next(((n.text or "").strip() for n in item.findall("category") if n.get("domain") == "monitor"), "")
        if not monitor:
            continue
        if not all(c.isascii() and (c.isalnum() or c in "._-") for c in monitor) or monitor in (".", ".."):
            raise ValueError("Invalid monitor ID: " + monitor)
        if monitor not in groups:
            groups[monitor] = (topic, kind, copy.deepcopy(doc.getroot()))
            target = groups[monitor][2].find("channel")
            for old_item in target.findall("item"):
                target.remove(old_item)
        old_topic, old_kind, tree = groups[monitor]
        if (old_topic, old_kind) != (topic, kind):
            raise ValueError("Monitor ID belongs to multiple topic/type pairs: " + monitor)
        tree.find("channel").append(copy.deepcopy(item))

monitor_dir.mkdir(parents=True, exist_ok=True)
wanted = set()
for monitor, (topic, kind, tree) in sorted(groups.items()):
    folder = monitor_dir / monitor
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "feed.xml"
    wanted.add(path)
    channel = tree.find("channel")
    title = channel.find("title")
    if title is not None:
        title.text = (title.text or "") + " — " + monitor
    ET.ElementTree(tree).write(path, encoding="utf-8", xml_declaration=True)
    feeds.append({"topic_id": topic, "task_type_id": kind, "monitor_id": monitor,
                  "path": path.relative_to(root).as_posix()})

# Preserve provisioned, currently-empty monitor feeds. Once an item appears,
# the feed is generated from that item's source feed above instead.
generated_ids = set(groups)
for entry in previous_monitor_entries:
    monitor = entry["monitor_id"]
    rel_path = Path(entry["path"])
    if monitor in generated_ids or rel_path.is_absolute() or ".." in rel_path.parts:
        continue
    path = root / rel_path
    if path.is_file() and path.parent.parent == monitor_dir:
        wanted.add(path)
        feeds.append(entry)

for path in monitor_dir.glob("*/feed.xml"):
    if path not in wanted:
        path.unlink()

index = {"version": 2, "generated_at": datetime.now(ZoneInfo("Europe/Helsinki")).isoformat(timespec="seconds"), "feeds": feeds}
index_path.write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("Generated", len(groups), "populated monitor feeds and preserved",
      sum(1 for entry in feeds if entry.get("monitor_id") not in generated_ids),
      "empty monitor feeds")
