# Development

Use Node.js 22 or later and pnpm. Run these commands from the repository root.

~~~sh
pnpm run setup
pnpm start
~~~

The launcher opens the homepage and reuses a running copy. Stop a source launch with Ctrl+C. The Windows shortcuts inside the studio still open a specific editor. To preview the site without a server, open [index.html](../index.html).

For new images follow the [Python and Blender instructions](../desk/materials/studio/composer/RENDERER.md). Run `pnpm run check:renderer` to make a new 720-pixel image without using the cache.

## Checks

- `pnpm test` runs the Node regression suite.
- `pnpm run check` checks the release files, examples, browser service and preview hashes.
- The [verification list](../desk/materials/studio/composer/README.md#verification) covers browser checks, real renders and rebuilding previews.

## Automation

The [Concepts library over MCP](../desk/materials/studio/concepts/README.md#design-briefs-over-mcp) lets an agent start with a design problem and combine techniques. After setup, run `node desk/materials/studio/composer/examples/mcp-config.cjs` for a local client entry. Reconnect existing clients to pick up the instructions, `catalog` options and resources.

Use the [cabinet commands](../desk/materials/studio/composer/AGENT-API.md), [instrument and station commands](../desk/materials/studio/library/AGENTS-API.md) or [volume dial commands](../desk/materials/studio/patterns/README.md). The editors send validated designs to a local Node service. The command line and MCP use the same operations. A separate worker builds each type of scene. The workers share the Python environment, queue and image cache.

## Reference

[Research notebook](../desk/materials/studio/DESIGN.md) · [Material sources](../desk/materials/studio/catalog/README.md) · [Placement experiments](../desk/materials/studio/library/trial/README.md) · [Roadmap](../desk/materials/studio/ROADMAP.md) · [Development records](../desk/materials/studio/workstreams/README.md) · [Packaging](release.md) · [Source migration](layout.md)
