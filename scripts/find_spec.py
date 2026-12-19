"""Find specification headings in a local Sphinx HTML build without a server."""

import argparse
import json
import re
from pathlib import Path


def words(text):
    return set(re.findall(r"[^\W_]+", text.casefold()))


def find_specs(index, topic):
    terms = words(topic)
    if not terms:
        raise ValueError("Enter a topic containing letters or digits.")
    for heading, locations in index["alltitles"].items():
        for number, anchor in locations:
            doc = index["docnames"][number]
            if not doc.startswith("specifications/"):
                continue
            title = index["titles"][number]
            remaining = terms - words(title)
            # A document title match needs one result, not every section.
            if (anchor and not remaining) or not remaining <= words(heading):
                continue
            yield {
                "title": title,
                "heading": heading,
                "source": "source/" + index["filenames"][number],
                "href": f"build/{doc}.html" + (f"#{anchor}" if anchor else ""),
            }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("topic", nargs="+")
    args = parser.parse_args()
    path = Path(__file__).resolve().parents[1] / "build/searchindex.js"
    try:
        # Read only the JSON payload of Sphinx's search index. Never execute JS.
        data = path.read_text(encoding="utf-8").strip()
        index = json.loads(data.removeprefix("Search.setIndex(").removesuffix(")"))
        results = list(find_specs(index, " ".join(args.topic)))
        print(json.dumps(results, ensure_ascii=False))
    except FileNotFoundError:
        parser.error("Build the guide first with nox -s build.")
    except (OSError, ValueError, TypeError, KeyError, IndexError) as exc:
        parser.error(str(exc))
