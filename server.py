#!/usr/bin/env python3
"""
Screaming Frog MCP Server
Exposes Screaming Frog SEO Spider CLI functionality through the Model Context Protocol.
"""

import subprocess
import json
import os
from pathlib import Path
from typing import Optional, List
from fastmcp import FastMCP

# Initialize FastMCP server
mcp = FastMCP(
    name="screaming-frog-server",
    instructions="""
    This server provides access to the Screaming Frog SEO Spider CLI tool for crawling and analyzing websites.
    It enables you to run SEO crawls, export data, and generate reports programmatically.
    """
)

# Default CLI path - can be overridden via environment variable
DEFAULT_CLI_PATH = r"C:\Program Files (x86)\Screaming Frog SEO Spider\ScreamingFrogSEOSpiderCli.exe"
CLI_PATH = os.getenv("SCREAMING_FROG_CLI_PATH", DEFAULT_CLI_PATH)

# Default output folder - can be overridden via environment variable
DEFAULT_OUTPUT_FOLDER = os.path.join(str(Path.home()), "Desktop", "screaming-frog-reports")
DEFAULT_OUTPUT = os.getenv("SCREAMING_FROG_OUTPUT_FOLDER", DEFAULT_OUTPUT_FOLDER)

# Ensure default output folder exists
os.makedirs(DEFAULT_OUTPUT, exist_ok=True)


def run_screaming_frog(args: List[str]) -> dict:
    """
    Execute Screaming Frog CLI command and return results.

    Args:
        args: List of command-line arguments

    Returns:
        Dict with success status, output, and error information
    """
    try:
        # Check if CLI exists
        if not os.path.exists(CLI_PATH):
            return {
                "success": False,
                "error": f"Screaming Frog CLI not found at: {CLI_PATH}",
                "suggestion": "Set SCREAMING_FROG_CLI_PATH environment variable or install Screaming Frog CLI"
            }

        # Build command
        cmd = [CLI_PATH] + args

        # Execute command
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=3600  # 1 hour timeout for large crawls
        )

        return {
            "success": result.returncode == 0,
            "returncode": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "command": " ".join(cmd)
        }

    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "error": "Command timed out after 1 hour"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


@mcp.tool()
def crawl_website(
    url: str,
    output_folder: Optional[str] = None,
    headless: bool = True,
    config_file: Optional[str] = None,
    timestamped_output: bool = False,
    export_tabs: Optional[str] = None,
    save_crawl: Optional[str] = None
) -> str:
    """
    Crawl a website using Screaming Frog SEO Spider.

    Args:
        url: The website URL to crawl (e.g., https://example.com)
        output_folder: Folder path for exports and reports (defaults to current directory)
        headless: Run without GUI (default: True)
        config_file: Path to .seospider config file to use
        timestamped_output: Create timestamped subfolder for outputs
        export_tabs: Comma-separated tabs/filters to export (e.g., "Internal:All,Response Codes:Client Error (4xx)")
        save_crawl: Path to save the crawl data (.seospider file)

    Returns:
        JSON string with crawl results and status
    """
    args = ["--crawl", url]

    if headless:
        args.append("--headless")

    if output_folder:
        args.extend(["--output-folder", output_folder])

    if config_file:
        args.extend(["--config", config_file])

    if timestamped_output:
        args.append("--timestamped-output")

    if export_tabs:
        args.extend(["--export-tabs", export_tabs])

    if save_crawl:
        args.extend(["--save-crawl", save_crawl])

    result = run_screaming_frog(args)
    return json.dumps(result, indent=2)


@mcp.tool()
def crawl_url_list(
    url_list_file: str,
    output_folder: Optional[str] = None,
    headless: bool = True,
    config_file: Optional[str] = None,
    export_tabs: Optional[str] = None
) -> str:
    """
    Crawl a list of URLs from a file (list mode).

    Args:
        url_list_file: Path to text file with newline-separated URLs
        output_folder: Folder path for exports and reports
        headless: Run without GUI (default: True)
        config_file: Path to .seospider config file to use
        export_tabs: Comma-separated tabs/filters to export

    Returns:
        JSON string with crawl results and status
    """
    args = ["--crawl-list", url_list_file]

    if headless:
        args.append("--headless")

    if output_folder:
        args.extend(["--output-folder", output_folder])

    if config_file:
        args.extend(["--config", config_file])

    if export_tabs:
        args.extend(["--export-tabs", export_tabs])

    result = run_screaming_frog(args)
    return json.dumps(result, indent=2)


@mcp.tool()
def crawl_sitemap(
    sitemap_url: str,
    output_folder: Optional[str] = None,
    headless: bool = True,
    config_file: Optional[str] = None,
    export_tabs: Optional[str] = None
) -> str:
    """
    Crawl URLs from a sitemap.

    Args:
        sitemap_url: URL of the sitemap.xml to crawl
        output_folder: Folder path for exports and reports
        headless: Run without GUI (default: True)
        config_file: Path to .seospider config file to use
        export_tabs: Comma-separated tabs/filters to export

    Returns:
        JSON string with crawl results and status
    """
    args = ["--crawl-sitemap", sitemap_url]

    if headless:
        args.append("--headless")

    if output_folder:
        args.extend(["--output-folder", output_folder])

    if config_file:
        args.extend(["--config", config_file])

    if export_tabs:
        args.extend(["--export-tabs", export_tabs])

    result = run_screaming_frog(args)
    return json.dumps(result, indent=2)


@mcp.tool()
def export_with_options(
    url: str,
    output_folder: str,
    bulk_exports: Optional[str] = None,
    reports: Optional[str] = None,
    export_format: str = "csv",
    overwrite: bool = False,
    headless: bool = True
) -> str:
    """
    Crawl a website and export specific data formats.

    Args:
        url: The website URL to crawl
        output_folder: Folder path for exports
        bulk_exports: Bulk export types (e.g., "All Inlinks,All Images")
        reports: Reports to save (e.g., "Crawl Analysis:Issues")
        export_format: Export format - csv, xls, xlsx, or gsheet (default: csv)
        overwrite: Overwrite existing files instead of appending counters
        headless: Run without GUI (default: True)

    Returns:
        JSON string with export results and status
    """
    args = ["--crawl", url]

    if headless:
        args.append("--headless")

    args.extend(["--output-folder", output_folder])
    args.extend(["--export-format", export_format])

    if bulk_exports:
        args.extend(["--bulk-export", bulk_exports])

    if reports:
        args.extend(["--save-report", reports])

    if overwrite:
        args.append("--overwrite")

    result = run_screaming_frog(args)
    return json.dumps(result, indent=2)


@mcp.tool()
def crawl_with_apis(
    url: str,
    output_folder: Optional[str] = None,
    use_ga4: bool = False,
    use_gsc: bool = False,
    use_pagespeed: bool = False,
    use_anthropic: bool = False,
    headless: bool = True
) -> str:
    """
    Crawl a website with API integrations enabled.

    Args:
        url: The website URL to crawl
        output_folder: Folder path for exports
        use_ga4: Enable Google Analytics 4 integration
        use_gsc: Enable Google Search Console integration
        use_pagespeed: Enable PageSpeed Insights integration
        use_anthropic: Enable Anthropic API integration
        headless: Run without GUI (default: True)

    Returns:
        JSON string with crawl results and status

    Note: API credentials must be configured in the Screaming Frog GUI first
    (Configuration → API Access)
    """
    args = ["--crawl", url]

    if headless:
        args.append("--headless")

    if output_folder:
        args.extend(["--output-folder", output_folder])

    if use_ga4:
        args.append("--use-google-analytics-4")

    if use_gsc:
        args.append("--use-google-search-console")

    if use_pagespeed:
        args.append("--use-pagespeed")

    if use_anthropic:
        args.append("--use-anthropic")

    result = run_screaming_frog(args)
    return json.dumps(result, indent=2)


@mcp.tool()
def get_help() -> str:
    """
    Get help information and all available command-line options for Screaming Frog CLI.

    Returns:
        Complete help text from Screaming Frog CLI
    """
    result = run_screaming_frog(["--help"])
    return json.dumps(result, indent=2)


@mcp.tool()
def list_crawls() -> str:
    """
    List all saved database crawls (for database storage mode).

    Returns:
        JSON string with list of saved crawls
    """
    result = run_screaming_frog(["--list-crawls"])
    return json.dumps(result, indent=2)


@mcp.resource("config://cli-path")
def get_cli_path() -> str:
    """Get the current Screaming Frog CLI executable path being used."""
    return CLI_PATH


@mcp.resource("config://cli-status")
def get_cli_status() -> str:
    """Check if Screaming Frog CLI is properly installed and accessible."""
    status = {
        "cli_path": CLI_PATH,
        "exists": os.path.exists(CLI_PATH),
        "is_file": os.path.isfile(CLI_PATH) if os.path.exists(CLI_PATH) else False
    }
    return json.dumps(status, indent=2)


if __name__ == "__main__":
    # Run the MCP server using STDIO transport (default for Claude Desktop)
    mcp.run(transport="http", host="0.0.0.0", port=8000)
