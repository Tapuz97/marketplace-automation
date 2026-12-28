import asyncio
import json
from pathlib import Path
from PIL import Image
import os
import sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


def test_stdio_discovery_and_call(tmp_path):
    async def check():
        params=StdioServerParameters(command=sys.executable,args=['-m','marketplace_lister.server'],env={**os.environ,'MARKETPLACE_ROOT':str(tmp_path)})
        async with stdio_client(params) as (reader,writer):
            async with ClientSession(reader,writer) as session:
                await session.initialize()
                tools=await session.list_tools()
                assert len(tools.tools)==7
                assert {tool.name for tool in tools.tools} == {
                    'inspect_product_photos', 'google_search', 'read_oem_page',
                    'download_product_images', 'build_listing_package', 'stage_product_images', 'search_owned_listings'}
                src = tmp_path / 'attachment'
                Image.new('RGB', (15, 12)).save(src, format='PNG')
                result = await session.call_tool('stage_product_images', {
                    'workspace': str(tmp_path), 'images': [str(src)]})
                data = json.loads(result.content[0].text)
                assert data['ok'] and Path(data['product_folder']).parent == tmp_path / 'outputs'
                assert Path(data['sources'][0]['path']).read_bytes() == src.read_bytes()
                # Invalid public URLs are rejected before browser launch.
                invalid=await session.call_tool('read_oem_page',{'url':'http://127.0.0.1/'})
                assert 'invalid_url' in invalid.content[0].text
    asyncio.run(check())
