# Screaming Frog MCP Server

This repository provides an MCP (Model Context Protocol) server for Screaming Frog SEO Spider, enabling AI assistants like Claude to perform SEO crawls, analyze websites, and generate reports programmatically.

## What is MCP?

MCP (Model Context Protocol) allows AI assistants to securely interact with external tools and data sources. This server exposes Screaming Frog's CLI capabilities to Claude Desktop and other MCP clients.

## Prerequisites

- **Python 3.8 or later** installed
- **Screaming Frog SEO Spider** desktop app installed (version 22+ recommended)
- **CLI component** installed (tick **Install CLI** when running the Screaming Frog installer)
- **Java JDK 11 or later** available on `PATH`:
  ```bash
  java -version
  ```
- A valid Screaming Frog licence if you need to crawl more than 500 URLs

## Installation

1. Clone or download this repository:
   ```bash
   git clone <your-repo-url>
   cd screaming-frog-cli
   ```

2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Verify Screaming Frog CLI is installed at the default location:
   ```powershell
   Get-ChildItem "C:\Program Files*\Screaming Frog SEO Spider" -Filter "*Cli.exe" -Recurse
   ```

   If installed elsewhere, set the `SCREAMING_FROG_CLI_PATH` environment variable:
   ```powershell
   $env:SCREAMING_FROG_CLI_PATH = "C:\Custom\Path\To\ScreamingFrogSEOSpiderCli.exe"
   ```

## Configuration for Claude Desktop

Add this server to your Claude Desktop configuration file:

**Windows:** `%APPDATA%\Claude\claude_desktop_config.json`

**macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "screaming-frog": {
      "command": "python",
      "args": ["c:\\Users\\hp\\code\\mcp\\screaming-frog-cli\\server.py"],
      "env": {
        "SCREAMING_FROG_CLI_PATH": "C:\\Program Files (x86)\\Screaming Frog SEO Spider\\ScreamingFrogSEOSpiderCli.exe"
      }
    }
  }
}
```

Update the paths to match your installation locations. After saving, restart Claude Desktop.

## Available MCP Tools

Once configured, Claude can use these tools:

### 1. `crawl_website`
Crawl a website and optionally export data.

**Parameters:**
- `url` (required): Website URL to crawl
- `output_folder`: Where to save exports
- `headless`: Run without GUI (default: true)
- `config_file`: Path to .seospider config file
- `timestamped_output`: Create timestamped subfolder
- `export_tabs`: Tabs/filters to export (e.g., "Internal:All")
- `save_crawl`: Path to save crawl data

### 2. `crawl_url_list`
Crawl a list of URLs from a file (list mode).

### 3. `crawl_sitemap`
Crawl URLs from a sitemap.xml file.

### 4. `export_with_options`
Crawl and export with specific bulk exports and reports.

### 5. `crawl_with_apis`
Crawl with API integrations (GA4, GSC, PageSpeed, Anthropic).

### 6. `get_help`
Get all available Screaming Frog CLI options.

### 7. `list_crawls`
List saved database crawls.

## Default Output Location

By default, all crawl reports are saved to:
- **Windows:** `C:\Users\YourUsername\Desktop\screaming-frog-reports\`
- **macOS/Linux:** `~/Desktop/screaming-frog-reports/`

Each crawl automatically creates a timestamped subfolder to keep reports organized.

You can override this by:
1. Specifying `output_folder` when asking Claude to crawl
2. Setting the `SCREAMING_FROG_OUTPUT_FOLDER` environment variable in your MCP configuration

## Example Usage with Claude

Once configured, you can ask Claude:

- "Crawl https://example.com and export all internal pages"
- "Run a sitemap crawl on https://example.com/sitemap.xml"
- "Crawl my website and export 4xx errors"
- "Crawl https://example.com with PageSpeed integration"
- "Show me all available Screaming Frog options"

Claude will automatically save reports to the default location with timestamps unless you specify otherwise.

## Testing the MCP Server

Test the server directly:

```bash
python server.py
```

The server runs on STDIO transport by default, which is what Claude Desktop uses.

---

# Direct CLI Usage Guide

If you prefer to use Screaming Frog CLI directly without MCP, see below:

## CLI Executable Location

On Windows, the CLI binary typically lives at:

- `C:\Program Files (x86)\Screaming Frog SEO Spider\ScreamingFrogSEOSpiderCli.exe`
- or `C:\Program Files\Screaming Frog SEO Spider\ScreamingFrogSEOSpiderCli.exe`

If commands fail with “not recognised”, verify the exact path:

```
Get-ChildItem "C:\Program Files*\Screaming Frog SEO Spider" -Filter "*Cli.exe" -Recurse
```

## Running Basic Crawls

Run crawls from PowerShell (note the `&` to execute a quoted path):

```
& "C:\Program Files (x86)\Screaming Frog SEO Spider\ScreamingFrogSEOSpiderCli.exe" --crawl https://example.com --headless
```

- `--headless` suppresses the GUI. Leave it off if you want the desktop window.
- Close any open Screaming Frog GUI session first; the licence cannot be used twice.

## Useful Command-Line Options

**Configuration**
- `--config path\to\myconfig.seospider` : use a configuration exported from the GUI.
- `--auth-config path\to\auth.seospider` : include authentication profiles (Basic, OAuth, etc.).
- `--license email key` : supply licence details if the CLI cannot read them automatically.

**Input Targets**
- `--crawl https://domain.tld` : standard crawl (default mode).
- `--crawl-list path\to\urls.txt` : list mode crawl using newline-separated URLs.
- `--crawl-sitemap https://domain.tld/sitemap.xml` : crawl URLs discovered in a sitemap.
- `--crawl-google-sheet account-name https://docs.google.com/...` : crawl URLs from Google Sheets.

**Storage and Output**
- `--output-folder C:\reports\screamingfrog` : folder for exports and reports. Defaults to the current working directory.
- `--timestamped-output` : create a timestamped subfolder within the output folder.
- `--save-crawl path\to\crawl.seospider` : save crawl data (memory mode) for later review.
- `--project-name ProjectName` : name database-mode projects and export folders.
- `--task-name "Nightly Crawl"` : label the crawl run (useful with database storage).

**Exports**
- `--export-tabs "Internal:All,Response Codes:Client Error (4xx)"` : export tab/filter combinations exactly as they appear in the GUI.
- `--bulk-export "All Inlinks"` : trigger specific bulk exports. Prefix submenus if required, e.g. `"Internal:All Images"`.
- `--save-report "Crawl Analysis:Issues"` : save reports listed under **Reports** in the GUI.
- `--export-format csv|xls|xlsx|gsheet` : specify export format (CSV by default).
- `--overwrite` : overwrite files rather than appending counters.

**APIs & Integrations**
- `--use-google-analytics-4 account property stream` : pull GA4 metrics during the crawl.
- `--use-google-search-console account site` : enrich data with GSC metrics.
- `--use-pagespeed`, `--use-majestic`, `--use-ahrefs`, `--use-openai`, `--use-gemini`, `--use-ollama`, `--use-anthropic` : enable respective APIs (configure credentials first in the GUI under **Configuration → API Access**).

See the full flag list any time with:

```
& "C:\Program Files (x86)\Screaming Frog SEO Spider\ScreamingFrogSEOSpiderCli.exe" --help
```

## Example Workflows

### 1. Memory-Mode Crawl with Core Exports

```
$cli = "C:\Program Files (x86)\Screaming Frog SEO Spider\ScreamingFrogSEOSpiderCli.exe"
$out = "C:\Users\hp\Desktop\sf-reports"

& $cli `
  --crawl https://apwebsolutions.com.au `
  --headless `
  --config C:\configs\standard.seospider `
  --output-folder $out `
  --timestamped-output `
  --export-tabs "Internal:All,Response Codes:Client Error (4xx)" `
  --bulk-export "All Inlinks" `
  --save-crawl "$out\apwebsolutions.seospider"
```

### 2. List-Mode Audit for a Set of URLs

```
& "C:\Program Files (x86)\Screaming Frog SEO Spider\ScreamingFrogSEOSpiderCli.exe" `
  --crawl-list C:\audits\priority-urls.txt `
  --headless `
  --config C:\configs\javascript-render.seospider `
  --output-folder C:\audits\outputs `
  --export-tabs "Internal:All"
```

### 3. Scheduled Nightly Crawl (Task Scheduler)

Create a PowerShell script `nightly-crawl.ps1`:

```
$cli = "C:\Program Files (x86)\Screaming Frog SEO Spider\ScreamingFrogSEOSpiderCli.exe"
$out = "D:\ScreamingFrog\Nightly"

& $cli `
  --crawl https://clientsite.com `
  --headless `
  --config D:\ScreamingFrog\configs\nightly.seospider `
  --output-folder $out `
  --timestamped-output `
  --overwrite `
  --task-name "Nightly Crawl" `
  --project-name "Client Site"
```

Add the script to Windows Task Scheduler:
1. Open **Task Scheduler → Create Task**.
2. On the **Triggers** tab, schedule daily at your preferred time.
3. On the **Actions** tab, choose **Start a program** and set:
   - Program/script: `powershell.exe`
   - Arguments: `-NoLogo -NonInteractive -ExecutionPolicy Bypass -File "D:\ScreamingFrog\nightly-crawl.ps1"`
4. Tick **Run whether user is logged on or not** if required.

### 4. Database Storage (Large Crawls)

For database mode (Settings → Database Storage in the GUI):

```
& "C:\Program Files (x86)\Screaming Frog SEO Spider\ScreamingFrogSEOSpiderCli.exe" `
  --crawl https://large-site.com `
  --headless `
  --project-name "Large Site" `
  --task-name "Weekly Crawl" `
  --export-tabs "Internal:All" `
  --list-crawls
```

Use `--list-crawls` on its own to list saved database crawls and IDs.

## Troubleshooting

- **CLI executable not found**: Re-run the Screaming Frog installer and ensure **Install CLI** is selected. Verify the path with `Get-ChildItem`.
- **Java not found**: Ensure `java -version` works. Add the JDK `bin` directory to the PATH environment variable if needed.
- **Licence issues**: Close the GUI before launching the CLI. Add `--license email key` if prompted.
- **API errors**: Confirm credentials in the GUI under **Configuration → API Access**. Some APIs require setting environment variables or OAuth consent the first time.
- **Silent failures**: Use `--headless` only when you expect no UI. Drop `--headless` to watch the GUI for error prompts.

## Further Reading

- Official docs: https://www.screamingfrog.co.uk/seo-spider/user-guide/command-line/
- API configuration: **Configuration → API Access** inside the desktop app.
- Support: https://www.screamingfrog.co.uk/support/

Happy crawling!


