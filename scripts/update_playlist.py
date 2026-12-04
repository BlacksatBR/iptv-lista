#!/usr/bin/env python3
"""Fetch the IPTV-org LAC playlist and normalize every channel to one group."""

from pathlib import Path
from urllib.request import Request, urlopen
import re

SOURCE_URL = "https://iptv-org.github.io/iptv/regions/lac.m3u"
OUTPUT_PATH = Path(__file__).resolve().parents[1] / "zad-tv-lac.m3u"
GROUP_NAME = "ZAD TV"


def main() -> None:
    request = Request(
        SOURCE_URL,
        headers={"User-Agent": "ZAD-TV-Playlist-Converter/1.0"},
    )
    with urlopen(request, timeout=90) as response:
        source = response.read().decode("utf-8-sig")

    if not source.lstrip().startswith("#EXTM3U"):
        raise RuntimeError("A origem não retornou uma playlist M3U válida.")

    output_lines = []
    channel_count = 0

    for line in source.splitlines():
        if line.startswith("#EXTINF"):
            channel_count += 1
            if re.search(r'(?i)group-title\\s*=\\s*"[^"]*"', line):
                line = re.sub(
                    r'(?i)(group-title\\s*=\\s*")[^"]*(")',
                    rf'\\g<1>{GROUP_NAME}\\g<2>',
                    line,
                    count=1,
                )
            else:
                metadata, separator, channel_name = line.partition(",")
                if separator:
                    line = f'{metadata} group-title="{GROUP_NAME}",{channel_name}'
                else:
                    line = f'{line} group-title="{GROUP_NAME}"'
        elif line.startswith("#EXTGRP:"):
            line = f"#EXTGRP:{GROUP_NAME}"

        output_lines.append(line)

    if channel_count == 0:
        raise RuntimeError("A playlist de origem não contém canais; arquivo não atualizado.")

    OUTPUT_PATH.write_text("\n".join(output_lines) + "\n", encoding="utf-8")
    print(f"Playlist atualizada: {channel_count} canais na categoria '{GROUP_NAME}'.")


if __name__ == "__main__":
    main()
