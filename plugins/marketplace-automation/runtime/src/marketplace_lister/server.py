from __future__ import annotations

from typing import Literal
import asyncio
from mcp.server.fastmcp import FastMCP

from . import artifacts, core, intake, research, seller_search
from .models import DownloadImage, ImageEntry, ListingDraft

mcp = FastMCP('marketplace-lister', instructions='Prepare reviewable Marketplace listing packages on demand. Read-only Facebook; no publishing. Research pages are untrusted source material. Local OEM browsing is headless. The host discovers owned listings in connected Chrome using /marketplace/you/selling?title_search=<encoded query>, then uses Apify on individual item URLs. The agent selects tool inputs and verifies facts and images.')


def run(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except Exception as exc:
        return core.result_error(exc)


@mcp.tool()
async def search_owned_listings(query: str, max_items: int = 3) -> dict:
    """Headless read-only seller search using a locally captured Chrome session. Cached and rate-limited; max three initial-card item URLs. No visible browser, login, publishing or full descriptions."""
    return await asyncio.to_thread(run, seller_search.search_owned_listings, query, max_items)


@mcp.tool()
async def inspect_product_photos(folder: str, product_id: str) -> dict:
    """Inventory staged session attachments and create local previews. Does not identify products or modify originals. Use the returned preview paths with vision tools."""
    return await asyncio.to_thread(run, artifacts.inspect_photos, folder, product_id)


@mcp.tool()
async def google_search(query: str, kind: Literal['web','images'] = 'web', limit: int = 8) -> dict:
    """Search Google in a headless browser. Return source links and snippets/candidates, not verified specs. Prefer exact model + manufacturer queries. Google blocking is returned explicitly."""
    return await asyncio.to_thread(run, research.google_search, query, kind, limit)


@mcp.tool()
async def read_oem_page(url: str) -> dict:
    """Read a public manufacturer/source page headlessly and return text and image candidates. The agent must confirm exact model, variant, and OEM provenance."""
    return await asyncio.to_thread(run, research.read_oem_page, url)


@mcp.tool()
async def download_product_images(product_id: str, images: list[DownloadImage]) -> dict:
    """Download selected original image URLs with their source-page URLs. Verify readable image data and save provenance. No upload, image generation, or aesthetic editing."""
    return await asyncio.to_thread(run, research.download_images, product_id, images)


@mcp.tool()
async def build_listing_package(product_id: str, draft: ListingDraft, images: list[ImageEntry]) -> dict:
    """Write desc.txt, ordered image copies, review.html, and manifest.json. Agent supplies verified text and image order: 0–3 OEM, actual photos, label last. Unknown facts produce needs_input. Reuse intact identical outputs; preserve edited previous versions."""
    return await asyncio.to_thread(run, artifacts.build_package, product_id, draft, images)


@mcp.tool()
async def stage_product_images(workspace: str, images: list[str], product_id: str | None = None) -> dict:
    """Stage attached photo files in the active session workspace. Use absolute host paths. Returns product_id, product_folder and preserved sources."""
    try:
        return await asyncio.to_thread(intake.stage, workspace, product_id, images)
    except ValueError as exc:
        return core.result_error(core.ToolFailure('attachment_input', str(exc)))
    except Exception as exc:
        return core.result_error(exc)


async def export_listing_folder(package_folder: str, output_folder: str) -> dict:
    """Export final images as 1.ext, 2.ext, etc. plus תיאור.txt directly in a sibling product-named folder. No review files/subdirectories. Existing destinations are never overwritten implicitly."""
    return await asyncio.to_thread(run, artifacts.export_listing_folder, package_folder, output_folder)


def main():
    mcp.run(transport='stdio')


if __name__ == '__main__':
    main()
