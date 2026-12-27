# Source migration after the first installer release

Keep the existing directories during the installer rollout. Migrate each group in a separate change once the clean-machine tests pass. Avoid changing the file layout and rendering behavior at the same time.

1. Centralize public URLs, worker inputs and the release file list. Keep the root index and offline relative links. Publish the legacy editor paths as redirects that preserve query parameters and the design fragment.
2. Move the homepage, cabinet, instrument, dial, catalog and shared browser code to `app/`. Keep public fonts and image files in `assets/`, and editable designs in `examples/`. Test every example from disk and over localhost.
3. Move HTTP, CLI, MCP, jobs and storage into `server/`. Keep forwarding entry points at the old commands. Preserve model IDs, API operations, default port, lock semantics and browser storage keys.
4. Move Python workers, materials, environments, components and setup to `renderer/`. Map the existing logical names in render manifests to the new physical paths. Compare old exports, preview hashes and cache keys before accepting the change.
5. Collect placement experiments and research in `studies/`, tests in `tests/` and maintainer notes in `docs/`. Keep packaging and checks under `tools/`. Remove a duplicate only after tracing dynamic references, offline links, archive inputs and licence notices.

Each step runs the release checks, editor navigation tests and real renders for cabinet, instrument and station. Keep the previous release available until old shared links, exported packages and automation clients have passed replay tests.
