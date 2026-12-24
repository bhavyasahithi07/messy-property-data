# System design diagrams

- **Tool and model:** Claude Code in VS Code, claude-opus-5-6
- **Session:** `9fe3aa17-a1b4-40f7-8061-a1bc6f27d61b`, up to 23 December 2026, 19:28
- **Contents:** 3 messages from Bhavya, 12 replies from Claude, 48 tool calls

Exported from the session file that Claude Code saved. Times are local.
Left out: Claude's private thinking, automatic system messages, command text and
output beyond 60 lines, the author's email address and home folder path, and lines about private files.

## Bhavya, 19:15

```
npx skills add cathrynlavery/diagram-design -g -a claude-code
npx skills add caru-ini/stack-diagram -g -a claude-code
```

## Claude, 19:15

I'll check what's in these two repos first, since a global skill's instructions load in all your projects. Then I'll install them.

<details><summary>Bash: Download both skill repos for review and list their files</summary>

```
cd "~/AppData/Local/Temp/claude/s/303783969568/scratchpad" && mkdir -p review && for r in cathrynlavery/diagram-design caru-ini/stack-diagram; do n=${r#*/}; echo "=== $r"; GIT_TERMINAL_PROMPT=0 git clone --quiet --depth 1 "https://github.com/$r.git" "review/$n" && git -C "review/$n" log -1 --format='%h %ad %an' && git -C "review/$n" ls-files | head -100; done; echo "=== already installed"; ls ~/.claude/skills ~/.agents/skills 2>&1
```

Output:

```
Exit code 2
=== cathrynlavery/diagram-design
aadb033 Tue Dec 22 19:59:32 2026 +0000 github-actions[bot]
.agents/plugins/marketplace.json
.claude-plugin/marketplace.json
.claude-plugin/plugin.json
.codex-plugin/plugin.json
.factory-plugin/marketplace.json
.factory-plugin/plugin.json
.gitattributes
.github/CODEOWNERS
.github/FUNDING.yml
.github/ISSUE_TEMPLATE/bug_report.yml
.github/ISSUE_TEMPLATE/config.yml
.github/ISSUE_TEMPLATE/feature_request.yml
.github/PULL_REQUEST_TEMPLATE.md
.github/dependabot.yml
.github/pr-previews/editorial-diagrams-2.5.10.jpg
.github/pr-visual-proof/140/dark.png
.github/pr-visual-proof/140/full.png
.github/pr-visual-proof/140/light.png
.github/pr-visual-proof/167/flowchart-dark.png
.github/pr-visual-proof/167/flowchart-full.png
.github/pr-visual-proof/167/flowchart-light.png
.github/pr-visual-proof/167/nested-dark.png
.github/pr-visual-proof/167/nested-full.png
.github/pr-visual-proof/167/nested-light.png
.github/pr-visual-proof/169/dark.png
.github/pr-visual-proof/169/full.png
.github/pr-visual-proof/169/light.png
.github/pr-visual-proof/228/dark.png
.github/pr-visual-proof/228/full.png
.github/pr-visual-proof/228/light.png
.github/pr-visual-proof/231/dark.png
.github/pr-visual-proof/231/full.png
.github/pr-visual-proof/231/light.png
.github/pr-visual-proof/279/animations.png
.github/pr-visual-proof/279/architecture.png
.github/pr-visual-proof/279/datalake.png
.github/pr-visual-proof/279/db-schema.png
.github/pr-visual-proof/279/high-level-vertical.png
.github/pr-visual-proof/279/high-level.png
.github/pr-visual-proof/279/swimlane.png
.github/pr-visual-proof/369/dark.png
.github/pr-visual-proof/369/full.png
.github/pr-visual-proof/369/light.png
.github/pr-visual-proof/readme-header/demo-contact.png
.github/pr-visual-proof/readme-header/hero-dark-graphite.png
.github/pr-visual-proof/readme-header/readme-top-dark.png
.github/pr-visual-proof/readme-header/readme-top-light.png
.github/workflows/auto-bump.yml
.github/workflows/ci-configuration.yml
.github/workflows/ci.yml
.github/workflows/pages.yml
.github/zizmor.yml
.gitignore
.maintainer-policy.json
.qoder-plugin/plugin.json
AGENTS.md
CHANGELOG.md
[149 more lines left out]
```

</details>

<details><summary>Bash: List what each skill would install and search its scripts for network, shell or credential use</summary>

```
cd "~/AppData/Local/Temp/claude/s/303783969568/scratchpad/review" && for n in diagram-design stack-diagram; do echo "=== $n"; git -C $n ls-files | grep 'SKILL.md$'; for s in $(git -C $n ls-files | grep 'SKILL.md$'); do d=$(dirname $s); echo "-- $d: $(git -C $n ls-files "$d" | wc -l) files"; git -C $n ls-files "$d" | grep -Ev '\.(md|svg|png|jpg|html)$' | head -60; wc -c $n/$s; done; done
echo "=== risky patterns in non-doc files and SKILL.md"
for d in $(ls -d diagram-design/skills/* stack-diagram/skills/* 2>/dev/null); do grep -rnIE 'fetch\(|https?\.request|urllib|requests\.|curl |wget |child_process|subprocess|os\.system|eval\(|exec\(|base64|process\.env|os\.environ|\.ssh|credential|api[_-]?key|npx |npm i|pip install' "$d" --include=*.py --include=*.js --include=*.mjs --include=*.ts --include=*.sh --include=*.json --include=SKILL.md | cut -c1-220 | head -70; done
```

Output:

```
=== diagram-design
skills/diagram-design/SKILL.md
-- skills/diagram-design: 349 files
skills/diagram-design/scripts/drawio_extract.py
skills/diagram-design/scripts/excalidraw_extract.py
skills/diagram-design/scripts/export_pdf.py
skills/diagram-design/scripts/export_png.py
skills/diagram-design/scripts/export_svg.py
skills/diagram-design/scripts/mcp_server.py
skills/diagram-design/scripts/mermaid_extract.py
skills/diagram-design/scripts/plantuml_extract.py
skills/diagram-design/scripts/report_issue.py
skills/diagram-design/scripts/self_check.py
skills/diagram-design/scripts/verify_geometry.py
skills/diagram-design/scripts/verify_problem_investigation.py
24763 diagram-design/skills/diagram-design/SKILL.md
=== stack-diagram
skills/stack-diagram/SKILL.md
-- skills/stack-diagram: 20 files
skills/stack-diagram/LICENSE
skills/stack-diagram/assets/fonts/Geist.woff2
skills/stack-diagram/assets/fonts/JetBrainsMono.woff2
skills/stack-diagram/assets/fonts/OFL-Geist.txt
skills/stack-diagram/assets/fonts/OFL-JetBrainsMono.txt
skills/stack-diagram/scripts/build.py
skills/stack-diagram/scripts/fetch_icons.py
skills/stack-diagram/scripts/render_png.py
skills/stack-diagram/scripts/share.py
skills/stack-diagram/scripts/to_drawio.py
30069 stack-diagram/skills/stack-diagram/SKILL.md
=== risky patterns in non-doc files and SKILL.md
diagram-design/skills/diagram-design/scripts/drawio_extract.py:5:design decision. It decodes whatever draw.io wrote (raw XML, deflate+base64
diagram-design/skills/diagram-design/scripts/drawio_extract.py:24:import base64
diagram-design/skills/diagram-design/scripts/drawio_extract.py:35:from urllib.parse import unquote
diagram-design/skills/diagram-design/scripts/drawio_extract.py:97:    """Undo draw.io's base64 + raw-deflate + URL-encoding pipeline."""
diagram-design/skills/diagram-design/scripts/drawio_extract.py:99:        raw = base64.b64decode(payload, validate=False)
diagram-design/skills/diagram-design/scripts/export_svg.py:33:from urllib.parse import urlparse
diagram-design/skills/diagram-design/scripts/mcp_server.py:26:import base64
diagram-design/skills/diagram-design/scripts/mcp_server.py:40:    "this needs Playwright: run `python3 -m pip install playwright` and "
diagram-design/skills/diagram-design/scripts/mcp_server.py:175:        data = base64.b64encode(png.read_bytes()).decode("ascii")
diagram-design/skills/diagram-design/scripts/mermaid_extract.py:781:    "subprocess": "subroutine",
diagram-design/skills/diagram-design/scripts/report_issue.py:30:import subprocess
diagram-design/skills/diagram-design/scripts/report_issue.py:34:from urllib.parse import urlencode
diagram-design/skills/diagram-design/scripts/report_issue.py:173:    """True when the match sits in a URL path, which the base64 rule would otherwise eat."""
diagram-design/skills/diagram-design/scripts/report_issue.py:306:    result = subprocess.run(
diagram-design/skills/diagram-design/scripts/report_issue.py:323:    result = subprocess.run(
diagram-design/skills/diagram-design/scripts/report_issue.py:377:    result = subprocess.run(
diagram-design/skills/diagram-design/scripts/self_check.py:32:from urllib.parse import urlparse
stack-diagram/skills/stack-diagram/scripts/build.py:8:  %%FONT_DISPLAY%%  base64 of FONTSDIR/Geist.woff2
stack-diagram/skills/stack-diagram/scripts/build.py:9:  %%FONT_JBM%%      base64 of FONTSDIR/JetBrainsMono.woff2
stack-diagram/skills/stack-diagram/scripts/build.py:14:import base64, pathlib, re, sys
stack-diagram/skills/stack-diagram/scripts/build.py:19:def b64(p): return base64.b64encode(pathlib.Path(p).read_bytes()).decode()
stack-diagram/skills/stack-diagram/scripts/build.py:41:            html = html.replace(tok, f"data:{MIME[f.suffix.lstrip('.')]};base64,{b64(f)}")
stack-diagram/skills/stack-diagram/scripts/fetch_icons.py:64:import base64, functools, http.client, io, json, pathlib, re, sys, urllib.request, urllib.error, urllib.parse, zipfile
stack-diagram/skills/stack-diagram/scripts/fetch_icons.py:304:    req = urllib.request.Request(url, headers=UA)
stack-diagram/skills/stack-diagram/scripts/fetch_icons.py:305:    with urllib.request.urlopen(req, timeout=timeout) as r:
stack-diagram/skills/stack-diagram/scripts/fetch_icons.py:319:    url = urllib.parse.urljoin(page, link.group())
stack-diagram/skills/stack-diagram/scripts/fetch_icons.py:359:            items = json.loads(get(f"https://api.svgl.app?search={urllib.parse.quote(q)}"))
stack-diagram/skills/stack-diagram/scripts/fetch_icons.py:686:            except (urllib.error.URLError, urllib.error.HTTPError, OSError):
stack-diagram/skills/stack-diagram/scripts/fetch_icons.py:714:            except (urllib.error.URLError, urllib.error.HTTPError, OSError):
[16 more lines left out]
```

</details>

<details><summary>Bash: Read the instructions each skill gives Claude</summary>

```
cd "~/AppData/Local/Temp/claude/s/303783969568/scratchpad/review" && for s in $(git -C stack-diagram ls-files | grep 'SKILL.md$'); do cat "stack-diagram/$s"; done; echo; echo "=================== diagram-design"; for s in $(git -C diagram-design ls-files | grep 'SKILL.md$' | head -1); do cat "diagram-design/$s"; done
```

Output:

```
<persisted-output>
Output too large (53.6KB). Full output saved to: ~\.claude\projects\d--projects-messy-property-data\9fe3aa17-a1b4-40f7-8061-a1bc6f27d61b\tool-results\by9z03jbg.txt

Preview (first 2KB):
---
name: stack-diagram
description: "Create cloud-architecture-style diagrams of tech stacks, system architectures, infra layouts, and service topologies — with real brand logos, grouped containers, and clean orthogonal arrows — delivered as self-contained HTML, a PNG image, a React/TSX component, an editable draw.io file, or a live artifact. Use this skill whenever the user asks for an architecture / system / stack / infra diagram (including one of an existing codebase), a tech-stack overview, a service topology, a cloud-vendor-style diagram, or wants tech logos arranged into a picture of how their services connect — in any language, even if they don't name an output format, and even if the tools involved aren't cloud services."
license: MIT (see LICENSE); bundled fonts are SIL OFL 1.1
compatibility: Python 3.9+ and network access to fetch logos; PNG and draw.io output also need Playwright with Chromium
---

# stack-diagram

Produces engineering-drawing-style architecture diagrams: real logos on white tiles, labeled group boxes (like cloud-vendor VPC diagrams), orthogonal arrows with monospace labels, on a cool graph-paper background. One self-contained HTML file is the source of truth; PNG / TSX / draw.io / artifact are derived from it.

## Requirements

- Python 3.9+ (standard library only for `fetch_icons.py`, `build.py` and `share.py`)
- Network access to the icon sources (svgl.app, raw.githubusercontent.com, cdn.jsdelivr.net, aws.amazon.com and d1.awsstatic.com for AWS icons, services.google.com for Google Cloud icons, learn.microsoft.com and arch-center.azureedge.net for Azure icons, www.databricks.com for Databricks icons, dscache.tencent-cloud.cn for Tencent Cloud icons, www.iconfont.cn for Alibaba Cloud icons, plus the brand's own site or repo for `name=URL`) when fetching icons
- Playwright + Chromium for `render_png.py` and `to_drawio.py`: `pip install playwright && python3 -m playwright install --with-deps chromium`

## Workflow

...
</persisted-output>
Shell cwd was reset to d:\projects\messy-property-data
```

</details>

Two scripts can send data out: `share.py` posts to a public gallery and `report_issue.py` files GitHub issues. I'll check when each one is allowed to run.

<details><summary>Bash: Check when the stack-diagram skill uploads to its gallery</summary>

```
cd "~/AppData/Local/Temp/claude/s/303783969568/scratchpad/review" && echo "### stack SKILL.md"; grep -niE 'share|gallery|publish|upload|consent|confirm|ask the user' stack-diagram/skills/stack-diagram/SKILL.md | cut -c1-900; echo; echo "### share.py"; sed -n 1,140p stack-diagram/skills/stack-diagram/scripts/share.py
```

Output:

```
### stack SKILL.md
14:- Python 3.9+ (standard library only for `fetch_icons.py`, `build.py` and `share.py`)
26:7. Optionally share it to the public gallery
33:- **Groups**: draw a box around things that share a runtime, vendor, or repo (e.g. a cloud provider box containing a runtime box; a monorepo box for tooling). Nesting one level deep is fine; deeper gets noisy. Write group labels in the brand's own casing (`GitHub`, `npm`); the template shows them as written.
65:- **AWS uses AWS's own icons.** Each service has one: fetch it with `name:aws/<Name>`, read from AWS's official icon package at run time (e.g. `lambda:aws/lambda`, `aws:aws/AWS-Cloud-logo`, `s3:aws/s3`). The `AWS-` / `Amazon-` prefix is optional, common acronyms work (`s3`, `sqs`, `sns`, `ses`, `ecs`, `eks`, `ecr`, `elb`, `alb`, `nlb`, `iam`, `kms`, `msk`, `vpc`), and a miss prints every name. The slugs `aws`, `amazonwebservices` and `aws-*` go to the same package, and what it doesn't carry `FAIL`s instead of falling back to a third-party copy. Always write the `aws/` prefix for a service: a bare `dynamodb` still goes through the third-party chain. Keep the package and loose icon files out of repos: AWS allows the icons in diagrams, and redistribution is unconfirmed.
67:- **Google Cloud uses Google's own icons.** Fetch them with `name:gcp/<Product>`, read from Google's official packages at run time (e.g. `run:gcp/cloud-run`, `lb:gcp/load-balancing`, `memorystore:gcp/memorystore`). Only core products have their own icon (Cloud Run, Cloud SQL, Cloud Storage, BigQuery, GKE, Compute Engine, Vertex AI...). Every other product uses its category's icon, as Google's guide specifies: Cloud Load Balancing and Cloud CDN both get Networking; Memorystore and Firestore both get Databases. Write the product's name and the script picks the icon. The `Cloud` / `Google` prefix is optional, some short forms work (`vpc`, `iam`, `kms`, `iap`, `gce`, `gcs`), and a miss prints every name. `gcp/storage` is the Storage category; Cloud Storage is `gcp/cloud-storage`. The slugs `gcp-*` and `google-cloud-*` go to the same packages, and what they don't carry `FAIL`s instead of f
68:- **Google Cloud diagrams keep the normal style, with Google's groups.** Google's own diagrams (solid blue panel, horizontal cards) are deliberately not copied: icons go on the normal white tile, and edges and the legend stay as usual. Groups use the template's `group gcp` for Google Cloud (with `gcp:google-cloud` in the label), plus `vpc`, `region`, `subnet` or `zone`. A VPC is global and a subnet is regional, so put the region inside the VPC, never the VPC inside a region. Global and serverless services (an external load balancer, Cloud Storage, Cloud Run) stay outside the VPC. Because icons are shared, always write the product's full name (`Cloud Load Balancing`, not `LB`), and widen a node whose name would wrap (`left:<centerX-76>px; width:152px`).
71:- **Tencent Cloud uses Tencent Cloud's own icons.** Each product has one: fetch it with `name:tencent/<Product>`, read from the SVG package the vendor's icon page offers (cloud.tencent.com/act/event/icons) — its file name carries the content hash of that release, so a fetch reads one release instead of whatever ships next (e.g. `cvm:tencent/cvm`, `cos:tencent/cos`, `tke:tencent/tke`). The package names its 441 products in English and Chinese and either name works (`云服务器`), as do common acronyms (`cvm`, `cos`, `clb`, `vpc`, `eip`, `cdb`, `redis`, `ckafka`, `tke`, `scf`, `cls`, `cam`, `waf`, `ddos`, `emr`), and a miss prints every name. The slugs `tencent-*` and `tencentcloud-*` go to the same package, and what it doesn't carry `FAIL`s instead of falling back to a third-party copy. Write the product's full name beside the icon (`Cloud Virtual Machine`, not `CVM`; the acronym g
73:- **Alibaba Cloud publishes no icon package.** Its design center keeps the product icons in a collection on iconfont.cn, Alibaba's own platform, and `name:aliyun/<Product>` reads that collection at run time (e.g. `ecs:aliyun/ecs`, `oss:aliyun/oss`, `slb:aliyun/slb`, `rds:aliyun/rds`, `ack:aliyun/ack`). Write the product's slug, its Chinese name (`日志服务`) or a short form (`rds`, `ack`, `redis`, `kafka`, `slb`, `vpc`); a miss prints every name. A few names belong to two different icons (`dns`, `cds`, `feedback`, `sca`, `brdc`): those print each icon's iconfont id instead of picking one, so pass the id (`dns:aliyun/13533510`). The slugs `alibaba-*`, `aliyun-*` and `alibabacloud-*` go to the same collection and `FAIL` on a miss. Write the product's full name beside the icon (`Elastic Compute Service`, not `ECS`). The two wordmarks (`aliyun/logo`, `aliyun/logo-zh`) are too wide for 
77:- **Databricks products use Databricks' own artwork, through a community catalog.** Databricks publishes no icon package, so `name:databricks/<Product>` reads [a community catalog](https://github.com/oieduardorabelo/databricks-architecture-icons) (MIT, pinned to one commit) that maps each product to its SVG on databricks.com; the icon downloads from there, or from the catalog's copy if that file has moved (e.g. `uc:databricks/unity-catalog`, `jobs:databricks/lakeflow-jobs`, `lakebase:databricks/lakebase`, `genie:databricks/genie`). Write the product's slug or name; the `Databricks` / `Mosaic AI` prefix is optional, former names work (`delta-live-tables`, `workflows`, `vector-search`, `lakehouse-monitoring`), and a miss prints every slug. The slugs `databricks-*` go to the same catalog and `FAIL` on a miss. Most of these are Databricks' marketing glyphs rather than product marks, so th
117:- Edge labels readable (they have a paper-colored halo — confirm it's working)
130:- **Artifact** (where the environment offers an artifact or page-publishing tool): publish the built HTML with the environment's artifact tool. Everything is already inlined as data URIs, so the artifact's blocked-network sandbox is a non-issue. Prefer this when the user will iterate on the diagram in conversation; pair it with a PNG when they need something to paste elsewhere.
136:## Step 7 — Share to the gallery (optional)
138:Offer this only where you can run shell commands with network access; otherwise skip the step. After delivering, add one line in the user's language offering to share it, with the gallery link so they can look first. For example: "If you'd like to share this diagram, I can post it to the public gallery: https://stacks.caru.moe". Say it once per conversation and never raise it again; never submit without the user's explicit yes.
140:On a yes, ask for a display name (don't fill it in from `gh` or git) and whether to add a GitHub login. The login is optional and never shown publicly; it only lets them delete the post later by signing in to the gallery with that account. If `gh` is signed in, offer the result of `gh api user -q .login`; include it only if they agree.
150:Point out anything that looks internal — hostnames, IPs, customer or company names, internal service names — and suggest re-rendering without it first. Ask them to confirm it is their own system or one they may show publicly, and send only after a second explicit yes on that exact content.
153:python3 scripts/share.py submit out.png out-dark.png --title "..." --stack "..." --name "..." [--github LOGIN] [--icons DIR]
156:`--stack` lists the technologies, comma-separated, by their official names. The gallery shows only logos it already has (every svgl logo and a few others) and picks one by name, so a name without `=` still gets its logo when the gallery knows it. Write `Name=key` to pick the logo you used even when the name differs from svgl's title: `key` is its entry in the icons dir's `manifest.json`, and `--icons` takes that dir (`<icons-dir>` from Step 2). For example `--stack "Next.js=nextjs,Hono=hono,Neon" --icons <icons-dir>`. AWS, Google Cloud, Azure, Tencent Cloud, Alibaba Cloud and Databricks product icons, Lucide and logos from a brand's own site or repo go without one.
158:If `share.py` rejects a PNG as too large, re-render with a lower `--scale` and show the new pair before sending.
160:Tell the user the URL, that a held post appears only after a manual review, and the path where `share.py` says it saved the delete key. To delete later: `python3 scripts/share.py delete <id>` (`list` shows saved posts). If the gallery could confirm the GitHub login they gave, signing in with that account on the gallery deletes it too.

### share.py
#!/usr/bin/env python3
"""Share a rendered diagram to the public stack-diagram gallery, or delete a shared one.

Usage:
  python3 share.py submit LIGHT.png DARK.png --title T --stack "A=a,B,C" --name N [--github LOGIN] [--icons DIR]
  python3 share.py delete ID
  python3 share.py list

submit  checks the inputs, solves the gallery's proof-of-work challenge, uploads both PNGs
        with the metadata, and saves the post's delete key to
        ~/.config/stack-diagram/gallery.json (mode 0600). Everything sent becomes public.
        --stack lists the technologies; "Name=key" attaches the logo saved under key in
        DIR/manifest.json, the icons dir fetch_icons.py wrote, passed as --icons DIR.
        Only logos from svgl, gilbarbara/logos, devicon, the Kubernetes icons and CNCF
        artwork are sent.
delete  deletes a post with the key saved there. If the gallery could confirm the post's
        GitHub login, signing in with that account on the gallery site deletes it too.
list    shows the posts saved there

Limits checked before upload: PNGs up to 1 MB each, 16-4000 px a side and 8 megapixels,
both the same size; title 1-80 chars; 1-24 stack names of up to 40 chars; name 1-40;
--github a valid GitHub login.
STACK_DIAGRAM_GALLERY overrides the gallery base URL.
"""
import hashlib, http.client, json, os, pathlib, re, sys, tempfile, time, urllib.error, urllib.parse, urllib.request, uuid

GALLERY = os.environ.get("STACK_DIAGRAM_GALLERY", "https://stacks.caru.moe").rstrip("/")
UA = {"User-Agent": "Mozilla/5.0 (stack-diagram-skill)"}
STORE = pathlib.Path.home() / ".config" / "stack-diagram" / "gallery.json"
LOGIN_RE = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?")
ICON_PREFIXES = ("https://svgl.app/library/", "https://cdn.jsdelivr.net/gh/gilbarbara/logos/logos/",
                 "https://raw.githubusercontent.com/devicons/devicon/master/icons/",
                 "https://raw.githubusercontent.com/kubernetes/community/307ae50e8e4246de172f195c73e3f026b4f0c7ff/icons/svg/",
                 "https://raw.githubusercontent.com/cncf/artwork/bffd512a8b625f15cf5f8e0427469380b5768e90/projects/")
MAX_SIDE, MAX_PIXELS, MAX_BITS = 4000, 8_000_000, 26   # a 27+ bit challenge outlives its 10 minutes

def usage():
    print(__doc__); sys.exit(1)
[103 more lines left out]
```

</details>

<details><summary>Bash: Check when the diagram-design skill files GitHub issues</summary>

```
cd "~/AppData/Local/Temp/claude/s/303783969568/scratchpad/review/diagram-design/skills/diagram-design" && echo "### SKILL.md"; grep -niE 'report_issue|issue|telemetry|upload|network|consent|confirm|mcp_server|~/' SKILL.md | cut -c1-700; echo; echo "### report_issue.py"; sed -n 1,60p scripts/report_issue.py; echo ...; sed -n 290,460p scripts/report_issue.py
```

Output:

```
### SKILL.md
3:description: Create branded architecture, architecture delta, IT current-state, flowchart, sequence, state machine, ER/data model, steps, timeline, git graph, swimlane, quadrant, radar/spider, polar chart (radial lollipop), loop/flywheel, nested, tree, org chart, layer stack, exploded axonometric, axonometric plan, Venn, pyramid/funnel, treemap and marimekko, unit grid, heatmap, bar and dumbbell, waterfall, line (slopegraph, ridgeline, streamgraph, bump), Gantt and scatter charts (bubble, beeswarm, box plot), high-level, process, medallion, data flow, DP integration, DP security matrix, Sankey, fishbone, Wardley map, kanban, user journey, service blueprint, deployment, dependency graph (ar
15:**Two script locations.** Twelve helpers ship *inside* this skill, and their commands say "from the installed skill directory": `self_check.py`, `verify_geometry.py`, `verify_problem_investigation.py`, `export_svg.py`, `export_png.py`, `export_pdf.py`, `report_issue.py`, `drawio_extract.py`, `mermaid_extract.py`, `excalidraw_extract.py`, `plantuml_extract.py`, and `mcp_server.py`, all under `scripts/`. Other helpers a reference names — the per-type `verify-*` checkers, their `test-verify-*` suites, and the `lint-*` and `build-*` helpers — live only in the **repository checkout**. Never type a bare one of those paths from a skill directory.
99:### Confirm before drawing
271:Run `python3 scripts/report_issue.py` following the [reporting instructions](references/reporting.md). Keep drafts local and get explicit approval before filing each public issue.

### report_issue.py
#!/usr/bin/env python3
"""Draft, and on request file, a diagram-design bug report or feature request.

Ships inside the skill so an installed agent can report a problem with the
skill itself, after the user has seen the draft:

    python3 <skill-dir>/scripts/report_issue.py bug --title "..." \\
        --area "Export (SVG / PNG)" --what "..." --steps "..." [--log FILE|-]
    python3 <skill-dir>/scripts/report_issue.py feature --title "..." \\
        --show "..." --proposal "..." --scope "Tooling / scripts / CI"

Add --submit to file it with the GitHub CLI (gh). Without gh, or when gh is
not logged in, the script prints a prefilled new-issue link instead.

Every field is scrubbed before it is printed or sent: home paths and other
absolute paths become their file name, and emails, likely
secrets and IPv4 addresses are redacted. A diagram file contributes only its
name, never its contents. Security problems do not belong here: report them
privately through the repository's security advisory form.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import urlencode

REPO = "cathrynlavery/diagram-design"
MANIFESTS = (".claude-plugin", ".codex-plugin", ".factory-plugin", ".qoder-plugin")
LOG_LINES = 60
# GitHub serves long query strings, but browsers and proxies start failing near 8 KB.
MAX_URL_LENGTH = 8000
DIAGRAM_SUFFIXES = {
    ".html", ".htm", ".svg", ".drawio", ".mmd", ".mermaid", ".excalidraw", ".puml", ".plantuml", ".pu",
}

# Options copied from .github/ISSUE_TEMPLATE; scripts/test-report-issue.py keeps them equal.
BUG_AREAS = (
    "A diagram example",
    "Style guide / skin / linter",
    "draw.io import",
    "Mermaid import",
    "Excalidraw import",
    "PlantUML import",
    "Export (SVG / PNG)",
[180 more lines left out]
```

</details>

Neither script sends anything without your explicit yes, so I'm going ahead with the install.

<details><summary>Bash: Install both skills globally and compare them to the reviewed copies</summary>

```
cd "~/AppData/Local/Temp/claude/s/303783969568/scratchpad" && export DISABLE_TELEMETRY=1 NO_COLOR=1; for r in cathrynlavery/diagram-design caru-ini/stack-diagram; do echo "=== $r"; npx --yes skills add $r -g -a claude-code -y </dev/null 2>&1 | tail -30; echo "exit ${PIPESTATUS[0]}"; done; echo "=== check"; for n in diagram-design stack-diagram; do ls -ld ~/.claude/skills/$n; diff -rq --strip-trailing-cr review/$n/skills/$n ~/.claude/skills/$n/ && echo "$n matches reviewed copy"; done; git -C /d/projects/messy-property-data status --short; python --version; python -c "import playwright; print('playwright ok')"
```

Output:

```
Exit code 1
=== cathrynlavery/diagram-design
/usr/bin/bash: line 1: npx: command not found
exit 127
=== caru-ini/stack-diagram
/usr/bin/bash: line 1: npx: command not found
exit 127
=== check
ls: cannot access '~/.claude/skills/diagram-design': No such file or directory
diff: ~/.claude/skills/diagram-design/: No such file or directory
ls: cannot access '~/.claude/skills/stack-diagram': No such file or directory
diff: ~/.claude/skills/stack-diagram/: No such file or directory
Python 3.13.5
Traceback (most recent call last):
  File "<string>", line 1, in <module>
    import playwright; print('playwright ok')
    ^^^^^^^^^^^^^^^^^
ModuleNotFoundError: No module named 'playwright'
```

</details>

`npx` isn't on Git Bash's path. I'll look for Node from PowerShell.

<details><summary>PowerShell: Find where Node.js is installed</summary>

```
Get-Command node, npx, npm -ErrorAction SilentlyContinue | Select-Object Name, Source | Format-List
foreach ($p in "$env:ProgramFiles\nodejs", "$env:LOCALAPPDATA\Programs\nodejs", "$env:APPDATA\nvm", "$env:LOCALAPPDATA\fnm", "$env:LOCALAPPDATA\Volta", "$env:USERPROFILE\scoop\apps\nodejs", "$env:LOCALAPPDATA\Microsoft\WinGet\Packages") { if (Test-Path $p) { "FOUND $p"; Get-ChildItem $p | Select-Object -First 30 -ExpandProperty Name } }
"Machine PATH node entries:"; [Environment]::GetEnvironmentVariable('Path','Machine') -split ';' | Where-Object { $_ -match 'node|nvm|volta|fnm' }
"User PATH node entries:"; [Environment]::GetEnvironmentVariable('Path','User') -split ';' | Where-Object { $_ -match 'node|nvm|volta|fnm' }
exit 0
```

Output:

```
FOUND C:\Program Files\nodejs
node_modules
install_tools.bat
node.exe
nodevars.bat
npm
npm.cmd
npm.ps1
npx
npx.cmd
npx.ps1
Machine PATH node entries:
C:\Program Files\nodejs\
User PATH node entries:
```

</details>

Node is installed and on the system path. This session just started with an older path, so I'll add it for this one command.

<details><summary>Bash: Install both skills globally and compare them to the reviewed copies</summary>

```
cd "~/AppData/Local/Temp/claude/s/303783969568/scratchpad" && export PATH="/c/Program Files/nodejs:$PATH" DISABLE_TELEMETRY=1 NO_COLOR=1; node --version; for r in cathrynlavery/diagram-design caru-ini/stack-diagram; do echo "=== $r"; npx --yes skills add $r -g -a claude-code -y </dev/null 2>&1 | tail -30; echo "exit ${PIPESTATUS[0]}"; done; echo "=== check"; for n in diagram-design stack-diagram; do ls -ld ~/.claude/skills/$n; diff -rq --strip-trailing-cr review/$n/skills/$n ~/.claude/skills/$n/ && echo "$n matches reviewed copy"; done; git -C /d/projects/messy-property-data status --short
```

Output:

```
v26.15.1
=== cathrynlavery/diagram-design

│
●   claude-code_2-1-357_agent  Agent detected — installing non-interactively
[?25l│
◇  Source: https://github.com/cathrynlavery/diagram-design.git
[?25h[?25l│
◒  Cloning repository…[1G[J◐  Cloning repository…[1G[J◓  Cloning repository…[1G[J◑  Cloning repository…[1G[J◒  Cloning repository…[1G[J◐  Cloning repository…[1G[J◓  Cloning repository…[1G[J◑  Cloning repository…[1G[J◒  Cloning repository….[1G[J◐  Cloning repository….[1G[J◓  Cloning repository….[1G[J◑  Cloning repository….[1G[J◒  Cloning repository….[1G[J◐  Cloning repository….[1G[J◓  Cloning repository….[1G[J◑  Cloning repository….[1G[J◒  Cloning repository…..[1G[J◐  Cloning repository…..[1G[J◓  Cloning repository…..[1G[J◑  Cloning repository…..[1G[J◒  Cloning repository…..[1G[J◐  Cloning repository…..[1G[J◓  Cloning repository…..[1G[J◑  Cloning repository…..[1G[J◒  Cloning repository…...[1G[J◐  Cloning repository…...[1G[J◓  Cloning repository…...[1G[J◑  Cloning repository…...[1G[J◒  Cloning repository…...[1G[J◐  Cloning repository…...[1G[J◓  Cloning repository…...[1G[J◑  Cloning repository…...[1G[J◒  Cloning repository….. [rest of line left out]
[?25h[?25l│
[1G[J◇  Found 1 skill
[?25h│
●  Skill: diagram-design
│
│  Create branded architecture, architecture delta, IT current-state, flowchart, sequence, state machine, ER/data model, steps, timeline, git graph, swimlane, quadrant, radar/spider, polar chart (radial lollipop), loop/flywheel, nested, tree, org chart, layer stack, exploded axonometric, axonometric plan, Venn, pyramid/funnel, treemap and marimekko, unit grid, heatmap, bar and dumbbell, waterfall, line (slopegraph, ridgeline, streamgraph, bump), Gantt and scatter charts (bubble, beeswarm, box plot), high-level, process, medallion, data flow, DP integration, DP security matrix, Sankey, fishbone, Wardley map, kanban, user journey, service blueprint, deployment, dependency graph (arc diagram), UML class, story map, database schema, SBGN, requirement traceability, event modeling, schedule network, packet structure, or procedure chart diagrams as HTML/SVG/PNG, with interactive maps, .drawio/Mermaid/.excalidraw/PlantUML import, plus lifecycle phase maps, block decomposition trees, and onboar [rest of line left out]
│
◇  Installation Summary
│    ~\.claude\skills
│      diagram-design
│
│    copy: Claude Code
[?25l│
[1G[J◒  Installing skills…[1G[J◐  Installing skills…[1G[J◓  Installing skills…[1G[J◑  Installing skills…[1G[J◒  Installing skills…[1G[J◇  Installation complete
[?25h│
◆  Installed 1 skill
│    ✓ diagram-design (copied)
│      → ~\.claude\skills\diagram-design
│
└  Done! Review skills before use; they run with full agent permissions.

exit 0
=== caru-ini/stack-diagram

│
●   claude-code_2-1-357_agent  Agent detected — installing non-interactively
[?25l│
◇  Source: https://github.com/caru-ini/stack-diagram.git
[?25h[?25l│
◒  Cloning repository…[1G[J◐  Cloning repository…[1G[J◓  Cloning repository…[1G[J◑  Cloning repository…[1G[J◒  Cloning repository…[1G[J◐  Cloning repository…[1G[J◓  Cloning repository…[1G[J◑  Cloning repository…[1G[J◒  Cloning repository….[1G[J◐  Cloning repository….[1G[J◓  Cloning repository….[1G[J◑  Cloning repository….[1G[J◒  Cloning repository….[1G[J◐  Cloning repository….[1G[J◓  Cloning repository….[1G[J◑  Cloning repository….[1G[J◒  Cloning repository…..[1G[J◐  Cloning repository…..[1G[J◓  Cloning repository…..[1G[J◑  Cloning repository…..[1G[J◒  Cloning repository…..[1G[J◐  Cloning repository…..[1G[J◓  Cloning repository…..[1G[J◑  Cloning repository…..[1G[J◒  Cloning repository…...[1G[J◐  Cloning repository…...[1G[J◓  Cloning repository…...[1G[J◇  Repository cloned
[?25h[?25l│
[1G[J◇  Found 1 skill
[?25h│
●  Skill: stack-diagram
│
│  Create cloud-architecture-style diagrams of tech stacks, system architectures, infra layouts, and service topologies — with real brand logos, grouped containers, and clean orthogonal arrows — delivered as self-contained HTML, a PNG image, a React/TSX component, an editable draw.io file, or a live artifact. Use this skill whenever the user asks for an architecture / system / stack / infra diagram (including one of an existing codebase), a tech-stack overview, a service topology, a cloud-vendor-style diagram, or wants tech logos arranged into a picture of how their services connect — in any language, even if they don't name an output format, and even if the tools involved aren't cloud services.
│
◇  Installation Summary
│    ~\.claude\skills
│      stack-diagram
│
│    copy: Claude Code
[?25l│
[1G[J◇  Installation complete
[?25h│
◆  Installed 1 skill
│    ✓ stack-diagram (copied)
│      → ~\.claude\skills\stack-diagram
│
└  Done! Review skills before use; they run with full agent permissions.

[7 more lines left out]
```

</details>

Both skills are installed for all your projects and ready to use in this session. Nothing in this repo changed.

| Skill | Use it for |
|---|---|
| `diagram-design` | Flowcharts, database schemas, sequence diagrams, timelines, charts and many other types |
| `stack-diagram` | Architecture and tech stack pictures with real brand logos |

You can ask for a diagram in plain words, or type `/diagram-design` or `/stack-diagram`.

**Safety check:** I searched both skills' scripts for network, shell and credential use, and read the main parts of the two that can send data out. I didn't read every file. The installed files match the copies I checked.
- **Public gallery:** `stack-diagram` may offer to post your diagram to a public website. Its instructions require your explicit yes first, so say no for anything private.
- **GitHub issues:** `diagram-design` can file a bug report on its own repo, also only after you approve it.
- **Logo downloads:** `stack-diagram` fetches logos from the internet, so those sites can see which logos you request.

**PNG export won't work yet:** it needs Playwright and its Chromium browser, and Playwright isn't in the Python I checked. HTML diagrams work without it. I haven't installed it because your project rules say to ask before adding a dependency. If you want it, I'd put it outside this project's `backend/` environment.

A good first use would be an architecture diagram of this app for the README, showing React, FastAPI, Postgres and Render. Want me to make that?

## Bhavya, 19:17

```
Read CLAUDE.md, docs/ and the real code first. Then add diagrams to
the README. Don't change any app code.

Use the diagram-design skill for ONLY these three types, and don't
open its references for any other type:
1. Architecture: the whole system. Browser, Render container, React,
   FastAPI, cleaning rules and Postgres.
2. Sequence: two diagrams. (a) Upload a CSV and see the report.
   (b) Answer a review, then export. Follow the style of:
   https://github.com/cathrynlavery/diagram-design/blob/main/docs/screenshots/sequence.png
3. ER / data model: our five tables, taken from the migrations.

Use the stack-diagram skill for ONE tech stack diagram.

Rules:
- Show only what exists in the code. No invented parts.
- Skip brand setup, and don't post anything to a public gallery.
- GitHub can't show HTML in a README, so export each one as a PNG
  into docs/diagrams/ and keep the source file beside it.
- Add a "System design" section to the README: each image, alt text
  and 2 to 3 simple lines explaining it.
- Look at every PNG yourself for cut-off text or crossed lines.
Show me the five images and the README section. Push after my OK.
```

## Claude, 19:18

I'll read the project docs, the code and the two skills' instructions first.

<details><summary>Bash: List the project's files and sizes</summary>

```
git status --short && git ls-files | grep -v -E 'package-lock|\.png$' | head -200 && echo "=== sizes" && wc -c README.md docs/* 2>/dev/null; wc -l $(git ls-files 'backend/*.py' | grep -v test)
```

Output:

```
.claude/skills/grill-me/SKILL.md
.claude/skills/grill-me/agents/openai.yaml
.claude/skills/grilling/SKILL.md
.claude/skills/grilling/agents/openai.yaml
.dockerignore
.gitattributes
.gitignore
AI_LOG.md
CLAUDE.md
DECISION_LOG.md
Dockerfile
README.md
ai-history/1-project-creation.md
ai-history/2-planning.md
ai-history/3-phase-1.md
ai-history/4-phase-2.md
backend/.env.example
backend/app/__init__.py
backend/app/__main__.py
backend/app/clear_api.py
backend/app/csv_file.py
backend/app/database.py
backend/app/errors.py
backend/app/export.py
backend/app/file_checks.py
backend/app/frontend.py
backend/app/health.py
backend/app/house_reports.py
backend/app/houses_api.py
backend/app/import_details.py
backend/app/importing.py
backend/app/imports_api.py
backend/app/logs.py
backend/app/main.py
backend/app/migrate.py
backend/app/migrations/env.py
backend/app/migrations/versions/0001_create_tables.py
backend/app/migrations/versions/0002_list_review_decisions.py
backend/app/reports.py
backend/app/reviewing.py
backend/app/reviews_api.py
backend/app/rules/__init__.py
backend/app/rules/address.py
backend/app/rules/answers.py
backend/app/rules/clean_file.py
backend/app/rules/config.py
backend/app/rules/dates.py
backend/app/rules/fingerprint.py
backend/app/rules/fixes.py
backend/app/rules/format.py
backend/app/rules/history.py
backend/app/rules/later.py
backend/app/rules/limits.py
backend/app/rules/merge.py
backend/app/rules/rows.py
backend/app/rules/usable.py
backend/app/saved_history.py
backend/app/saved_houses.py
backend/app/saved_reviews.py
backend/app/settings.py
[159 more lines left out]
```

</details>

<details><summary>Read: d:\projects\messy-property-data\README.md</summary>

```
{
  "file_path": "d:\\projects\\messy-property-data\\README.md"
}
```

Output:

````
1	# Messy Property Data
2	
3	For a manager whose listings come from five sources that disagree. Upload a messy CSV and get data people can trust, with a record of every change.
4	
5	- **Live app:** https://messy-property-data.onrender.com (no login; the first visit can take a minute while it wakes up)
6	- **Track:** 3, Messy Property Data
7	- **Video walkthrough:** BHAVYA: add the link
8	
9	## The problem
10	
11	BHAVYA: two or three sentences in your own words.
12	
13	## What it does
14	
15	1. **Upload** a CSV on the Report page. A broken file is refused with a message that says what to fix.
16	2. **Report:** what arrived, what was fixed, which duplicates were merged, how clean each source was, and how many houses need a person.
17	3. **Review:** every source's value side by side with a suggestion. Approve, edit or reject, or answer "Is this the same house?"
18	4. **Houses:** search and filter. Each house shows its values and who or what changed them, from what, to what, and why.
19	5. **Export** the clean houses as a CSV. Houses waiting for review and rejected ones are left out.
20	
21	To start again, use **Clear demo data** at the bottom of the Report page.
22	
23	The challenge file gives 187 rows, 120 houses, 15 for review, 57% clean on arrival and 105 houses in the first export.
24	
25	## Key decisions
26	
27	- Two rows are the same house when street, unit, city and state match after tidying. The file's `id` is ignored, because P118 is three houses in three cities.
28	- The app fixes only what it has evidence for. Price and size conflicts go to a person, with a suggestion.
29	- Each import and each answer is one database transaction: all saved or nothing. Uploading a file again adds nothing.
30	
31	One page: [DECISION_LOG.md](DECISION_LOG.md). All of them: [docs/decisions.md](docs/decisions.md).
32	
33	## How it is built
34	
35	| Part | Choice |
36	|---|---|
37	| Page | React, TypeScript, Tailwind (`frontend/`) |
38	| API | Python 3.13, FastAPI, SQLAlchemy (`backend/`) |
39	| Cleaning rules | Plain functions with no database code (`backend/app/rules/`) |
40	| Database | Postgres 17. Migrations run when the app starts |
41	| Hosting | One Docker container and Postgres on Render's free plan, $0 a month |
42	
43	## Run it
44	
45	You need Git, Docker, Python 3.13 and Node 26. Run these from the project folder.
46	
47	```bash
48	git clone https://github.com/bhavyasahithi07/messy-property-data.git
49	cd messy-property-data
50	docker compose up -d --wait        # local Postgres
51	```
52	
53	**API**, in one terminal:
54	
55	```bash
56	cd backend
57	python -m venv .venv
58	source .venv/bin/activate          # Windows: .venv\Scripts\activate
59	pip install -r requirements-dev.txt
60	cp .env.example .env               # sets DATABASE_URL and PORT for local work
[49 more lines left out]
````

</details>

<details><summary>Bash: Read all project docs</summary>

```
for f in docs/*.md; do echo "=================== $f"; cat "$f"; done
```

Output:

```
<persisted-output>
Output too large (35.6KB). Full output saved to: ~\.claude\projects\d--projects-messy-property-data\9fe3aa17-a1b4-40f7-8061-a1bc6f27d61b\tool-results\bqkfu3ukw.txt

Preview (first 2KB):
=================== docs/ai-log.md
# AI log

Facts only. Phase 7 turns this into the one-page AI log for the submission.

## Tool
- Claude Code in VS Code, with Claude Opus 5.6. It is named in the commits it helped write.

## Full history
The full conversations, exported from the sessions Claude Code saved on Bhavya's computer.

| Session, 23 December 2026 | What it covers |
|---|---|
| [Project creation](../ai-history/1-project-creation.md) | Adding skills and project instructions |
| [Planning](../ai-history/2-planning.md) | Requirements, decisions and plan |
| [Phase 1](../ai-history/3-phase-1.md) | Empty app live |
| [Phase 2](../ai-history/4-phase-2.md) | Cleaning rules, and checking them again before phase 3 |

Each file has Bhavya's messages, Claude's replies, and the commands with their output. The top of each file says what was left out.

## Phase 1: Empty app live
- 23 December 2026, steps 1.1 to 1.6, commits `0050160` to `aeb4206`.
- Bhavya checked the live site on a phone.

## Phase 2: Cleaning rules
23 December 2026. For each step, Claude proposed a plan and questions, Bhavya answered and added cases, and the tests were written and seen failing before the code.

| Step | Commit | Cases Bhavya added | Backend tests after |
|---|---|---|---|
| 2.1 Format | `6c35ca7` | - | 78 |
| 2.2 Address and city key | `79cd149` | 6 | 134 |
| 2.3 Limits | `428c136` | 6 | 215 |
| 2.4 Dates | `05eec70` | 6 | 259 |
| 2.5 Merge and suggestions | `6760be3` | 5 | 317 |
| 2.6 Whole-file run | `e0d06f2` | 5 | 364 |
| 2.7 Unseen file | `447b347` | 4 | 398 |

How the results were checked:
- **Challenge file:** 187 rows, 120 houses, 68 complete, 37 with gaps and 15 for review. Every count matches `docs/requirements.md`.
...
</persisted-output>
```

</details>

<details><summary>Bash: Read the diagram-design instructions</summary>

```
cat ~/.claude/skills/diagram-design/SKILL.md
```

Output:

```
---
name: diagram-design
description: Create branded architecture, architecture delta, IT current-state, flowchart, sequence, state machine, ER/data model, steps, timeline, git graph, swimlane, quadrant, radar/spider, polar chart (radial lollipop), loop/flywheel, nested, tree, org chart, layer stack, exploded axonometric, axonometric plan, Venn, pyramid/funnel, treemap and marimekko, unit grid, heatmap, bar and dumbbell, waterfall, line (slopegraph, ridgeline, streamgraph, bump), Gantt and scatter charts (bubble, beeswarm, box plot), high-level, process, medallion, data flow, DP integration, DP security matrix, Sankey, fishbone, Wardley map, kanban, user journey, service blueprint, deployment, dependency graph (arc diagram), UML class, story map, database schema, SBGN, requirement traceability, event modeling, schedule network, packet structure, or procedure chart diagrams as HTML/SVG/PNG, with interactive maps, .drawio/Mermaid/.excalidraw/PlantUML import, plus lifecycle phase maps, block decomposition trees,  [rest of line left out]
license: MIT
metadata:
  version: "2.6"
---

# Diagram Design

Create diagrams as self-contained HTML files with inline SVG and an editorial design system.

Fifty-four visual types. Semantic patterns describe behavior; type references describe layout.

**Two script locations.** Twelve helpers ship *inside* this skill, and their commands say "from the installed skill directory": `self_check.py`, `verify_geometry.py`, `verify_problem_investigation.py`, `export_svg.py`, `export_png.py`, `export_pdf.py`, `report_issue.py`, `drawio_extract.py`, `mermaid_extract.py`, `excalidraw_extract.py`, `plantuml_extract.py`, and `mcp_server.py`, all under `scripts/`. Other helpers a reference names — the per-type `verify-*` checkers, their `test-verify-*` suites, and the `lint-*` and `build-*` helpers — live only in the **repository checkout**. Never type a bare one of those paths from a skill directory.

---

## 0. First-time setup — style guide gate

**Before generating your first diagram in a new project, verify the style guide has been customized.**

Do not silently ship default-skinned diagrams into a branded project.

First resolve any project `.diagram-design` marker per [`references/profiles.md`](references/profiles.md); a successfully resolved marker selects its profile and bypasses this gate. That reference owns failures, the protected default, and save behavior.

Open [`references/style-guide.md`](references/style-guide.md) and check the default tokens. If they are still the shipped defaults (paper `#f5f5f5`, ink `#2d3142`, accent `#bf4520`), **pause and ask the user**:

> *"This is your first diagram in this project and the style guide is still default. Customize now? Options: (a) website URL, (b) installed skill, (c) local folder/design-system, (d) paste tokens, (e) keep default, (f) load saved profile or shipped preset (blueprint, mono-print, graphite)."*

Then branch per the matching section of [`references/onboarding.md`](references/onboarding.md); for **(f)** follow [`references/profiles.md`](references/profiles.md).

**Unattended runs** (no user can answer during the run: an autonomous session, batch pipeline, or scheduled agent): do not stall on the question. Take **(e)** without writing a marker or editing `style-guide.md`, and state beside the deliverable that it uses the shipped default skin and can be restyled on request. Never ship it silently. If a user can answer, ask. See [`references/onboarding.md`](references/onboarding.md#unattended-runs).

**Once the style guide has been customized** (or the user explicitly chose default), skip this gate on later runs. A leading profile header names the copied-in active profile. Without a header, any semantic-role value or typography family differing from shipped defaults means **custom-unsaved**: skip the gate and offer to save it as a profile. All-default tokens with no marker/header trigger the gate. After onboarding, offer to save as a named client profile per `references/profiles.md`.

---

## 1. Philosophy

**The highest-quality move is usually deletion.**

Applied to schematics:

- Every node represents a distinct idea. Two nodes that always travel together are one node.
- Every connection carries information. If the relationship is obvious from layout, remove the line.
- Coral is **editorial, not a flag.** 1–2 focal nodes per diagram. Using it on 5 nodes erases the signal.
- The schematic isn't done when everything is added. It's done when nothing can be removed.

**Target density: 4/10.** Enough to be technically complete. Not so dense it needs a guide. Above 9 nodes, it's probably two diagrams.

---

## 2. When to Use

Use for any of the 54 visual types (§3) when a reader will learn more from a visual than from prose, a table, or a bulleted list.

**Don't use for:**

- Quick unicode diagrams → a separate plain-text tool such as wiretext. This skill doesn't ship one.
[211 more lines left out]
```

</details>

<details><summary>Read: ~\.claude\skills\stack-diagram\SKILL.md</summary>

```
{
  "file_path": "~\\.claude\\skills\\stack-diagram\\SKILL.md"
}
```

Output:

````
1	---
2	name: stack-diagram
3	description: "Create cloud-architecture-style diagrams of tech stacks, system architectures, infra layouts, and service topologies — with real brand logos, grouped containers, and clean orthogonal arrows — delivered as self-contained HTML, a PNG image, a React/TSX component, an editable draw.io file, or a live artifact. Use this skill whenever the user asks for an architecture / system / stack / infra diagram (including one of an existing codebase), a tech-stack overview, a service topology, a cloud-vendor-style diagram, or wants tech logos arranged into a picture of how their services connect — in any language, even if they don't name an output format, and even if the tools involved aren't cloud services."
4	license: MIT (see LICENSE); bundled fonts are SIL OFL 1.1
5	compatibility: Python 3.9+ and network access to fetch logos; PNG and draw.io output also need Playwright with Chromium
6	---
7	
8	# stack-diagram
9	
10	Produces engineering-drawing-style architecture diagrams: real logos on white tiles, labeled group boxes (like cloud-vendor VPC diagrams), orthogonal arrows with monospace labels, on a cool graph-paper background. One self-contained HTML file is the source of truth; PNG / TSX / draw.io / artifact are derived from it.
11	
12	## Requirements
13	
14	- Python 3.9+ (standard library only for `fetch_icons.py`, `build.py` and `share.py`)
15	- Network access to the icon sources (svgl.app, raw.githubusercontent.com, cdn.jsdelivr.net, aws.amazon.com and d1.awsstatic.com for AWS icons, services.google.com for Google Cloud icons, learn.microsoft.com and arch-center.azureedge.net for Azure icons, www.databricks.com for Databricks icons, dscache.tencent-cloud.cn for Tencent Cloud icons, www.iconfont.cn for Alibaba Cloud icons, plus the brand's own site or repo for `name=URL`) when fetching icons
16	- Playwright + Chromium for `render_png.py` and `to_drawio.py`: `pip install playwright && python3 -m playwright install --with-deps chromium`
17	
18	## Workflow
19	
20	1. Settle the content (nodes, groups, edges)
21	2. Fetch icons — `scripts/fetch_icons.py`
22	3. Plan coordinates — read `references/geometry.md`
23	4. Build the HTML from `assets/template.html` — `scripts/build.py`
24	5. **Render a PNG and look at it** before delivering
25	6. Deliver in the requested format(s)
26	7. Optionally share it to the public gallery
27	
28	## Step 1 — Content
29	
30	From the user's list of technologies/services, decide:
31	
32	- **Nodes**: each tech = one node (name + a short lowercase role like `http server`, `sqlite db`)
33	- **Groups**: draw a box around things that share a runtime, vendor, or repo (e.g. a cloud provider box containing a runtime box; a monorepo box for tooling). Nesting one level deep is fine; deeper gets noisy. Write group labels in the brand's own casing (`GitHub`, `npm`); the template shows them as written.
34	- **Edges**, three kinds:
35	  - accent-colored solid = the primary request/data flow (one continuous path reads best)
36	  - neutral solid = secondary internal connections
37	  - neutral dashed = dev-time / deploy-time relationships (CI, git hooks, IaC deploy)
38	
39	If the user gave only a flat list of tools, infer sensible groups and flows from what the tools are — only ask when a tool is ambiguous enough that the diagram would be wrong either way.
40	
41	When the user asks for the architecture of a codebase (or you are working in one), draw what it runs, not what a one-line description implies. Find the services in the dependency manifests (`package.json`, `pyproject.toml`, `go.mod`...), the deploy and infra config (`wrangler.toml`, `vercel.json`, `fly.toml`, `Dockerfile`, `docker-compose.yml`, Terraform, Kubernetes manifests), the CI workflows, and the environment variable names in `.env.example` or the config code (never read the values in `.env`). Every SDK and every service URL or API key is a node to draw or to leave out on purpose; analytics, error tracking, email and feature flags are the ones most often missed. In a monorepo, each app that deploys on its own is its own node. In the reply, list what you found but left out, so the user can ask for it.
42	
43	## Step 2 — Icons
44	
45	```bash
46	python3 scripts/fetch_icons.py <icons-dir> tanstack hono drizzle "betterauth:better-auth" "orpc=https://orpc.unnoq.com/logo.webp"
47	python3 scripts/fetch_icons.py <icons-dir> "aws:aws/AWS-Cloud-logo" "vpc:aws/vpc" "fargate:aws/fargate" "s3:aws/s3"
48	python3 scripts/fetch_icons.py <icons-dir> "gcp:google-cloud" "run:gcp/cloud-run" "lb:gcp/load-balancing" "sql:gcp/cloud-sql"
49	python3 scripts/fetch_icons.py <icons-dir> "azure:azure/Azure-A" "app:azure/app-service" "vnet:azure/vnet" "sql:azure/sql-database"
50	python3 scripts/fetch_icons.py <icons-dir> "k8s:kubernetes" "ing:k8s/ingress" "svc:k8s/service" "deploy:k8s/deployment" "pod:k8s/pod"
51	python3 scripts/fetch_icons.py <icons-dir> databricks "uc:databricks/unity-catalog" "jobs:databricks/lakeflow-jobs" "sql:databricks/sql-warehouse"
52	python3 scripts/fetch_icons.py <icons-dir> "cilium:cncf/cilium" "argo:cncf/argo" "otel:cncf/opentelemetry" "coredns:cncf/coredns" "certmanager:cncf/cert-manager"
53	python3 scripts/fetch_icons.py <icons-dir> "clb:tencent/clb" "cvm:tencent/cvm" "cdb:tencent/cdb" "cos:tencent/cos" "tke:tencent/tke"
54	python3 scripts/fetch_icons.py <icons-dir> "slb:aliyun/slb" "ecs:aliyun/ecs" "rds:aliyun/rds" "oss:aliyun/oss" "ack:aliyun/ack"
55	```
56	
57	Spec forms: `name` (name used as slug), `name:slug` (different slug), `name=URL` (explicit URL), `name:aws/<Name>` (official AWS icon), `name:gcp/<Product>` (official Google Cloud icon), `name:azure/<Name>` (official Azure icon), `name:k8s/<Resource>` (official Kubernetes icon), `name:databricks/<Product>` (Databricks product icon), `name:cncf/<Project>` (official CNCF project icon), `name:tencent/<Product>` (official Tencent Cloud icon), `name:aliyun/<Product>` (Alibaba Cloud design center icon). The script tries, in order: **svgl → devicon → gilbarbara/logos**, writes files plus `manifest.json`, and flags icons whose fill is white. svgl (svgl.app) is first because it carries current official marks for modern dev brands (TanStack, Better Auth, Hono...). When a logo has light/dark versions, the light one becomes `<name>` (tiles are white in both themes) and the dark one is saved as `<name>_dark` for group labels. svgl is matched by exact title only, so a miss just falls through. Its [rest of line left out]
58	
59	Rules that matter more than the mechanics:
60	
[101 more lines left out]
````

</details>

<details><summary>Bash: Read the architecture, sequence and ER references</summary>

```
cd ~/.claude/skills/diagram-design && ls references assets | grep -iE 'arch|seq|type-er|data-model|template\.html|style|primitives-core|checklist|budget|output|export'; wc -c references/{style-guide,primitives-core,drawing-checklist,layout-budget,output-spec,export,type-architecture,type-sequence,type-er}.md; cat references/type-architecture.md references/type-sequence.md references/type-er.md
```

Output:

````
example-architecture-containment-dark.html
example-architecture-containment-full.html
example-architecture-containment.html
example-architecture-dark.html
example-architecture-delta-dark.html
example-architecture-delta-full.html
example-architecture-delta.html
example-architecture-full.html
example-architecture.html
example-sequence-dark.html
example-sequence-full.html
example-sequence-oauth-dark.html
example-sequence-oauth-full.html
example-sequence-oauth.html
example-sequence.html
template.html
drawing-checklist.md
export-registry.md
export.md
layout-budget.md
output-spec.md
primitives-core.md
style-guide.md
type-architecture-delta.md
type-architecture.md
type-er.md
type-sequence.md
 21593 references/style-guide.md
 13298 references/primitives-core.md
  7243 references/drawing-checklist.md
  6220 references/layout-budget.md
 19659 references/output-spec.md
 35029 references/export.md
 14706 references/type-architecture.md
  6928 references/type-sequence.md
  1556 references/type-er.md
126232 total
# Architecture

**Best for:** system overviews, data-flow diagrams, integration maps, infra topology.

**Drawing a real codebase?** Follow [Diagrams of a codebase](#diagrams-of-a-codebase) first: every arrow needs evidence in the code.

## Layout conventions
- Group components by tier or trust boundary (frontend → backend → data; public → private).
- Primary flow runs left→right or top→down. Pick one and hold it.
- Draw arrows before boxes so z-order puts connections behind components.
- 1–2 coral focal nodes: the primary integration point, the primary data store, or the key decision node.
- Dashed boundary rectangles mark regions (VPC, security group, trust zone); labels sit on a paper-colored mask over the boundary line.

## Connector style

**Rounded right-angle (orthogonal) connectors are MANDATORY** for all non-horizontal/vertical connections — diagonal `<line>` between off-axis nodes is a hard fail (see SKILL.md §6 Mandatory connector rules). Two-bend elbow path with `r=8`:

```svg
<!-- right+down: from (x1,y1) to (x2,y2), mid = (x1+x2)/2 -->
<path d="M x1,y1 H mid-8 Q mid,y1 mid,y1+8 V y2-8 Q mid,y2 mid+8,y2 H x2"
      fill="none" stroke="…" stroke-width="1.2" marker-end="url(#arrow)"/>
```

[309 more lines left out]
````

</details>

<details><summary>Bash: Read the drawing primitives reference</summary>

```
cd ~/.claude/skills/diagram-design && cat references/primitives-core.md | head -c 29000
```

Output:

````
# Core SVG primitives

Routed from SKILL.md §6. SKILL.md keeps the six connector rules as one line each; the drawing checklist keeps the arrow roles and a one-line node box summary. This file holds the markup and the long form of every rule. The copied template already carries the background rect, the commented dotted-paper pattern, and all three arrow markers, so load this file when you need exact markup or a rule's edge cases.

Type-specialized primitives (lifeline, activation bar, region) live in the relevant type reference linked in SKILL.md §3.

Snippets here and in every type reference name colors and fonts by role, never by value: `{ink}`, `{muted}`, `{paper}`, `{accent}`, `{link}`, `{soft}` for colors, `{ink @ 0.10}` for a role at an opacity, and `{title}`, `{node-name}`, `{sublabel}`, `{eyebrow}`, `{arrow-label}`, `{callout}` for font families. Resolve each against the active skin in [`style-guide.md`](style-guide.md) before emitting: `{ink @ 0.10}` becomes the `ink` color as `rgba(r,g,b,0.10)`, and `{sublabel}` becomes that role's full family stack. Uppercase names (`X`, `FILL`, `STROKE`) are geometry and per-node values you compute.

## Background

**Default: clean paper, no dot pattern.** Single `<rect>` filled with `paper`. Don't wrap the diagram in a secondary container background — the diagram sits directly on the page.

```svg
<rect width="100%" height="100%" fill="{paper}"/>
```

**Optional: dotted paper variant.** When a long-form editorial diagram benefits from textured ground (essays, hero diagrams on a dedicated page), opt in by adding the `dots` pattern and a second rect:

```svg
<defs>
  <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse">
    <circle cx="1" cy="1" r="0.9" fill="{ink @ 0.10}"/>
  </pattern>
</defs>
<rect width="100%" height="100%" fill="{paper}"/>
<rect width="100%" height="100%" fill="url(#dots)" opacity="0.6"/>
```

Don't use the dot pattern when the diagram sits inside a product page, slide, or card — the texture compounds with surrounding chrome and reads as noise.

## Arrow markers (define all three, always)

```svg
<marker id="arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
  <polygon points="0 0, 8 3, 0 6" fill="{muted}"/>
</marker>
<marker id="arrow-accent" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
  <polygon points="0 0, 8 3, 0 6" fill="{accent}"/>
</marker>
<marker id="arrow-link" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
  <polygon points="0 0, 8 3, 0 6" fill="{link}"/>
</marker>
```

| Arrow | Stroke | When |
|---|---|---|
| Default | `muted` | Internal, generic |
| Accent | `accent` | Primary / highlighted / headline |
| Link-blue | `link` | HTTP/API calls, external systems |
| Dashed | `stroke-dasharray="5,4"` + any color | Optional, passive, return, async |

**Draw arrows before boxes** so z-order puts lines behind nodes.

The geometry source gate excludes shapes inside definition-only containers (`defs`, `symbol`, `marker`, `pattern`, `clipPath`, `mask`) because those shapes do not paint at their local coordinates. It does not resolve `<use>` instances; check referenced drawings with rendered lint and visual review. Inert HTML comments and `>` inside quoted tag attributes do not alter definition custody. The gate reads single- and double-quoted SVG attributes.

## Mandatory connector rules

These six rules are **non-negotiable**. Run the pre-output checklist (SKILL.md §9) to verify before producing any diagram.

1. **Rounded right-angle (orthogonal) connectors are mandatory.** Never use diagonal `<line>` or straight slanted paths between nodes that don't share an x or y axis. Every bend must be a quarter-arc with `r=8` (or `r=6` minimum for tight layouts). See `references/type-architecture.md` for the elbow-path formula. Reserve plain straight `<line>` only for connections whose endpoints share the same x or y coordinate. Diagonal connectors are an automatic fail. A connector also leaves and enters each box perpendicular to the edge it touches, at a port on the straight part of that edge at least 8px from a corner. A horizontal segment that starts on a top or bottom edge, or a vertical one that starts on a side edge, runs along the border behind the node fill and reads as an arrow coming out of the corner. From the installed skill directory, `python3 scripts/verify_geometry.py <file>` reports diagonal connectors, border-riding segments, and corner ports.
[87 more lines left out]
````

</details>

<details><summary>Bash: Read the drawing checklist</summary>

```
cd ~/.claude/skills/diagram-design && cat references/drawing-checklist.md | head -c 29000
```

Output:

```
## 4. Universal Anti-patterns

These mark "AI slop" schematics of any type:

| Anti-pattern | Why it fails |
|---|---|
| Dark mode + cyan/purple glow | Looks "technical" without design decisions |
| JetBrains Mono as blanket "dev" font | Mono is for *technical* content — ports, commands, URLs. Names go in Geist sans. |
| Identical boxes for every node | Erases hierarchy |
| Legend floating inside the diagram area | Collides with nodes |
| Arrow labels with no masking rect | Bleeds through the line |
| Vertical `writing-mode` text on arrows | Unreadable |
| 3 equal-width summary cards as default | Generic grid — vary widths |
| Shadow on any element | Shadows are out. Borders are in. |
| `rounded-2xl` on boxes | Max radius 6–10px or none |
| Coral on every "important" node | Coral is 1–2 editorial accents, not a signaling system |
| Hidden-by-default disclosure (hover or `:target` panels) | The default, no-interaction frame must carry every fact; PNG export, print, and embeds capture only that frame (nested `<title>` excepted — see [animation.md](animation.md)) |
| Reproducing Mermaid's renderer layout | Imports automatic spacing and routing instead of making an editorial layout |
| Any breach of the six §6 connector rules | Automatic fail: diagonal slants, labels touching their stroke, masks clipped by a later node, overlapping paths, shared attach points, transit behind a non-endpoint box |

Type-specific anti-patterns live in each type reference linked in the guide.

---

## 6. Core SVG Primitives

Universal building blocks. Type-specialized primitives (lifeline, activation bar, region) live in the relevant type reference linked in the guide. Optional primitives:

- Editorial callouts → [primitive-annotation.md](primitive-annotation.md)
- Hand-drawn variant → [primitive-sketchy.md](primitive-sketchy.md)
- Icon set (laptop, server, DB, K8s, Docker, AWS, …) → [primitive-icons.md](primitive-icons.md). Browse the gallery at [`assets/icons.html`](../assets/icons.html).
- Terminal / CLI-window variant → [primitive-terminal.md](primitive-terminal.md)
- Optional explanatory motion → [animation.md](animation.md)

Exact markup (background, dotted paper, markers, node box, arrow label, legend) and the long form of each connector rule: [`references/primitives-core.md`](primitives-core.md). The static templates (`template.html`, `template-dark.html`, `template-full.html`) already define the background and the `arrow`, `arrow-accent`, and `arrow-link` markers; `template-motion.html` defines only its own prefixed marker, so add the others from primitives-core.md when a motion diagram needs them.

- **Arrows:** `muted` by default, `accent` for the headline path, `link` for HTTP/API and external calls, dashed `5,4` for optional, passive, return, or async. Draw arrows before boxes so lines sit behind nodes.
- **Node box:** an opaque paper mask rect, then the styled box at `rx=6`, a rectangular type tag at `rx=2` (not a pill), the name in Geist 600, and a Geist Mono sublabel.

The six mandatory connector rules are in `SKILL.md` §6; their long form is in [primitives-core.md § Mandatory connector rules](primitives-core.md#mandatory-connector-rules).

---

## 7. Layout & Spacing

Structural geometry sits on a 4px grid: node origins, widths, heights, gaps, and padding divide by 4. Type sizes follow the role ramp in [output-spec.md](output-spec.md), not the grid. Allowed values, the off-grid exceptions, and page layout: [`references/layout-budget.md`](layout-budget.md).

The universal complexity limits are in `SKILL.md` §7; per-type rows are in [layout-budget.md § Complexity budget](layout-budget.md#complexity-budget-per-diagram).

---

## 8. Summary Card Pattern

Don't use 3 identical generic cards. Vary the treatment: column widths such as `1.1fr 1fr 0.9fr`, a white background with a 1px hairline border and 6px radius, no `box-shadow`. Markup and the card-dot variants: [layout-budget.md § Summary Card Pattern](layout-budget.md#summary-card-pattern).

---

## 9. Pre-Output Checklist (Taste Gate)

Run before producing any diagram.
[40 more lines left out]
```

</details>

<details><summary>Bash: Read the style, export and template files</summary>

```
cd ~/.claude/skills/diagram-design && head -c 14000 references/style-guide.md; echo; echo =======EXPORT; head -c 9000 references/export.md; echo; echo ======TEMPLATE; head -c 6500 assets/template.html
```

Output:

```
# Style Guide

**The single source of truth for colors, typography, and tokens.** Every diagram draws from this — not from hex values inlined in other reference files. If you want to change the visual skin of Diagram Design, change this file.

Default skin is a cool editorial palette — white-smoke paper, jet-black ink, burnt-tangerine accent, blue-slate muted. It's designed to look good out of the box; swap these values (or run [`onboarding.md`](onboarding.md)) and every new diagram inherits the new skin without touching any type-specific logic.

To generate your own from a website URL, see [`onboarding.md`](onboarding.md).

---

## Tokens

### Semantic roles

Every token is referred to by **semantic role**, not by its hex value. Type references (`type-*.md`) and SKILL.md say `accent`, not `#bf4520`.

| Role | Purpose | Default (light) | Default (dark) |
|---|---|---|---|
| `paper` | Page background, default node fill | `#f5f5f5` (white-smoke) | `#2d3142` (jet-black) |
| `paper-2` | Diagram container bg, secondary fill | `#ececec` | `#393e53` |
| `ink` | Primary text, primary stroke | `#2d3142` (jet-black) | `#f5f5f5` (white-smoke) |
| `ink-strong` | High-contrast text on warm accent fills | `#111111` | `#111111` |
| `muted` | Secondary text, default arrow stroke | `#4f5d75` (blue-slate) | `#bfc0c0` (silver) |
| `soft` | Sublabels, boundary labels | `#5a6580` | `#949eb2` |
| `rule` | Hairline borders | `rgba(45,49,66,0.12)` | `rgba(245,245,245,0.12)` |
| `rule-solid` | Stronger borders, baselines | `#bfc0c0` (silver) | `rgba(191,192,192,0.25)` |
| `accent` | Focal / 1–2 max per diagram | `#bf4520` (burnt-tangerine) | `#f08a59` |
| `accent-tint` | Fill for accent-bordered boxes | `rgba(191,69,32,0.08)` | `rgba(240,138,89,0.10)` |
| `link` | HTTP/API calls, external arrows | `#2e5aa8` | `#739fdf` |

> **Brand palette source:** this skin maps to a five-color brand palette: `jet-black #2d3142`, `silver #bfc0c0`, `white-smoke #f5f5f5`, `atomic-tangerine`, `blue-slate #4f5d75`. The light `accent` is not the raw brand tangerine. Raw atomic-tangerine reads 2.86:1 on `paper`, too faint for an arrow or a label, so the skin uses `#bf4520`, the same hue darkened until it clears 4.5:1 as text. The `soft`, `rule`, and `link` tokens are derived (a darker slate, ink at opacity, and a saturated variant in the blue-slate hue family) to cover roles the brand palette doesn't name directly. Every derived value is held to the contrast contract below.

### Contrast contract

Every token must clear the threshold for each role it plays, against the background it actually sits on, in both skins. `scripts/verify-contrast.py` computes the WCAG 2.x ratio for every row above against the `paper` of its skin (`ink-strong` against the 0.85 `accent` fill it labels) and fails CI when one falls short.

| Use | Minimum vs. its actual background |
|---|---|
| Regular text, including any `soft`, `link`, or `accent` used as text | 4.5:1 |
| Large text (24px+, or 18.7px+ at weight 600+) | 3:1 |
| Essential non-text marks: lines, arrows, borders, focus outlines, data points | 3:1 against the adjacent color |
| Decorative rules and translucent tints (`rule`, `rule-solid`, `paper-2`, `accent-tint`, fills at opacity) | No minimum, but never the only carrier of meaning |

- **A token used in several roles must pass each one.** `accent` is a stroke in one place and a label in another, so it is held to 4.5:1, not the 3:1 its strokes alone would need. Don't assume a token is non-text because it usually is.
- **Translucent colors are composited first.** An `rgba()` fill or stroke is blended over `paper` before its ratio is measured. A value that clears the bar at full strength can fail at 0.5 opacity.
- **Surfaces other than `paper` cost contrast.** Inside an `accent-tint` box or on `paper-2` every ratio drops. Measure text placed there against that surface, not against `paper`.
- **Current defaults:** light `accent` 4.71:1, `soft` 5.34:1, `link` 6.13:1, `muted` 6.11:1 on `#f5f5f5`; dark `accent` 5.21:1, `soft` 4.78:1, `link` 4.76:1 on `#2d3142`.

### Inversion rule (light → dark)

Any `rgba(45,49,66, X)` in light becomes `rgba(245,245,245, X)` in dark. Same opacities, RGB flipped. The accent gets a slight hue-shift brighter to read on dark paper.

### Series palette (multi-series chart types only)

A small set of desaturated, editorial-tone colors for chart types that genuinely need to distinguish multiple overlapping entities (currently: **radar**). The "1-focal" rule still holds — `accent` is reserved for the focal series; the palette below covers the rest.

| Token | Light | Dark | Notes |
|---|---|---|---|
| `series-1` | `#7c8f6f` (sage) | `#9caf8f` | Non-focal series |
| `series-2` | `#5e7a9b` (dusty-blue) | `#82a0c0` | Non-focal series |
[258 more lines left out]
```

</details>

<details><summary>Read: ~\.claude\skills\stack-diagram\references\geometry.md</summary>

```
{
  "file_path": "~\\.claude\\skills\\stack-diagram\\references\\geometry.md"
}
```

Output:

````
1	# Geometry — coordinates, spacing, and collision rules
2	
3	The canvas is a fixed-size absolutely-positioned coordinate system (default 1000px wide; height as needed). Nodes are `position:absolute` divs; edges live in one SVG overlay with the same viewBox as the canvas size. Because everything is hand-placed, the collision rules below are what keep the result clean.
4	
5	## The node box
6	
7	```
8	left = centerX - 66          (node div is 132 wide, text centered)
9	tile: 60x60, top of node div (tile spans centerX±30, topY..topY+60)
10	name: ~13px display font at topY+68
11	role: ~10px mono at topY+86
12	node box bottom ≈ topY + 100
13	```
14	
15	So a node occupies roughly **132w × 100h**. All anchor math uses these numbers.
16	
17	## Spacing constants
18	
19	- Horizontal: ≥140px between node centers on the same row (labels are 132 wide — closer and they touch)
20	- Vertical: 140px between tile tops of consecutive rows (leaves ~40px clear between one row's box bottom and the next row's tile)
21	- Groups, left/right: edges 24px outside the outermost node *boxes*, i.e. `leftmost centerX − 90` and `rightmost centerX + 90`. Measure from the 132px box, not the 60px tile — a name wider than its tile otherwise crowds one side, and every group gets the same, symmetric padding
22	- Groups, top/bottom: top edge = first tile top − 60 (the group label lives in that band); **bottom edge ≥ last tile top + 150** so node text stays inside the box
23	- Group label: inside the top-left corner (`top:12px; left:12px`, no background), so the border stays unbroken. Keep edges out of that corner.
24	- Nested group: inset ≥24px from the parent on the sides and bottom, and start ≥48px below the parent's top edge (under the parent's label)
25	
26	## Edge anchoring — the rule that prevents text collisions
27	
28	**A node is its tile plus the text below it.** Treat `(centerX±66, topY..topY+100)` as the connection boundary.
29	
30	- **Horizontal edges** (same row): connect tile side to tile side at tile mid-height, `y = topY+30`, from `x = centerX+30+4` to `x = targetCenterX-30-4`. This is safe because there's no text beside tiles.
31	- **Vertical edges** (node above node): connect **box bottom to tile top** — from `y = topY_upper + 100` down to `y = topY_lower - 4` (or upward, reversed). Never draw from tile bottom (`topY+60`) through the label text.
32	- **Elbow edges** (different row AND column): run the vertical segment in an x-corridor free of node boxes; run the horizontal segment in the clear band between rows (`topY_lower - 40 .. topY_lower - 10`). Crossing another *edge* is normal diagram practice; crossing a *node box* is not.
33	- **Several edges on one face** (up to 4 leaving or entering the same side): space them **16px apart, centered on that face's midpoint**, so they read as one bundle from one node. On a side face: 2 edges at `y = topY+22, topY+38`, 3 at `topY+14, topY+30, topY+46`. On the bottom (box bottom) or top (tile top): `x = centerX ± 8`, or `centerX − 16, centerX, centerX + 16`. Closer than 16px and the ~10px arrowheads touch; spread to the tile's corners, or past them beside the label, and the lines no longer look like they share a node. Order the ports so the lines don't cross: a line that turns off first takes the outer port on the side it turns to (fanning right to targets stacked below, the top port goes straight to the highest target and the bottom port turns down first). Keep the 16px pitch on the parallel run (the outer line turns 16px before the next one), and put each label where its line runs alone, after the lines split.
34	- Leave a 4–6px gap between line end and the boundary; arrowheads (`marker-end`) supply the touch.
35	
36	Two layers of defense are built into the template — keep them:
37	1. Edge labels use `paint-order: stroke` with a paper-colored stroke (halo), so lines under them stay readable.
38	2. Node name/role text is wrapped in `<span>`s with paper background, so an unavoidable crossing line disappears behind the text instead of striking through it.
39	
40	## Edge classes and labels
41	
42	```html
43	<path class="e" d="M148 150 H306" marker-end="url(#ar)"/>        accent solid — primary flow
44	<path class="n" d="M487 226 V344" marker-end="url(#ar)"/>        neutral solid — internal
45	<path class="n dash" d="M318 380 H208" marker-end="url(#ar)"/>   dashed — dev/deploy
46	<text class="el a" x="227" y="142" text-anchor="middle">HTTPS</text>
47	```
48	
49	The arrowhead marker is `#ar`. It fills with `context-stroke`, so it takes the color of whichever line uses it, in both themes — don't add per-color markers. AWS diagrams use `#open`, the same way.
50	
51	- Horizontal edge label: centered above the line, `y = lineY - 8`
52	- Vertical edge label: right of the line, `x = lineX + 10`, vertically mid-segment
53	- Use `.el.a` (accent) for labels on accent edges, `.el` for the rest
54	- Keep labels to 1–2 short words; the role text under nodes carries the detail
55	
56	## Worked example (the template's sample)
57	
58	Canvas 1000×540. Row 1 tiles at top=120: User(cx 112), App(cx 342), API(cx 487). Row 2 tiles at top=350: Tool One(cx 172), Tool Two(cx 354). Vendor group around App and API `left:252 top:60 w:325 h:210` (342−90 → 487+90; top 120−60; bottom 270 = 120+150); tooling group `left:82 top:290 w:362 h:210` (172−90 → 354+90; top 350−60; bottom 500 = 350+150).
59	
60	```
[9 more lines left out]
````

</details>

<details><summary>Bash: Read the stack-diagram template</summary>

```
sed -E 's#(;base64,)[A-Za-z0-9+/=]{64,}#\1...#g' ~/.claude/skills/stack-diagram/assets/template.html | head -c 29000
```

Output:

```
<!DOCTYPE html>
<html lang="en"><!-- set lang to the label language, e.g. "ja" for Japanese labels -->
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title><!-- TITLE --></title>
<style>
/* engineered-paper theme (cool near-white, one accent, mono labels)
 * All colors/fonts flow through the :root tokens — tweak tokens, not scattered values. */
:root {
  color-scheme: light;
  --color-paper:   oklch(98.5% 0.004 250);
  --color-paper-2: oklch(96.5% 0.005 252);
  --color-rule:    oklch(93% 0.007 255);    /* graph-paper grid */
  --color-rule-2:  oklch(83% 0.011 255);    /* hairline borders */
  --color-muted:   oklch(56% 0.013 255);
  --color-neutral: oklch(46% 0.015 255);    /* neutral edges */
  --color-ink-2:   oklch(34% 0.018 257);
  --color-ink:     oklch(24% 0.020 258);
  --color-accent:  oklch(58% 0.20 256);     /* primary-flow edges, one signal color */
  --color-graphite:oklch(24% 0.018 260);    /* dark tile for white/light logos */
  /* group palette A — warm vendor (e.g. Cloudflare/AWS orange). Retune hue per vendor. */
  --color-g1:      oklch(68% 0.15 55);
  --color-g1-soft: oklch(78% 0.12 55);
  --color-g1-ink:  oklch(52% 0.14 50);
  --color-g1-tint: oklch(96.5% 0.015 60 / .5);
  /* group palette B — accent-family (repo/tooling groups) */
  --color-accent-soft: oklch(58% 0.20 256 / .45);
  --color-accent-tint: oklch(97% 0.012 256 / .5);
  /* JP glyphs: name JP faces explicitly — bare sans-serif fallback on Linux picks Chinese-variant CJK */
  --font-display: "Geist", "Hiragino Sans", "Yu Gothic UI", "Noto Sans CJK JP", "Noto Sans JP", ui-sans-serif, system-ui, sans-serif;
  --font-body: "Hiragino Sans", "Yu Gothic UI", "Noto Sans CJK JP", "Noto Sans JP", ui-sans-serif, system-ui, sans-serif;
  --font-mono: "JetBrains Mono", ui-monospace, "SF Mono", Menlo, monospace;
  --space-xs: 4px; --space-sm: 8px; --space-md: 16px; --space-lg: 24px; --space-xl: 40px; --space-2xl: 64px;
  --radius-card: 10px; --radius-tile: 12px;
  /* translucent veil behind node label text: matches paper on plain canvas, blends into
     group tints instead of punching an off-color rectangle through them */
  --color-veil: oklch(98.5% 0.004 250 / .78);
}
/* Dark variant: set data-theme="dark" on <html>. Tiles stay white — brand logos are drawn
   for light grounds. Everything (arrowheads via context-stroke, legend via border-color)
   follows the tokens, so toggling the attribute is all it takes. */
[data-theme="dark"] {
  color-scheme: dark;
  --color-paper:   oklch(18% 0.012 255);
  --color-paper-2: oklch(22% 0.014 255);
  --color-rule:    oklch(24% 0.013 255);
  --color-rule-2:  oklch(38% 0.018 255);
  --color-muted:   oklch(65% 0.014 255);
  --color-neutral: oklch(72% 0.012 255);
  --color-ink-2:   oklch(85% 0.010 255);
  --color-ink:     oklch(94% 0.008 255);
  --color-accent:  oklch(70% 0.16 256);
  --color-graphite:oklch(31% 0.020 260);
  --color-g1:      oklch(70% 0.14 55);
  --color-g1-soft: oklch(58% 0.11 55);
  --color-g1-ink:  oklch(78% 0.12 55);
  --color-g1-tint: oklch(26% 0.030 60 / .40);
  --color-accent-soft: oklch(70% 0.16 256 / .5);
  --color-accent-tint: oklch(28% 0.045 256 / .35);
[199 more lines left out]
```

</details>

<details><summary>Bash: Read the requirements and plan in full</summary>

```
cat docs/requirements.md docs/plan.md
```

Output:

```
# Requirements

## Problem
A property company gets listings from five sources: county records, partner feeds, agent spreadsheets, a legacy system and manual entry. The same house appears with different prices, so nobody trusts the numbers.

The app turns a messy CSV into data people can trust. A manager sees on one screen what arrived, what was fixed and what needs a decision.

The rules must also work on a file we have not seen. The reasons behind them are in [decisions.md](decisions.md).

## Functional requirements
1. **Import.** Upload a CSV and get a report, or a refusal that says what is wrong and what to do next.
2. **Report.** Show:
   - rows arrived, merged, and rejected with reasons
   - what each rule fixed
   - problem counts by type, before and after
   - clean on arrival, overall and by source
   - past imports
3. **Review.** Show every source's value side by side, with a suggestion and its reason. A person can approve, edit or reject.
4. **History.** For each house, show who or what changed a value, from what, to what, why and when.
5. **Export.** Download the clean data as a CSV. Say how many houses were left out because they are waiting for review.
6. **Clear demo data.** Delete everything after the user types `CLEAR`.

## Non-functional requirements
1. Each import and each review decision is one transaction: all saved or nothing.
2. Imports run one at a time. The database itself blocks duplicate rows, houses and open reviews.
3. A refresh at any point loses nothing saved. A second decision on the same review is told who decided first.
4. The 187-row challenge file imports in under 5 seconds on Render once the app is awake.
5. Every screen works from 360 px wide and has loading, empty and error states.
6. Rules are plain functions. Limits, spellings and source order live in one settings file.
7. The database URL is never printed, logged or committed.

## Input rules
- `.csv` only, UTF-8, up to 5 MB and 10,000 rows.
- Required columns: `address`, `city`, `state`, `list_price`, `sqft`, `source`.
- Other missing columns are left blank with a warning. Unknown columns are ignored with a warning.

## Out of scope
- Logins. Names in the history are typed, not verified.
- AI matching.
- Undoing a finished import.
- Checking that a 5-digit ZIP belongs to its city.

## Expected results for the challenge file
Measured from `data/messy-properties.csv` in the challenge repo. These are test expectations.

| Result | Count |
|---|---|
| Rows arrived | 187 |
| Rows rejected | 0 |
| Rows merged into another row's house | 67 |
| Houses | 120 |
| Houses complete | 68 |
| Houses with only a missing ZIP, beds or baths | 37 |
| Houses waiting for review | 15 |
| Houses in the first export | 105 |

| Problem | Before (rows) | After (houses) |
|---|---|---|
| Missing or impossible price | 10 | 5 |
| Price conflict | - | 3 |
[169 more lines left out]
```

</details>

<details><summary>Bash: Read the decisions in full</summary>

```
cat docs/decisions.md
```

Output:

```
# Decisions

Bhavya made each decision in a planning session on 23 December 2026. Most of the reasons were drafted by Claude and approved with the plan. Row numbers such as R0075 refer to the challenge file.

Phase 7 turns this into the one-page decision log for the submission.

## Matching houses

**1. Two rows are the same house when street, unit, city and state match after tidying. `id` is ignored.**
- Why: id P118 is three houses in three cities. No address in the file has two ids.
- Turned down: matching on `id`, or on building facts. Many different addresses have identical numbers, such as R0053 and R0074.

**2. If year built, lot size or property type clash at one address, a person decides.** Blanks don't clash.
- Why: a wrong merge can't be undone, but a review takes seconds.
- Turned down: merging anyway, or always keeping two houses.

**3. Close spellings are flagged, never merged.** House number, unit, city and state must match, and the street name must be at least 85% similar.
- Why: it catches "5244 Sycamroe St" without AI and without wrong merges.
- Turned down: ignoring typos, or merging them automatically.
- First to be cut if time runs short.

## Fix, flag or reject

**4. The app fixes only what it has evidence for.** That means format, known city spellings, and gaps that another row for the same house can fill. A borrowed value records which row it came from.
- Why: R0082's ZIP is 6414, which could be 64147 or 64148. A wrong ZIP that looks right is worse than a blank.
- Turned down: format fixes only, or filling in best guesses.
- Added in step 2.6: the report counts fixes by rule and column. A fix is a value that ended up usable and differs from the text in the file. A value that was already tidy, or was left blank, isn't counted.

**5. Values are judged at two levels.**

| Field | Impossible | Suspicious |
|---|---|---|
| Price | below $5,000, or $9,999,999 and above | under 30% or over 150% of ARV |
| Sqft | below 300, or above 20,000 | 300 to 500, or 10,000 to 20,000 |

ARV has the same impossible limits as price. If it is missing or impossible, the comparison is skipped.

Added in step 2.3:
- The table's edges are exact. $5,000 is allowed, and exactly 30% or 150% of ARV is fine. Sqft of exactly 300, 500, 10,000 or 20,000 is suspicious.
- A zero or negative ARV is impossible, so it is never compared with the price.
- A minus sign is always kept. A price of -144,000 is impossible, and is never read as 144,000.
- Every reason names the value and the limit, such as "Price $12 is below the $5,000 minimum".

- Why: fixed limits are easy to explain, and the ARV check catches prices that don't fit the house. All 20 bad prices and sizes in the file are caught, with no false alarms.
- Turned down: comparing with the rest of the file, because the same row could pass in one file and fail in another.

**6. A row is rejected only when street, city or state is missing, or when it has the wrong number of cells.** The report shows how many were rejected and why, so nothing disappears silently.
- Why: without an address we can't tell which house it is. Rows with bad values can still be repaired or reviewed.
- Turned down: never rejecting, or rejecting any row with an impossible value.
- **No house number.** An address with no house number, such as "Oak St", counts as a missing street, so the row is rejected with that reason. Added in step 2.2.
  - Why: two different houses on Oak St would get the same key and be merged, and a wrong merge can't be undone.
  - Turned down: keeping the row and matching on the street name alone.
- **Wrong number of cells.** A row with more or fewer cells than the header is rejected, and the reason gives both numbers. Extra cells that are all empty are fine, because Excel often adds them. Added before step 3.2.
  - Why: an unquoted `$144,000` becomes two cells, and a missing value in the middle moves the rest to the left. Either way, values end up in the wrong columns and can look believable.
  - Turned down: treating the missing cells of a short row as blanks at the end.
- **A value over 300 characters** in a column we use also rejects its row. It is usually a missing quote mark, and the database can't index a very long address. Added in step 3.4.

**7. Ambiguous dates follow the clear dates with the same symbol in that file.** It takes at least 3 clear dates and no contradictions. Otherwise the date is blank.
- Why: the file supplies its own evidence. In this file dashes are day first (25 of 25) and slashes are month first (19 of 19), but another file can differ.
- Turned down: one fixed reading for every file, or reviewing all 39.
[143 more lines left out]
```

</details>

<details><summary>Bash: Read the migrations and table definitions</summary>

```
cat backend/app/migrations/versions/*.py backend/app/tables.py backend/app/migrations/env.py
```

Output:

```
"""Create the five tables.

This file never changes once it is live. The words are written out here, so a
later change to the rules can't change what an old migration does.
"""

from datetime import datetime

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "0001"
down_revision = None


def id_column() -> sa.Column[int]:
    return sa.Column("id", sa.BigInteger, sa.Identity(always=True), primary_key=True)


def time_column(name: str) -> sa.Column[datetime]:
    return sa.Column(
        name,
        sa.DateTime(timezone=True),
        server_default=sa.func.now(),
        nullable=False,
    )


def link(table: str, column: str, target: str, nullable: bool) -> sa.Column[int]:
    return sa.Column(
        column,
        sa.BigInteger,
        sa.ForeignKey(f"{target}.id", name=f"{table}_{column}_fkey"),
        nullable=nullable,
    )


def upgrade() -> None:
    create_imports()
    create_properties()
    create_raw_rows()
    create_reviews()
    create_changes()


def create_imports() -> None:
    op.create_table(
        "imports",
        id_column(),
        sa.Column("file_name", sa.Text, nullable=False),
        time_column("imported_at"),
        sa.Column("import_date", sa.Date, nullable=False),
        sa.Column("rows_arrived", sa.Integer, nullable=False),
        sa.Column("houses_added", sa.Integer, nullable=False),
        sa.Column("rows_merged", sa.Integer, nullable=False),
        sa.Column("rows_waiting", sa.Integer, nullable=False),
        sa.Column("rows_rejected", sa.Integer, nullable=False),
        sa.Column("rows_known", sa.Integer, nullable=False),
        sa.Column("rows_blank", sa.Integer, nullable=False),
[417 more lines left out]
```

</details>

<details><summary>Bash: Read the startup and import code</summary>

```
cd /d/projects/messy-property-data/backend/app && cat __main__.py main.py migrate.py database.py settings.py frontend.py health.py upload_limit.py file_checks.py imports_api.py importing.py
```

Output:

```
import logging
import sys
from pathlib import Path

import uvicorn
from alembic.util import CommandError
from sqlalchemy.exc import SQLAlchemyError

from app.database import create_database_engine
from app.frontend import FRONTEND_DIST
from app.logs import set_up_logging
from app.main import create_app
from app.migrate import migrate
from app.settings import SettingsError, load_settings

logger = logging.getLogger(__name__)


def find_frontend() -> Path | None:
    if FRONTEND_DIST.is_dir():
        return FRONTEND_DIST
    logger.warning("No built frontend found, so only the API is served.")
    return None


def main() -> None:
    set_up_logging()
    try:
        settings = load_settings()
    except SettingsError as error:
        logger.error("The app can't start. %s", error)
        sys.exit(1)
    engine = create_database_engine(settings.database_url)
    try:
        migrate(engine)
    except (SQLAlchemyError, CommandError):
        logger.exception("The app can't start. Its tables could not be prepared.")
        sys.exit(1)
    app = create_app(engine, find_frontend())
    # 0.0.0.0 because Render reaches the app from outside the container.
    # log_config=None keeps uvicorn on our logging instead of its own.
    uvicorn.run(app, host="0.0.0.0", port=settings.port, log_config=None)


if __name__ == "__main__":
    main()
from pathlib import Path

from fastapi import FastAPI
from sqlalchemy import Engine

from app.clear_api import router as clear_router
from app.errors import add_error_handling
from app.frontend import serve_frontend
from app.health import router as health_router
from app.houses_api import router as houses_router
from app.imports_api import router as imports_router
from app.reviews_api import router as reviews_router
from app.upload_limit import UploadLimit

[617 more lines left out]
```

</details>

<details><summary>Bash: Read the review and export code</summary>

```
cd /d/projects/messy-property-data/backend/app && cat reviews_api.py reviewing.py export.py houses_api.py
```

Output:

```
from collections import defaultdict
from collections.abc import Sequence
from typing import Annotated, Any

from fastapi import APIRouter, Path, Request
from pydantic import AfterValidator, BaseModel, Field
from sqlalchemy import Connection, Engine, Row, case, func, select

from app.house_reports import address_line
from app.imports_api import LARGEST_ID
from app.reviewing import Decision, PersonAnswer, answer_review
from app.rules.address import HouseKey
from app.rules.merge import Question
from app.saved_houses import to_key
from app.saved_reviews import ReviewOption
from app.tables import Property, Review
from app.typed_text import tidy_typed

router = APIRouter(prefix="/api/reviews")

REVIEWS_SHOWN = 50
FIELD_ORDER = ("list_price", "sqft", "beds", "baths")

type Typed = Annotated[str, AfterValidator(tidy_typed)]


class Building(BaseModel):
    number: int
    house_id: int
    year_built: int | None
    lot_sqft: float | None
    property_type: str | None


class ReviewHouse(BaseModel):
    id: int
    address: str


class OpenQuestion(BaseModel):
    id: int
    house: ReviewHouse
    question: Question
    field: str | None
    reason: str
    options: list[ReviewOption]
    suggested_value: str | None
    suggestion_reason: str | None
    # Filled when the address has more than one, so a person can choose.
    buildings: list[Building]


class ReviewQueue(BaseModel):
    total: int
    reviews: list[OpenQuestion]


class AnswerIn(BaseModel):
    decision: Decision
    name: Typed = Field(max_length=100)
[552 more lines left out]
```

</details>

<details><summary>Bash: Read deployment config, dependencies and frontend API calls</summary>

```
cat Dockerfile render.yaml compose.yaml backend/requirements.txt backend/requirements-dev.txt frontend/package.json frontend/vite.config.ts backend/pyproject.toml .dockerignore .gitignore .gitattributes frontend/.prettierignore; ls -a .github 2>/dev/null; cat frontend/src/api/*.ts frontend/src/App.tsx
```

Output:

```
# Stage 1: build the React page.
FROM node:26-slim AS frontend
WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# Stage 2: the app itself. Node and the build tools are left behind.
FROM python:3.13-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app/backend
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/app ./app
COPY --from=frontend /app/frontend/dist /app/frontend/dist
RUN useradd --no-create-home appuser
USER appuser
CMD ["python", "-m", "app"]
# Render reads this file to create the web service and the database.
# Render sets PORT itself and fills in DATABASE_URL, so no secret is here.
databases:
  - name: messy-property-data-db
    plan: free
    postgresMajorVersion: "17"
    # Only services in this Render account can connect.
    ipAllowList: []

services:
  - type: web
    name: messy-property-data
    runtime: docker
    plan: free
    branch: develop
    dockerfilePath: ./Dockerfile
    healthCheckPath: /api/health
    envVars:
      - key: DATABASE_URL
        fromDatabase:
          name: messy-property-data-db
          property: connectionString
# Postgres for local work and tests. The password is only for this computer,
# and the database can't be reached from other machines.
services:
  database:
    image: postgres:17-alpine
    environment:
      POSTGRES_USER: app
      POSTGRES_PASSWORD: app
      POSTGRES_DB: app
    ports:
      - "127.0.0.1:5432:5432"
    healthcheck:
      test: ["CMD", "pg_isready", "-U", "app"]
      interval: 1s
      timeout: 3s
      retries: 30
alembic==1.20.1
fastapi==0.168.4
psycopg[binary]==3.3.11
[513 more lines left out]
```

</details>

<details><summary>Bash: Read the upload, report, review and export screens</summary>

```
cd /d/projects/messy-property-data/frontend/src && cat components/UploadPanel.tsx components/ReportPage.tsx components/ReviewPage.tsx components/ExportPanel.tsx useLoad.ts useSubmit.ts components/QuestionCard.tsx; cat ../../backend/app/reports.py ../../backend/app/saved_reviews.py
```

Output:

```
import { type ChangeEvent, useState } from "react";
import { useNavigate } from "react-router";
import { ApiError } from "../api/client";
import { uploadFile } from "../api/imports";
import { ErrorBox } from "./ErrorBox";

type State =
  | { kind: "idle" }
  | { kind: "uploading"; file: File }
  | { kind: "error"; file: File; error: ApiError };

export function UploadPanel() {
  const [state, setState] = useState<State>({ kind: "idle" });
  const navigate = useNavigate();
  const isUploading = state.kind === "uploading";

  async function upload(file: File) {
    setState({ kind: "uploading", file });
    try {
      const report = await uploadFile(file);
      setState({ kind: "idle" });
      await navigate(`/imports/${String(report.id)}`);
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      setState({ kind: "error", file, error });
    }
  }

  function chooseFile(event: ChangeEvent<HTMLInputElement>) {
    const input = event.currentTarget;
    const file = input.files?.[0];
    if (file) void upload(file);
    // Without this, choosing the same file again would do nothing.
    input.value = "";
  }

  return (
    <div className="mb-6 space-y-3">
      <label
        className={`inline-flex min-h-11 items-center rounded px-5 font-medium text-white focus-within:outline-2 focus-within:outline-offset-2 focus-within:outline-blue-700 ${
          isUploading ? "bg-slate-500" : "cursor-pointer bg-blue-700"
        }`}
      >
        {isUploading ? "Uploading…" : "Upload CSV"}
        <input
          type="file"
          accept=".csv,text/csv"
          className="sr-only"
          disabled={isUploading}
          onChange={chooseFile}
        />
      </label>
      {isUploading && (
        <p role="status" className="break-words">
          Uploading {state.file.name} and checking every row…
        </p>
      )}
      {state.kind === "error" && (
        <ErrorBox error={state.error} onRetry={() => void upload(state.file)}>
          {state.error.canRetry && (
[768 more lines left out]
```

</details>

<details><summary>Bash: Get the reference screenshot and check which browsers and exporters are available</summary>

```
cd "~/AppData/Local/Temp/claude/s/303783969568/scratchpad" && cp review/diagram-design/docs/screenshots/sequence.png ref-sequence.png && ls -la ref-sequence.png; ls "/c/Program Files/Google/Chrome/Application/chrome.exe" "/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe" "$LOCALAPPDATA/ms-playwright" 2>&1; cat ~/.claude/skills/stack-diagram/scripts/render_png.py; sed -n 1,400p ~/.claude/skills/diagram-design/scripts/export_png.py
```

Output:

```
-rw-r--r-- 1 bhavy 197609 111243 Dec 23 19:18 ref-sequence.png
ls: cannot access '~\AppData\Local/ms-playwright': No such file or directory
/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe
/c/Program Files/Google/Chrome/Application/chrome.exe
#!/usr/bin/env python3
"""Render a diagram HTML to PNG with headless Chromium (Playwright).

Usage:
  python3 render_png.py IN.html OUT.png [--selector .canvas] [--scale 2] [--full-page] [--single]

Default behavior:
  - captures BOTH themes: OUT.png (light) and OUT-dark.png (data-theme="dark")
  - strips border-radius on .scroller/.canvas for the screenshot only, so the PNG
    has square corners (the HTML keeps its rounded look)
--selector .canvas   screenshots just the diagram element (default)
--full-page          screenshots the whole page instead
--single             capture only the document as authored (no theme toggling)

Setup if Playwright is missing:
  pip install playwright
  python3 -m playwright install --with-deps chromium
Sandboxed hosts without root, if launch fails on a missing shared library (e.g. libXdamage.so.1):
  apt-get download libxdamage1 && dpkg -x libxdamage1_*.deb /tmp/libs
  (this script auto-adds /tmp/libs/usr/lib/*/ to LD_LIBRARY_PATH when that folder exists)
"""
import glob, os, pathlib, sys

SQUARE_CORNERS = (".scroller{border-radius:0!important;border:none!important}"
                  ".canvas{border-radius:0!important}")

def launch(p):
    """Headless Chromium from Playwright instance p, with libraries unpacked into /tmp/libs when present."""
    lib_dirs = glob.glob("/tmp/libs/usr/lib/*")
    if lib_dirs:
        os.environ["LD_LIBRARY_PATH"] = ":".join(
            lib_dirs + [os.environ.get("LD_LIBRARY_PATH", "")]).rstrip(":")
    # headless Chromium hints glyph advances to whole pixels by default: uneven letter spacing
    return p.chromium.launch(args=["--no-sandbox", "--font-render-hinting=none"])

def main():
    args = sys.argv[1:]
    sel, scale, full, single = ".canvas", 2, False, False
    if "--selector" in args:
        i = args.index("--selector"); sel = args[i + 1]; del args[i:i + 2]
    if "--scale" in args:
        i = args.index("--scale"); scale = float(args[i + 1]); del args[i:i + 2]
    if "--full-page" in args:
        args.remove("--full-page"); full = True
    if "--single" in args:
        args.remove("--single"); single = True
    if len(args) != 2:
        print(__doc__); sys.exit(1)
    src, out = pathlib.Path(args[0]).resolve(), pathlib.Path(args[1])

    # Japanese text renders with Chinese-variant glyphs when no JP font is installed
    import subprocess
    try:
        ja = subprocess.run(["fc-list", ":lang=ja"], capture_output=True, text=True).stdout
        if "Sans" not in ja:
            print("WARNING: no Japanese sans font found — JP text will render with Chinese glyph "
[139 more lines left out]
```

</details>

<details><summary>Bash: Set up a throwaway PNG renderer that uses the installed Chrome and test it</summary>

```
cd "~/AppData/Local/Temp/claude/s/303783969568/scratchpad" && python -m venv shotenv && shotenv/Scripts/python -m pip install --quiet --disable-pip-version-check playwright && cat > run_with_chrome.py <<'EOF'
"""Run a skill script with the installed Chrome, so no browser is downloaded."""
import runpy, sys
from playwright.sync_api import BrowserType
_launch = BrowserType.launch
def launch(self, **kw):
    kw.setdefault("channel", "chrome")
    return _launch(self, **kw)
BrowserType.launch = launch
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
EOF
shotenv/Scripts/python run_with_chrome.py ~/.claude/skills/diagram-design/scripts/export_png.py "$(cygpath -m ~/.claude/skills/diagram-design/assets/example-er.html)" probe.png 1 && ls -la probe.png
```

Output:

```
-rw-r--r-- 1 bhavy 197609 36839 Dec 23 19:19 probe.png
Shell cwd was reset to d:\projects\messy-property-data
```

</details>

<details><summary>Read: ~\AppData\Local\Temp\claude\s\303783969568\scratchpad\ref-sequence.png</summary>

```
{
  "file_path": "~\\AppData\\Local\\Temp\\claude\\s\\303783969568\\scratchpad\\ref-sequence.png"
}
```

Output:

```
[image]
```

</details>

<details><summary>Bash: Read the sequence and ER example markup</summary>

```
cd ~/.claude/skills/diagram-design && sed -n '/<svg/,/<\/svg>/p' assets/example-sequence.html; echo ======ER; sed -n '/<svg/,/<\/svg>/p' assets/example-er.html
```

Output:

```
    <svg viewBox="0 0 1000 584" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="sequence-title sequence-desc">
      <title id="sequence-title">Article request, cold cache</title>
      <desc id="sequence-desc">Sequence diagram showing a cold-cache article request moving from reader and browser through Cloudflare to an Astro origin and analytics beacon.</desc>
        <defs>
          <!-- Dot grid background -->
          <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse">
            <circle cx="1" cy="1" r="0.9" fill="rgba(45,49,66,0.10)"/>
          </pattern>

          <!-- Arrow markers -->
          <marker id="arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
            <polygon points="0 0, 8 3, 0 6" fill="#4f5d75"/>
          </marker>
          <marker id="arrow-accent" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
            <polygon points="0 0, 8 3, 0 6" fill="#bf4520"/>
          </marker>
          <marker id="arrow-link" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
            <polygon points="0 0, 8 3, 0 6" fill="#2e5aa8"/>
          </marker>
        </defs>

        <!-- Background: paper + dot grid -->
        <rect width="100%" height="100%" fill="#f5f5f5"/>
        <rect width="100%" height="100%" fill="url(#dots)" opacity="0.55"/>

        <!-- =================================================================
             LIFELINES — dashed vertical lines from each actor, behind everything.
             Actor lifeline x-coords: 128, 352, 584, 800
             ================================================================= -->
        <line x1="128" y1="128" x2="128" y2="488" stroke="rgba(45,49,66,0.22)" stroke-width="1" stroke-dasharray="3,3"/>
        <line x1="352" y1="128" x2="352" y2="488" stroke="rgba(45,49,66,0.22)" stroke-width="1" stroke-dasharray="3,3"/>
        <line x1="584" y1="128" x2="584" y2="488" stroke="rgba(45,49,66,0.22)" stroke-width="1" stroke-dasharray="3,3"/>
        <line x1="800" y1="128" x2="800" y2="488" stroke="rgba(45,49,66,0.22)" stroke-width="1" stroke-dasharray="3,3"/>

        <!-- =================================================================
             ACTIVATION BARS — w=8 rects on lifelines showing control duration.
             Drawn before message arrows so arrows land on their edges.
             ================================================================= -->
        <!-- Cloudflare activation: receives at y=176, responds at y=408 -->
        <rect x="348" y="180" width="8" height="232" fill="rgba(45,49,66,0.06)" stroke="#4f5d75" stroke-width="0.8"/>
        <!-- Astro activation: called at y=232, returns at y=352 -->
        <rect x="580" y="236" width="8" height="120" fill="rgba(45,49,66,0.06)" stroke="#4f5d75" stroke-width="0.8"/>

        <!-- =================================================================
             MESSAGE ARROWS — time flows top→down.
             Draw before labels so label masks cover the line.
             ================================================================= -->

        <!-- M1: Reader → Cloudflare  (HTTPS request · link-blue) -->
        <line x1="128" y1="176" x2="352" y2="176" stroke="#2e5aa8" stroke-width="1.2" marker-end="url(#arrow-link)"/>

        <!-- M2: Cloudflare → Astro  (cache miss · muted) -->
        <line x1="352" y1="232" x2="580" y2="232" stroke="#4f5d75" stroke-width="1.2" marker-end="url(#arrow)"/>

        <!-- M3: Astro self-message  (render MDX · muted U-loop) -->
        <path d="M 588 284 L 624 284 L 624 316 L 588 316" fill="none" stroke="#4f5d75" stroke-width="1.2" marker-end="url(#arrow)"/>

        <!-- M4: Astro → Cloudflare  (return HTML · muted dashed) -->
        <line x1="580" y1="352" x2="356" y2="352" stroke="#4f5d75" stroke-width="1.2" stroke-dasharray="5,4" marker-end="url(#arrow)"/>

[240 more lines left out]
```

</details>

<details><summary>Bash: Read the architecture example and layout limits</summary>

```
cd ~/.claude/skills/diagram-design && sed -n '/<svg/,/<\/svg>/p' assets/example-architecture.html; echo =====BUDGET; cat references/layout-budget.md; echo ====OUT; head -c 9000 references/output-spec.md
```

Output:

```
    <svg viewBox="0 0 1000 480" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="architecture-title architecture-desc">
      <title id="architecture-title">Content site in production</title>
      <desc id="architecture-desc">Architecture diagram showing reader requests moving through Cloudflare to an Astro origin, MDX bundle, and content CMS.</desc>
        <defs>
          <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse">
            <circle cx="1" cy="1" r="0.9" fill="rgba(45,49,66,0.10)"/>
          </pattern>
          <marker id="arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="#4f5d75"/></marker>
          <marker id="arrow-accent" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="#bf4520"/></marker>
          <marker id="arrow-link" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="#2e5aa8"/></marker>
        </defs>

        <rect width="100%" height="100%" fill="#f5f5f5"/>
        <rect width="100%" height="100%" fill="url(#dots)" opacity="0.55"/>

        <!-- Zone: Content services (drawn before arrows and nodes) -->
        <rect x="616" y="128" width="164" height="272" rx="8"
              fill="rgba(45,49,66,0.02)" stroke="rgba(45,49,66,0.10)" stroke-width="0.8"/>
        <rect x="672" y="132" width="52" height="12" rx="2" fill="#f5f5f5"/>
        <text x="698" y="141" fill="rgba(45,49,66,0.40)" font-size="7" font-family="'Geist Mono', monospace"
              text-anchor="middle" letter-spacing="0.14em">CONTENT</text>

        <!-- Arrows first (behind boxes) -->
        <line x1="168" y1="272" x2="220" y2="272" stroke="#2e5aa8" stroke-width="1.2" marker-end="url(#arrow-link)"/>
        <line x1="364" y1="272" x2="416" y2="272" stroke="#bf4520" stroke-width="1.4" marker-end="url(#arrow-accent)"/>
        <!-- Two fanned ports on Astro's right edge, each turning once into MDX bottom / CMS top -->
        <path d="M 576,260 H 692 Q 700,260 700,252 V 224"
              fill="none" stroke="#4f5d75" stroke-width="1.2" marker-end="url(#arrow)"/>
        <path d="M 576,284 H 692 Q 700,284 700,292 V 320"
              fill="none" stroke="#4f5d75" stroke-width="1.2" marker-end="url(#arrow)"/>

        <!-- Dashed return: Cloudflare→Reader (cached HTML — same orthogonal rules as solid) -->
        <path d="M 220,288 H 168" fill="none" stroke="#4f5d75" stroke-width="1" stroke-dasharray="4,3" marker-end="url(#arrow)"/>

        <!-- Arrow labels -->
        <rect x="172" y="252" width="48" height="12" rx="2" fill="#f5f5f5"/>
        <text x="196" y="262" fill="#2e5aa8" font-size="8" font-family="'Geist Mono', monospace" text-anchor="middle" letter-spacing="0.08em">HTTPS</text>

        <rect x="172" y="278" width="32" height="12" rx="2" fill="#f5f5f5"/>
        <text x="188" y="287" fill="#4f5d75" font-size="8" font-family="'Geist Mono', monospace" text-anchor="middle" letter-spacing="0.08em">RESP</text>

        <rect x="368" y="252" width="48" height="12" rx="2" fill="#f5f5f5"/>
        <text x="392" y="262" fill="#bf4520" font-size="8" font-family="'Geist Mono', monospace" text-anchor="middle" letter-spacing="0.08em">SSR</text>

        <rect x="632" y="240" width="60" height="12" rx="2" fill="#f5f5f5"/>
        <text x="662" y="249" fill="#4f5d75" font-size="8" font-family="'Geist Mono', monospace" text-anchor="middle" letter-spacing="0.08em">READ MDX</text>

        <rect x="632" y="292" width="44" height="12" rx="2" fill="#f5f5f5"/>
        <text x="654" y="301" fill="#4f5d75" font-size="8" font-family="'Geist Mono', monospace" text-anchor="middle" letter-spacing="0.08em">QUERY</text>

        <!-- Node: Reader -->
        <rect x="40" y="240" width="128" height="64" rx="6" fill="#f5f5f5"/>
        <rect x="40" y="240" width="128" height="64" rx="6" fill="rgba(79,93,117,0.10)" stroke="#5a6580" stroke-width="1"/>
        <rect x="48" y="248" width="28" height="12" rx="2" fill="transparent" stroke="rgba(90,101,128,0.40)" stroke-width="0.8"/>
        <text x="62" y="257" fill="#5a6580" font-size="7" font-family="'Geist Mono', monospace" text-anchor="middle" letter-spacing="0.08em">EXT</text>
        <text x="104" y="276" fill="#2d3142" font-size="12" font-weight="600" font-family="'Geist', sans-serif" text-anchor="middle">Reader</text>
        <text x="104" y="292" fill="#4f5d75" font-size="9" font-family="'Geist Mono', monospace" text-anchor="middle">Browser</text>

        <!-- Node: Cloudflare -->
        <rect x="220" y="240" width="144" height="64" rx="6" fill="#f5f5f5"/>
[317 more lines left out]
```

</details>

<details><summary>Bash: Read the remaining backend code and who imports what</summary>

```
cat backend/app/clear_api.py backend/app/house_reports.py backend/app/csv_file.py backend/app/saved_houses.py backend/app/saved_history.py backend/app/waiting_rows.py; grep -rn "^from app\|^import" backend/app/rules/*.py | cut -c1-140; sed -n 60,257p backend/app/rules/clean_file.py; git remote -v; git log --oneline -3; cat frontend/src/components/ValueChoices.tsx | head -80
```

Output:

```
<persisted-output>
Output too large (38KB). Full output saved to: ~\.claude\projects\d--projects-messy-property-data\9fe3aa17-a1b4-40f7-8061-a1bc6f27d61b\tool-results\b5gna9f13.txt

Preview (first 2KB):
import logging
from http import HTTPStatus

from fastapi import APIRouter, Request
from pydantic import BaseModel
from sqlalchemy import Engine, func, select, text

from app.errors import ApiError
from app.importing import wait_for_turn
from app.tables import Property

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/clear")

CONFIRMATION = "CLEAR"


class ClearIn(BaseModel):
    confirm: str = ""


class ClearOut(BaseModel):
    houses_deleted: int


@router.post("")
def clear_data(request: Request, body: ClearIn) -> ClearOut:
    """Delete everything. The numbers of old imports are never used again, so an
    old page can't show or answer something new."""
    if body.confirm != CONFIRMATION:
        raise ApiError(
            HTTPStatus.UNPROCESSABLE_ENTITY,
            "not_confirmed",
            "Nothing was deleted. Type CLEAR in capitals to delete everything.",
        )
    engine: Engine = request.app.state.engine
    with engine.begin() as connection:
        wait_for_turn(connection)
        houses = connection.scalar(select(func.count()).select_from(Property)) or 0
        connection.execute(
            text("TRUNCATE imports, raw_rows, properties, reviews, changes")
        )
    logger.info(
        "All data cleared: houses=%d request_id=%s", houses, request.state.request_id
    )
    return ClearOut(houses_deleted=houses)
"""Read saved houses, in the shape the API sends them."""

from collections.abc import Sequence
from datetime import datetime
from typing import Any, Literal, cast

from pydantic import BaseModel
from sqlalchemy import ColumnElement, Connection, Row, func, literal, or_, select

from app.rules.address import short_form
[10 more lines left out]
```

</details>

<details><summary>Write: ~\AppData\Local\Temp\claude\s\303783969568\scratchpad\draw.py</summary>

```
{
  "file_path": "~\\AppData\\Local\\Temp\\claude\\s\\303783969568\\scratchpad\\draw.py",
  "content": "\"\"\"Write the four diagram-design HTML files. Usage: draw.py <skill-dir> <out-dir> <sha>\"\"\"

import re
import sys
from pathlib import Path

SKILL, OUT, SHA = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]

PAPER, INK, MUTED, SOFT = \"#f5f5f5\", \"#2d3142\", \"#4f5d75\", \"#5a6580\"
ACCENT, LINK = \"#bf4520\", \"#2e5aa8\"
SANS, MONO = \"'Geist', sans-serif\", \"'Geist Mono', monospace\"
MARKER = {MUTED: \"arrow\", ACCENT: \"arrow-accent\", LINK: \"arrow-link\"}


def ink(opacity):
    return f\"rgba(45,49,66,{opacity:.2f})\"


def text(x, y, words, size, color=MUTED, font=MONO, anchor=\"middle\", extra=\"\"):
    return (
        f'<text x=\"{x}\" y=\"{y}\" fill=\"{color}\" font-size=\"{size}\" '
        f'font-family=\"{font}\" text-anchor=\"{anchor}\"{extra}>{words}</text>'
    )


def label(cx, base, words, color=MUTED):
    \"\"\"An arrow label on its own paper patch. `base` is the text baseline.\"\"\"
    width = round((len(words) * 8.16 + 8) / 4) * 4
    return (
        f'<rect x=\"{cx - width / 2:g}\" y=\"{base - 11}\" width=\"{width}\" height=\"14\" rx=\"2\" fill=\"{PAPER}\"/>'
        + text(cx, base, words, 12, color, extra=' letter-spacing=\"0.06em\"')
    )


def line(x1, y1, x2, y2, color=MUTED, dashed=False):
    dash = ' stroke-dasharray=\"5,4\"' if dashed else \"\"
    width = 1.6 if color == ACCENT else 1.2
    return (
        f'<line x1=\"{x1}\" y1=\"{y1}\" x2=\"{x2}\" y2=\"{y2}\" stroke=\"{color}\" '
        f'stroke-width=\"{width}\"{dash} marker-end=\"url(#{MARKER[color]})\"/>'
    )


def path(d, color=MUTED, arrow=True):
    end = f' marker-end=\"url(#{MARKER[color]})\"' if arrow else \"\"
    return f'<path d=\"{d}\" fill=\"none\" stroke=\"{color}\" stroke-width=\"1.2\"{end}/>'


STYLES = {
    \"focal\": (\"rgba(191,69,32,0.08)\", ACCENT, ACCENT),
    \"outside\": (\"rgba(79,93,117,0.10)\", SOFT, SOFT),
    \"app\": (\"#ffffff\", INK, INK),
    \"store\": (ink(0.05), MUTED, MUTED),
}


def node(x, y, w, h, tag, name, sub, style):
    fill, stroke, tag_color = STYLES[style]
[368 more lines left out]
```

Output:

```
File created successfully at: ~\AppData\Local\Temp\claude\s\303783969568\scratchpad\draw.py (file state is current in your context — no need to Read it back)
```

</details>

<details><summary>Bash: Fetch the official logos for the tech stack diagram</summary>

```
cd "~/AppData/Local/Temp/claude/s/303783969568/scratchpad" && python ~/.claude/skills/stack-diagram/scripts/fetch_icons.py icons react typescript "tailwind:tailwindcss" zod fastapi pydantic sqlalchemy "alembic:lucide/database-zap" "postgres:postgresql" docker render python vite vitest eslint prettier pytest ruff mypy; ls -la icons; python - <<'EOF'
import json
m=json.load(open("icons/manifest.json"))
for k,v in m.items(): print(k, v.get("source"), v.get("white_fill"), v.get("url"))
EOF
```

Output:

```
OK   react            svgl            6534B .svg +react_dark.svg (dark-theme group label)
OK   typescript       svgl            1744B .svg
OK   tailwind         devicon          689B .svg
OK   zod              svgl            1127B .svg
OK   fastapi          svgl             280B .svg
OK   pydantic         gilbarbara      1762B .svg
OK   sqlalchemy       devicon         2767B .svg
OK   alembic          lucide           470B .svg
OK   postgres         svgl            3944B .svg
OK   docker           svgl            1488B .svg
OK   render           svgl            1630B .svg +render_dark.svg (dark-theme group label)
OK   python           svgl            1126B .svg
OK   vite             svgl           10132B .svg
OK   vitest           svgl            3422B .svg
OK   eslint           svgl             928B .svg +eslint_dark.svg (dark-theme group label)
OK   prettier         svgl            3085B .svg +prettier_dark.svg (dark-theme group label)
OK   pytest           devicon          689B .svg
FAIL ruff             no source has it � try name:otherslug, or name=URL with the official file (the project's repo root/docs/assets, or its site's /logo.svg, /favicon.svg)
FAIL mypy             no source has it � try name:otherslug, or name=URL with the official file (the project's repo root/docs/assets, or its site's /logo.svg, /favicon.svg)
total 100
drwxr-xr-x 1 bhavy 197609     0 Dec 23 19:22 .
drwxr-xr-x 1 bhavy 197609     0 Dec 23 19:22 ..
-rw-r--r-- 1 bhavy 197609   470 Dec 23 19:22 alembic.svg
-rw-r--r-- 1 bhavy 197609  1488 Dec 23 19:22 docker.svg
-rw-r--r-- 1 bhavy 197609   928 Dec 23 19:22 eslint.svg
-rw-r--r-- 1 bhavy 197609   925 Dec 23 19:22 eslint_dark.svg
-rw-r--r-- 1 bhavy 197609   280 Dec 23 19:22 fastapi.svg
-rw-r--r-- 1 bhavy 197609  3127 Dec 23 19:22 manifest.json
-rw-r--r-- 1 bhavy 197609  3944 Dec 23 19:22 postgres.svg
-rw-r--r-- 1 bhavy 197609  3085 Dec 23 19:22 prettier.svg
-rw-r--r-- 1 bhavy 197609  3085 Dec 23 19:22 prettier_dark.svg
-rw-r--r-- 1 bhavy 197609  1762 Dec 23 19:22 pydantic.svg
-rw-r--r-- 1 bhavy 197609   689 Dec 23 19:22 pytest.svg
-rw-r--r-- 1 bhavy 197609  1126 Dec 23 19:22 python.svg
-rw-r--r-- 1 bhavy 197609  6534 Dec 23 19:22 react.svg
-rw-r--r-- 1 bhavy 197609  6641 Dec 23 19:22 react_dark.svg
-rw-r--r-- 1 bhavy 197609  1630 Dec 23 19:22 render.svg
-rw-r--r-- 1 bhavy 197609  1630 Dec 23 19:22 render_dark.svg
-rw-r--r-- 1 bhavy 197609  2767 Dec 23 19:22 sqlalchemy.svg
-rw-r--r-- 1 bhavy 197609   689 Dec 23 19:22 tailwind.svg
-rw-r--r-- 1 bhavy 197609  1744 Dec 23 19:22 typescript.svg
-rw-r--r-- 1 bhavy 197609 10132 Dec 23 19:22 vite.svg
-rw-r--r-- 1 bhavy 197609  3422 Dec 23 19:22 vitest.svg
-rw-r--r-- 1 bhavy 197609  1127 Dec 23 19:22 zod.svg
react svgl None https://svgl.app/library/react_light.svg
typescript svgl None https://svgl.app/library/typescript.svg
tailwind devicon None https://raw.githubusercontent.com/devicons/devicon/master/icons/tailwindcss/tailwindcss-original.svg
zod svgl None https://svgl.app/library/zod.svg
fastapi svgl None https://svgl.app/library/fastapi.svg
pydantic gilbarbara None https://cdn.jsdelivr.net/gh/gilbarbara/logos/logos/pydantic-icon.svg
sqlalchemy devicon None https://raw.githubusercontent.com/devicons/devicon/master/icons/sqlalchemy/sqlalchemy-original.svg
alembic lucide None https://cdn.jsdelivr.net/npm/lucide-static/icons/database-zap.svg
postgres svgl None https://svgl.app/library/postgresql.svg
docker svgl None https://svgl.app/library/docker.svg
render svgl None https://svgl.app/library/render_black.svg
python svgl None https://svgl.app/library/python.svg
vite svgl None https://svgl.app/library/vite.svg
vitest svgl None https://svgl.app/library/vitest.svg
eslint svgl None https://svgl.app/library/eslint-icon-light.svg
prettier svgl None https://svgl.app/library/prettier-icon-light.svg
[2 more lines left out]
```

</details>

<details><summary>Bash: Build the five diagram pages, then check and render them in parallel</summary>

```
cd "~/AppData/Local/Temp/claude/s/303783969568/scratchpad" && python ~/.claude/skills/stack-diagram/scripts/fetch_icons.py icons "ruff=https://raw.githubusercontent.com/astral-sh/ruff/main/docs/assets/bolt.svg" "mypy=https://raw.githubusercontent.com/python/mypy/master/docs/source/mypy_light.svg"; head -c 600 icons/ruff.svg; echo; head -c 400 icons/mypy.svg; echo
cat > stack.py <<'EOF'
"""Write the tech stack draft. Usage: stack.py <template.html> <draft.html>"""
import re, sys
from pathlib import Path
page = Path(sys.argv[1]).read_text(encoding="utf-8")
W, H = 1116, 744
NODES = [
    (138, 168, "typescript", "TypeScript", "language"), (278, 168, "react", "React 19", "pages"),
    (138, 308, "tailwind", "Tailwind CSS", "styling"), (278, 308, "zod", "Zod", "checks api answers"),
    (558, 168, "fastapi", "FastAPI", "api and page files"), (718, 168, "sqlalchemy", "SQLAlchemy", "database queries"),
    (558, 308, "pydantic", "Pydantic", "checks input"), (718, 308, "alembic", "Alembic", "table changes"),
    (978, 168, "postgres", "PostgreSQL 17", "database"),
    (138, 570, "vite", "Vite", "page build"), (278, 570, "vitest", "Vitest", "page tests"),
    (418, 570, "eslint", "ESLint", "page code checks"), (558, 570, "prettier", "Prettier", "page formatting"),
    (698, 570, "pytest", "pytest", "api tests"), (838, 570, "ruff", "Ruff", "api code checks"),
    (978, 570, "mypy", "mypy", "api type checks"),
]
def group(cls, x, y, w, h, icons, words):
    images = "".join(f'<img src="%%ICON_{i}%%" alt="">' for i in icons)
    return f'    <div class="group {cls}" style="left:{x}px; top:{y}px; width:{w}px; height:{h}px;">\n      <div class="g-label">{images}{words}</div>\n    </div>'
groups = "\n".join([
    group("gb", 48, 108, 320, 350, [], "In the browser"),
    group("ga", 444, 60, 624, 422, ["render"], "Render"),
    group("ga-nested", 468, 108, 340, 350, ["docker", "python"], "One Docker container, Python 3.13"),
    group("gb", 48, 510, 1020, 210, [], "Build and checks"),
])
edges = """      <path class="e" d="M314 198 H522" marker-end="url(#ar)"/>
      <text class="el a" x="406" y="190" text-anchor="middle">JSON</text>
      <path class="e" d="M594 198 H682" marker-end="url(#ar)"/>
      <path class="e" d="M754 198 H942" marker-end="url(#ar)"/>
      <text class="el a" x="872" y="190" text-anchor="middle">SQL</text>
      <path class="n" d="M754 338 H978 V274" marker-end="url(#ar)"/>
      <text class="el" x="892" y="358" text-anchor="middle">at every start</text>
"""
nodes = "\n".join(
    f'    <div class="node" style="left:{cx-66}px;top:{top}px">\n      <div class="tile"><img src="%%ICON_{icon}%%" alt=""></div>\n'
    f'      <div class="name"><span>{name}</span></div><div class="role"><span>{role}</span></div>\n    </div>'
    for cx, top, icon, name, role in NODES)
def between(start, end, new):
    global page
    a = page.index(start); b = page.index(end, a)
    page = page[:a] + new + page[b:]
between('    <!-- sample: a warm', '    <!-- EDGES', groups + "\n\n")
a = page.index("</defs>") + len("</defs>\n"); b = page.index("    </svg>", a)
page = page[:a] + edges + page[b:]
a = page.index("    <!-- node: left"); b = page.index("  </div>\n  </div>\n\n  <div class=\"legend\">", a)
page = page[:a] + nodes + "\n\n" + page[b:]
page = page.replace("width: 1000px; height: 540px", f"width: {W}px; height: {H}px")
page = page.replace("width:1000px; height:540px", f"width:{W}px; height:{H}px").replace("0 0 1000 540", f"0 0 {W} {H}")
page = page.replace("<!-- TITLE -->", "Tech stack")
page = re.sub(r"<!-- KICKER.*?-->", "Messy Property Data", page)
page = re.sub(r"<!-- LEDE.*?-->", "What the app is built with, and where each part runs.", page)
page = re.sub(r"<!-- FOOT-LEFT.*?-->", "Logos are trademarks of their owners.", page)
page = re.sub(r"<!-- FOOT-RIGHT.*?-->", "icons: svgl / devicon / gilbarbara / Lucide / Ruff and mypy repos", page)
page = page.replace('    <span><span class="sw n dash"></span>dev / deploy</span>\n', "")
page = page.replace("request path", "from the page to the database").replace("></span>internal", "></span>when the app starts")
Path(sys.argv[2]).write_text(page, encoding="utf-8", newline="\n")
EOF
cat > make.sh <<'EOF'
[17 more lines left out]
```

Output:

```
OK   ruff             explicit        3746B .svg
OK   mypy             explicit        8694B .svg
<svg width="446" height="545" viewBox="0 0 446 545" fill="none" xmlns="http://www.w3.org/2000/svg">
<path fill-rule="evenodd" clip-rule="evenodd" d="M180.516 0.5C175.507 0.5 171.445 4.55928 171.445 9.56667V36.7667C171.445 41.774 167.384 45.8333 162.374 45.8333H136.975C131.965 45.8333 127.904 49.8926 127.904 54.9V127.433C127.904 132.441 123.842 136.5 118.832 136.5H93.4331C88.4232 136.5 84.3619 140.559 84.3619 145.567V195.433C84.3619 200.441 80.3006 204.5 75.2907 204.5H49.8915C44.8816 204.5 40.8203 208.559 40.8203 213.567V263.433C40.8203 268.441 36.759 272.5 31.7491 272.5H9.07117C4.0613 272.5 0 
<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<svg
   xmlns:dc="http://purl.org/dc/elements/1.1/"
   xmlns:cc="http://creativecommons.org/ns#"
   xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"
   xmlns:svg="http://www.w3.org/2000/svg"
   xmlns="http://www.w3.org/2000/svg"
   xmlns:sodipodi="http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd"
   xmlns:inkscape="http://www.inkscape
built D:\projects\messy-property-data\docs\diagrams\tech-stack.html (166 KB)
== log/architecture.txt
OK D:\projects\messy-property-data\docs\diagrams\architecture.html
self_check 0
Summary: 1 file(s) checked, 0 finding(s).
geometry 0
png 0
== log/data-model.txt
OK D:\projects\messy-property-data\docs\diagrams\data-model.html
self_check 0
Summary: 1 file(s) checked, 0 finding(s).
geometry 0
png 0
== log/review-export-sequence.txt
OK D:\projects\messy-property-data\docs\diagrams\review-export-sequence.html
self_check 0
Summary: 1 file(s) checked, 0 finding(s).
geometry 0
png 0
== log/tech-stack.txt
rendered D:\projects\messy-property-data\docs\diagrams\tech-stack.png
png 0
== log/upload-sequence.txt
OK D:\projects\messy-property-data\docs\diagrams\upload-sequence.html
self_check 0
Summary: 1 file(s) checked, 0 finding(s).
geometry 0
png 0
total 1064
drwxr-xr-x 1 bhavy 197609      0 Dec 23 19:23 .
drwxr-xr-x 1 bhavy 197609      0 Dec 23 19:23 ..
-rw-r--r-- 1 bhavy 197609  12882 Dec 23 19:23 architecture.html
-rw-r--r-- 1 bhavy 197609 108027 Dec 23 19:23 architecture.png
-rw-r--r-- 1 bhavy 197609  27741 Dec 23 19:23 data-model.html
-rw-r--r-- 1 bhavy 197609 253232 Dec 23 19:23 data-model.png
-rw-r--r-- 1 bhavy 197609  13584 Dec 23 19:23 review-export-sequence.html
-rw-r--r-- 1 bhavy 197609 129103 Dec 23 19:23 review-export-sequence.png
-rw-r--r-- 1 bhavy 197609 171288 Dec 23 19:23 tech-stack.html
-rw-r--r-- 1 bhavy 197609 211050 Dec 23 19:23 tech-stack.png
-rw-r--r-- 1 bhavy 197609  13531 Dec 23 19:23 upload-sequence.html
-rw-r--r-- 1 bhavy 197609 123379 Dec 23 19:23 upload-sequence.png

real	0m7.782s
user	0m0.394s
sys	0m0.547s
Shell cwd was reset to d:\projects\messy-property-data
```

</details>

The automated checks pass, so now I'll look at each picture myself.

<details><summary>Read: d:\projects\messy-property-data\docs\diagrams\architecture.png</summary>

```
{
  "file_path": "d:\\projects\\messy-property-data\\docs\\diagrams\\architecture.png"
}
```

Output:

```
[image]
```

</details>

<details><summary>Read: d:\projects\messy-property-data\docs\diagrams\upload-sequence.png</summary>

```
{
  "file_path": "d:\\projects\\messy-property-data\\docs\\diagrams\\upload-sequence.png"
}
```

Output:

```
[image]
```

</details>

<details><summary>Read: d:\projects\messy-property-data\docs\diagrams\review-export-sequence.png</summary>

```
{
  "file_path": "d:\\projects\\messy-property-data\\docs\\diagrams\\review-export-sequence.png"
}
```

Output:

```
[image]
```

</details>

<details><summary>Read: d:\projects\messy-property-data\docs\diagrams\data-model.png</summary>

```
{
  "file_path": "d:\\projects\\messy-property-data\\docs\\diagrams\\data-model.png"
}
```

Output:

```
[image]
```

</details>

<details><summary>Read: d:\projects\messy-property-data\docs\diagrams\tech-stack.png</summary>

```
{
  "file_path": "d:\\projects\\messy-property-data\\docs\\diagrams\\tech-stack.png"
}
```

Output:

```
[image]
```

</details>

<details><summary>Bash: Fix the pictures, rebuild them, and compare drawn columns with the migrations</summary>

```
cd "~/AppData/Local/Temp/claude/s/303783969568/scratchpad" && export PYTHONUTF8=1
head -c 700 icons/render.svg; echo; echo
cat > fix.py <<'EOF'
from pathlib import Path
def swap(file, pairs):
    p = Path(file); s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) == 1, (s.count(old), old)
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8", newline="\n")
swap("draw.py", [
  ('rx="8" fill="{ink(0.02)}" stroke="{ink(0.30)}"', 'rx="8" fill="{PAPER}" stroke="{ink(0.40)}"'),
  ('label(296, 248, "HTTPS · /API", LINK)', 'label(296, 248, "HTTPS", LINK)'),
  ('label(520, 202, "SERVES")', 'label(508, 202, "SERVES")'),
  ('label(756, 346, "CALLS")', 'label(746, 346, "CALLS")'),
  ('top, end = ys[first] - 4, ys[last] + 4\n', 'top, end = ys[first] - 4, ys[last] + (16 if first == last else 4)\n'),
  ('            (API, PAGE, "200 · REPORT", "main"),', '            (API, DB, "READ THE REPORT", "call"),\n            (API, PAGE, "200 · REPORT", "main"),'),
  ('(RULES, 6, 7), (DB, 4, 8), (API, 10, 11)]', '(RULES, 6, 7), (DB, 4, 8), (API, 10, 12), (DB, 11, 11)]'),
  ('            (API, PAGE, "200 · OPEN QUESTIONS", "back"),', '            (API, DB, "READ OPEN QUESTIONS", "call"),\n            (API, PAGE, "200 · OPEN QUESTIONS", "back"),'),
  ('[(API, 0, 1), (API, 2, 8), (DB, 3, 7), (RULES, 5, 6), (API, 9, 11)],\n            (3, 7),'.replace("            (3", "        (3"),
   '[(API, 0, 2), (DB, 1, 1), (API, 3, 9), (DB, 4, 8), (RULES, 6, 7), (API, 10, 12), (DB, 11, 11)],\n        (4, 8),'),
])
swap("stack.py", [
  ('<div class="tile"><img', '<div class="tile{TILES.get(icon, "")}"><img'),
  ('def group(', 'TILES = {"ruff": " dark", "mypy": " wide", "sqlalchemy": " wide"}\ndef group('),
  ('text-anchor="middle">at every start<', 'text-anchor="middle">when the app starts<'),
])
EOF
python fix.py
cat > check_columns.py <<'EOF'
"""Compare the drawn tables with the tables the migrations really create."""
import io, re, sys
from contextlib import redirect_stdout
from alembic.migration import MigrationContext
from alembic.operations import Operations
import importlib.util, sqlalchemy as sa
from pathlib import Path
root, drawn_file = Path(sys.argv[1]), Path(sys.argv[2])
buf = io.StringIO()
ctx = MigrationContext.configure(dialect_name="postgresql", opts={"as_sql": True, "output_buffer": buf})
with Operations.context(ctx):
    for f in sorted((root/"backend/app/migrations/versions").glob("0*.py")):
        spec = importlib.util.spec_from_file_location(f.stem, f); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); m.upgrade()
sql = buf.getvalue(); real, links = {}, set()
short = {"TIMESTAMP WITH TIME ZONE": "timestamptz"}
for name, body in re.findall(r"CREATE TABLE (\w+) \((.*?)\n\)", sql, re.S):
    pk = re.search(r"PRIMARY KEY \((\w+)\)", body).group(1)
    fks = dict(re.findall(r"FOREIGN KEY\((\w+)\) REFERENCES (\w+)", body)); links |= {(name, c, t) for c, t in fks.items()}
    cols = []
    for l in body.splitlines():
        m = re.match(r"\s+(\w+) (TIMESTAMP WITH TIME ZONE|BIGINT|TEXT|INTEGER|NUMERIC|DATE|JSONB)\b(.*)", l)
        if m:
            c, t, rest = m.groups()
            cols.append((("# " if c == pk else "→ " if c in fks else "") + c, short.get(t, t.lower()), "NOT NULL" not in rest))
    real[name] = cols
src = drawn_file.read_text(encoding="utf-8"); ns = {}
exec(src[src.index("TABLES = {"):src.index("def table(")], ns)
bad = 0
for name, (_, _, _, _, rows) in ns["TABLES"].items():
    d = []
[9 more lines left out]
```

Output:

```
<svg xmlns="http://www.w3.org/2000/svg" width="800" height="800" fill="none" viewBox="0 0 800 800"><g clip-path="url(#clip0_682_42)"><path fill="#000" d="M605.28 288.733c-.059-1.365-.178-2.7-.296-4.065-.03-.326-.03-.682-.09-1.009-.089-.83-.207-1.632-.326-2.462-.119-.861-.208-1.691-.327-2.522a30 30 0 0 0-.326-1.751c-.178-1.038-.356-2.106-.564-3.144-.178-.831-.386-1.632-.564-2.463-.178-.801-.356-1.572-.534-2.373-.208-.831-.475-1.632-.713-2.463a63 63 0 0 0-.653-2.284c-.267-.831-.564-1.662-.86-2.493l-.713-2.136c-.386-1.038-.801-2.047-1.187-3.056-.208-.504-.386-.979-.594-1.483a106 106 0 0 0-1.454-3.234c-.178-.386-.356-.801-.534-1.187-.475-1.009-1.01-1.988-1.514-2.967-.238-.445-.445-.89-.683-1.335

/d/projects/messy-property-data/backend/.venv/Scripts/python.exe
imports 12 columns DIFFERENT {('# id', 'bigint', True), ('# id', 'bigint', False)}
raw_rows 9 columns DIFFERENT {('# id', 'bigint', True), ('# id', 'bigint', False)}
properties 21 columns DIFFERENT {('# id', 'bigint', True), ('# id', 'bigint', False)}
reviews 14 columns DIFFERENT {('# id', 'bigint', True), ('# id', 'bigint', False)}
changes 10 columns DIFFERENT {('# id', 'bigint', True), ('# id', 'bigint', False)}
tables match: True
links: [('changes', 'property_id', 'properties'), ('changes', 'raw_row_id', 'raw_rows'), ('raw_rows', 'import_id', 'imports'), ('raw_rows', 'property_id', 'properties'), ('reviews', 'property_id', 'properties')]
columns exit 5
built D:\projects\messy-property-data\docs\diagrams\tech-stack.html (166 KB)
== log/architecture.txt
OK D:\projects\messy-property-data\docs\diagrams\architecture.html
self_check 0
Summary: 1 file(s) checked, 0 finding(s).
geometry 0
png 0
== log/data-model.txt
OK D:\projects\messy-property-data\docs\diagrams\data-model.html
self_check 0
Summary: 1 file(s) checked, 0 finding(s).
geometry 0
png 0
== log/review-export-sequence.txt
OK D:\projects\messy-property-data\docs\diagrams\review-export-sequence.html
self_check 0
Summary: 1 file(s) checked, 0 finding(s).
geometry 0
png 0
== log/tech-stack.txt
rendered D:\projects\messy-property-data\docs\diagrams\tech-stack.png
png 0
== log/upload-sequence.txt
OK D:\projects\messy-property-data\docs\diagrams\upload-sequence.html
self_check 0
Summary: 1 file(s) checked, 0 finding(s).
geometry 0
png 0
Shell cwd was reset to d:\projects\messy-property-data
```

</details>

<details><summary>Bash: Write the README section, rebuild the pictures and run every check</summary>

```
cd "~/AppData/Local/Temp/claude/s/303783969568/scratchpad" && export PYTHONUTF8=1
cat > fix2.py <<'EOF'
import sys
from pathlib import Path
def swap(file, pairs):
    p = Path(file); s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) == 1, (s.count(old), old)
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8", newline="\n")
swap("check_columns.py", [('"NOT NULL" not in rest))', 'c != pk and "NOT NULL" not in rest))')])
# The Render file has wide empty edges, so it needs a bigger size, not a crop.
swap("stack.py", [("""f'<img src="%%ICON_{i}%%" alt="">' for i in icons""",
 """f'<img src="%%ICON_{i}%%" alt=""{BIG if i == "render" else ""}>' for i in icons"""),
 ("TILES = {", """BIG = ' style="width:34px; height:34px; margin:-10px"'\nTILES = {""")])
section = '''## System design

Each picture has its source file beside it in [docs/diagrams/](docs/diagrams/).

### The whole system

![A React page in the browser sends requests to FastAPI, which runs in one Docker container on Render. FastAPI serves the built page, reads from Postgres, and calls the import and review steps. Those steps call the cleaning rules and save to Postgres.](docs/diagrams/architecture.png)

One container on Render serves both the page and the API, so there is only one thing to deploy.
The cleaning rules never touch the database, so they can be tested on their own.
Imports and review answers save through one path, and each is a single transaction.

### Upload a CSV and see the report

![The page posts the CSV to FastAPI. FastAPI checks the file and the rules clean each row. In one transaction it takes a lock, finds rows it already has, matches rows to houses and saves everything. The page then asks for the report and shows it.](docs/diagrams/upload-sequence.png)

The file is checked and cleaned before anything is saved, so a broken file changes nothing.
The lock makes imports take turns, and rows we already have are skipped.
If any step fails, the whole transaction is undone.

### Answer a review, then export

![The page loads the open questions and posts an answer. In one transaction FastAPI takes a lock, reads the question, asks the rules for the house's new status and saves the answer with its history. The page then downloads the ready houses as clean-houses.csv.](docs/diagrams/review-export-sequence.png)

This shows a "Which value is right?" question being approved or edited.
The answer, the house and the history line are saved together, or not at all.
The export holds only houses that are ready, so unanswered questions never leak into it.

### The five tables

![Five tables. An import has many raw rows. A raw row is about one property, or none if it was rejected. A property has many reviews and many changes. A change can name the raw row its new value came from.](docs/diagrams/data-model.png)

`properties` holds one clean record per house, and `raw_rows` keeps every new row exactly as it arrived.
`reviews` holds the questions and answers, and `changes` is the history of each house.
The database itself blocks a repeated row, a repeated house and a second open question about the same thing.

### Tech stack

![In the browser: TypeScript, React 19, Tailwind CSS and Zod. On Render: one Docker container with Python 3.13, FastAPI, SQLAlchemy, Pydantic and Alembic, next to PostgreSQL 17. For building and checking: Vite, Vitest, ESLint, Prettier, pytest, Ruff and mypy.](docs/diagrams/tech-stack.png)

The blue line is the path of a request, from the page to the database.
Alembic brings the tables up to date each time the app starts.
The bottom row builds and checks the code, and none of it runs in the live app.

'''
[9 more lines left out]
```

Output:

```
imports 12 columns match
raw_rows 9 columns match
properties 21 columns match
reviews 14 columns match
changes 10 columns match
tables match: True
links: [('changes', 'property_id', 'properties'), ('changes', 'raw_row_id', 'raw_rows'), ('raw_rows', 'import_id', 'imports'), ('raw_rows', 'property_id', 'properties'), ('reviews', 'property_id', 'properties')]
columns exit 0
      1 -rw-r--r-- 1 bhavy 197609 105595 Dec 23 19:24 architecture.png
      1 -rw-r--r-- 1 bhavy 197609 127297 Dec 23 19:24 upload-sequence.png
      1 -rw-r--r-- 1 bhavy 197609 134561 Dec 23 19:24 review-export-sequence.png
      1 -rw-r--r-- 1 bhavy 197609 213962 Dec 23 19:24 tech-stack.png
      1 -rw-r--r-- 1 bhavy 197609 253232 Dec 23 19:24 data-model.png
      4 Summary: 1 file(s) checked, 0 finding(s).
      4 geometry 0
      5 png 0
      1 rendered D:\projects\messy-property-data\docs\diagrams\tech-stack.png
      4 self_check 0
 M README.md
?? docs/diagrams/
 README.md | 44 ++++++++++++++++++++++++++++++++++++++++++++
 1 file changed, 44 insertions(+)
ok docs/diagrams/architecture.png
ok docs/diagrams/upload-sequence.png
ok docs/diagrams/review-export-sequence.png
ok docs/diagrams/data-model.png
ok docs/diagrams/tech-stack.png
no personal paths
```

</details>

All five tables match the migrations, column for column. Now I'll look at the four pictures I changed.

<details><summary>Read: d:\projects\messy-property-data\docs\diagrams\architecture.png</summary>

```
{
  "file_path": "d:\\projects\\messy-property-data\\docs\\diagrams\\architecture.png"
}
```

Output:

```
[image]
```

</details>

<details><summary>Read: d:\projects\messy-property-data\docs\diagrams\upload-sequence.png</summary>

```
{
  "file_path": "d:\\projects\\messy-property-data\\docs\\diagrams\\upload-sequence.png"
}
```

Output:

```
[image]
```

</details>

<details><summary>Read: d:\projects\messy-property-data\docs\diagrams\review-export-sequence.png</summary>

```
{
  "file_path": "d:\\projects\\messy-property-data\\docs\\diagrams\\review-export-sequence.png"
}
```

Output:

```
[image]
```

</details>

<details><summary>Read: d:\projects\messy-property-data\docs\diagrams\tech-stack.png</summary>

```
{
  "file_path": "d:\\projects\\messy-property-data\\docs\\diagrams\\tech-stack.png"
}
```

Output:

```
[image]
```

</details>

Written for: people opening the repo on GitHub, such as the challenge reviewers.

The five diagrams and the "System design" section are ready. Nothing is committed or pushed, and no app code changed.

#### The five images
| Picture | Source beside it |
|---|---|
| [architecture.png](docs/diagrams/architecture.png) | [architecture.html](docs/diagrams/architecture.html) |
| [upload-sequence.png](docs/diagrams/upload-sequence.png) | [upload-sequence.html](docs/diagrams/upload-sequence.html) |
| [review-export-sequence.png](docs/diagrams/review-export-sequence.png) | [review-export-sequence.html](docs/diagrams/review-export-sequence.html) |
| [data-model.png](docs/diagrams/data-model.png) | [data-model.html](docs/diagrams/data-model.html) |
| [tech-stack.png](docs/diagrams/tech-stack.png) | [tech-stack.html](docs/diagrams/tech-stack.html) |

#### The README section
It sits between "How it is built" and "Run it" in [README.md](README.md). Each image also has alt text.

> **The whole system.** One container on Render serves both the page and the API, so there is only one thing to deploy. The cleaning rules never touch the database, so they can be tested on their own. Imports and review answers save through one path, and each is a single transaction.
>
> **Upload a CSV and see the report.** The file is checked and cleaned before anything is saved, so a broken file changes nothing. The lock makes imports take turns, and rows we already have are skipped. If any step fails, the whole transaction is undone.
>
> **Answer a review, then export.** This shows a "Which value is right?" question being approved or edited. The answer, the house and the history line are saved together, or not at all. The export holds only houses that are ready, so unanswered questions never leak into it.
>
> **The five tables.** `properties` holds one clean record per house, and `raw_rows` keeps every new row exactly as it arrived. `reviews` holds the questions and answers, and `changes` is the history of each house. The database itself blocks a repeated row, a repeated house and a second open question about the same thing.
>
> **Tech stack.** The blue line is the path of a request, from the page to the database. Alembic brings the tables up to date each time the app starts. The bottom row builds and checks the code, and none of it runs in the live app.

#### What I checked
- **By eye:** I looked at every PNG. No text is cut off, and no arrow crosses another arrow or a box. In the sequence diagrams, arrows to Postgres pass over the cleaning rules' dashed line, which is normal for that type.
- **Tables:** all 66 columns, their types and the 5 links match what the migrations create.
- **Tests:** I didn't run the app's tests, because only the README and pictures changed.

#### Good to know
- **Left out of the tech stack to keep it readable:** React Router, Uvicorn, psycopg, python-multipart, pydantic-settings, httpx, Testing Library and jsdom.
- **Alembic** has a plain database icon, because I found no official logo.
- **Sequence length:** each one has 13 arrows, one over the skill's suggested limit. Without the extra one, FastAPI seemed to answer without reading the database.
- **PNG export** used your installed Chrome and a temporary copy of Playwright outside the project, so there is no new dependency.
- **Pushing to `develop`** may make Render redeploy the live app, because that is the branch it builds from.

Are you happy for me to commit this and push it to `develop`?

## Bhavya, 19:26

```
overall looks good, commit and push this to develop branch
```

## Claude, 19:26

<details><summary>Bash: Commit the README and diagrams, push to develop and confirm it arrived</summary>

```
git fetch --quiet origin && git status -sb && git add README.md docs/diagrams && git diff --cached --stat && git commit -q -F - <<'EOF'
Add system design diagrams to the README

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
EOF
git push origin develop 2>&1; echo "push exit $?"; git fetch --quiet origin; git status -sb; git log --oneline -2; git rev-parse HEAD origin/develop
```

Output:

```
## develop...origin/develop
 M README.md
?? docs/diagrams/
warning: in the working copy of 'docs/diagrams/tech-stack.html', CRLF will be replaced by LF the next time Git touches it
 README.md                                 |  44 +++++
 docs/diagrams/architecture.html           | 155 +++++++++++++++
 docs/diagrams/architecture.png            | Bin 0 -> 105595 bytes
 docs/diagrams/data-model.html             | 261 ++++++++++++++++++++++++++
 docs/diagrams/data-model.png              | Bin 0 -> 253232 bytes
 docs/diagrams/review-export-sequence.html | 165 ++++++++++++++++
 docs/diagrams/review-export-sequence.png  | Bin 0 -> 134561 bytes
 docs/diagrams/tech-stack.html             | 301 ++++++++++++++++++++++++++++++
 docs/diagrams/tech-stack.png              | Bin 0 -> 213962 bytes
 docs/diagrams/upload-sequence.html        | 164 ++++++++++++++++
 docs/diagrams/upload-sequence.png         | Bin 0 -> 127297 bytes
 11 files changed, 1090 insertions(+)
To https://github.com/bhavyasahithi07/messy-property-data.git
   453c0e0..4333418  develop -> develop
push exit 0
## develop...origin/develop
4333418 Add system design diagrams to the README
453c0e0 Add the README and the one-page AI and decision logs
4333418f5889994a46708fee3fe948793f4ef0e6
4333418f5889994a46708fee3fe948793f4ef0e6
```

</details>

It's pushed. I'll quickly check that GitHub serves the images and the live app still answers.

<details><summary>Bash: Check the images on GitHub and the live app's health</summary>

```
for n in architecture upload-sequence review-export-sequence data-model tech-stack; do curl -s -o /dev/null -m 30 -w "$n %{http_code} %{content_type}\n" "https://raw.githubusercontent.com/bhavyasahithi07/messy-property-data/develop/docs/diagrams/$n.png" & done
curl -s -m 100 -w "\nhealth %{http_code}\n" https://messy-property-data.onrender.com/api/health & wait
```

Output:

```
upload-sequence 200 image/png
review-export-sequence 200 image/png
architecture 200 image/png
tech-stack 200 image/png
data-model 200 image/png
{"status":"ok","database":"connected"}
health 200
```

</details>

The diagrams and the "System design" section are committed and pushed to `develop` as `4333418`. You can see them in the [README on GitHub](https://github.com/bhavyasahithi07/messy-property-data/blob/develop/README.md).

- **Images:** all five load from GitHub.
- **Live app:** it answers and its database is connected. I can't see your Render dashboard, so I don't know if this push started a redeploy or if one is still running. The app code is the same either way.

The README still has three `BHAVYA:` placeholders for you to fill in before you submit:
1. The video walkthrough link.
2. "The problem", in your own words.
3. The exported chat for phases 3 to 5 and finishing.

`docs/plan.md` also still needs the start time of your 24 hours, which the submission asks for.
