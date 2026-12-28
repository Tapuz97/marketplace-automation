from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

from . import core


def main():
    parser = argparse.ArgumentParser(description='Marketplace agent tools: MCP server or JSON tool calls.')
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('serve')
    call = sub.add_parser('call')
    call.add_argument('tool')
    call.add_argument('--input', help='UTF-8 JSON file of tool arguments; default reads JSON from stdin')
    args = parser.parse_args()
    from . import server
    if args.command == 'serve':
        server.main()
        return
    tools = {name: getattr(server, name) for name in (
        'stage_product_images', 'inspect_product_photos', 'google_search', 'read_oem_page',
        'download_product_images', 'build_listing_package', 'export_listing_folder', 'search_owned_listings')}
    try:
        if args.tool not in tools:
            raise core.ToolFailure('unknown_tool', 'Select one of: '+', '.join(tools))
        data = json.loads(Path(args.input).read_text(encoding='utf-8-sig') if args.input else sys.stdin.read())
        from pydantic import validate_call
        result = asyncio.run(validate_call(tools[args.tool])(**data))
    except Exception as exc:
        result = core.result_error(exc)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    if not result.get('ok'):
        sys.exit(1)


if __name__ == '__main__':
    main()
