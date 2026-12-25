"""Build derived monitor feeds from the existing topic/type feeds."""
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
            for old in target.findall("item"):
                target.remove(old)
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
for path in monitor_dir.glob("*/feed.xml"):
    if path not in wanted:
        path.unlink()
index = {"version": 2, "generated_at": datetime.now(ZoneInfo("Europe/Helsinki")).isoformat(timespec="seconds"), "feeds": feeds}
(root / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("Generated", len(groups), "monitor feeds")
