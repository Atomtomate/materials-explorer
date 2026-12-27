# Building desktop downloads

Run **Build desktop downloads** manually in GitHub Actions to test packaging. The workflow uploads artifacts only after licence review because [signed-in users with read access can download workflow artifacts](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/download-workflow-artifacts). It builds Windows x64 and ARM64 installers, an Apple silicon DMG and an x64 Linux AppImage. An ordinary manual build uses a test version and publishes nothing. Its renderer is tested from the matching artifact before publication. The app’s public download link requires a published tag.

The workflow packages a private Node runtime with the editor and production libraries. The optional download contains Python, Blender, runtime dependencies, worker code, fonts and the eleven texture files. Each app carries the expected download size and SHA-256 digest. The catalog displays reduced copies of the original images. **Get original files** retrieves the full collection.

## Before publishing

1. Review the [third-party record](../THIRD_PARTY.md), [Blender licensing guidance](https://www.blender.org/support/faq/), worker scripts, artwork and all redistributed binaries. Record the approved licence terms, notices and corresponding source distribution for this version. Set the repository variable `LICENCES_REVIEWED` to the full reviewed commit SHA. Review each new commit separately. [GPL-3.0-only](../LICENSE) covers project code. Artwork and third-party materials retain their terms.
2. Configure Windows signing with `WINDOWS_SIGNING_PFX` (base64) and `WINDOWS_SIGNING_PASSWORD`. For macOS set `APPLE_P12` (base64), `APPLE_P12_PASSWORD`, `APPLE_IDENTITY`, `APPLE_ID`, `APPLE_TEAM` and `APPLE_PASSWORD` (app-specific).
3. Tag a reviewed commit with a version such as `v1.0.0`. Tagged builds require signing. Once all targets pass, the workflow creates a draft if the licence review is complete. Confirm the application files, four renderer archives, original catalog, checksums, source distribution and notices are present before publishing.
4. Test each downloaded installer on a clean machine. Verify the default browser opens, a second launch reuses the service, and a user can enable, cancel, retry and remove rendering. Test all three editors, a ZIP round trip and an offline restart. If needed, direct users to the previous release. Never replace a renderer archive under an existing tag.

## Unsigned previews

On the reviewed main commit, dispatch the build with a new preview version such as `v0.1.0-preview.1`. This builds a clearly labelled unsigned prerelease, independent of signed production tags. The workflow tests all four targets, verifies the asset list, generates checksums and opens a draft for review. Check the draft before publishing. The exact tag is embedded in the renderer URLs. Keep it unchanged.

If GitHub denies draft creation after all four builds pass, keep their artifacts. Create the preview tag on the reviewed commit and save an empty prerelease draft targeting that commit, using [the preview notes](preview.md). Run **Build desktop downloads** on main with the same preview version and the original run ID in **attach_run**. It checks the tag, draft, reviewed commit and build results, then attaches the files and checksums without rebuilding or publishing.

## Runtime files

The app stores per-version data under Materials Explorer in the user's local application data directory on Windows, Application Support on macOS and XDG data home on Linux. Installation verifies the fixed release archive before unpacking it. Only a successful test render activates a new copy. Repair leaves the previous installation active if the test fails. Removal targets the active renderer directory. Saved designs, exports and caches are independent.

For a private offline installation set `MATERIALS_RENDERER_ARCHIVE` to the matching archive path before launching. The app verifies its size and checksum exactly as it would for a download. Choose **Quit app** on the homepage under renderer settings to stop the service.

Source checkouts continue to use the studio's private work directory. The [manual renderer guide](../desk/materials/studio/composer/RENDERER.md) covers custom Python environments.
