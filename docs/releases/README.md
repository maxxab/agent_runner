# Publish Agent Runner to PyPI

Publish the `maxxab-agent-runner` distribution from a reviewed commit on
`maxxab/agent_runner`'s `main`. Release tags use `v` followed by the exact
version in `pyproject.toml`, including any release-candidate suffix.

## Prepare and tag the release

1. Confirm the checkout is clean, the release commit is on GitHub's `main`,
   and the version and tag are available. Check the version-specific
   [PyPI JSON API](https://docs.pypi.org/api/json/#get-a-release).
2. Validate the changelog and run the
   [package checks](../../.github/workflows/package.yml). These run unit tests,
   check wheel and source metadata, compare the direct wheel with the wheel
   rebuilt from the source distribution, and verify installation of the release wheel.
3. Validate the tag with `python3 scripts/check_release.py tag "$TAG"`. Create
   the matching tag on the reviewed commit and push that exact tag to `origin`.
4. Follow the [Verified PyPI release workflow](../../.github/workflows/release.yml)
   for the pushed tag. Its package job stores the tested wheel, source archive,
   and `SHA256SUMS`. The publish job verifies the manifest and uploads those
   files through Trusted Publishing using the `pypi` environment.

## Recover a failed upload

- If the source or package job fails, diagnose the failing check before
  publishing. For a confirmed transient failure, rerun the failed job on the
  same tag. If the source needs a correction, use a new candidate version and tag.
- If PyPI returns `invalid-publisher`, check the Trusted Publisher registration
  for owner `maxxab`, repository `agent_runner`, workflow `release.yml`, and
  environment `pypi`. Rerun the publish job once the registration matches.
  [PyPI troubleshooting](https://docs.pypi.org/trusted-publishers/troubleshooting/#token-minting)
- For an authorized manual upload, download the release artifact from the
  successful package job of the tagged run into a private directory. Its
  name is `release-<commit SHA>`.
  Check `sha256sum --check --strict SHA256SUMS` from that directory and use
  the two exact filenames in the manifest. Reconcile the version's current
  PyPI file list and hashes before any retry. Use an existing authorized
  project-scoped credential through Twine's configured credential source.
  Run `uvx --from twine==7.0.0 twine upload --repository pypi --non-interactive "$WHEEL" "$SDIST"`
  with the verified artifact paths.
  [Twine upload documentation](https://twine.readthedocs.io/en/stable/index.html#twine-upload)

## Verify and record the release

1. Verify the version-specific PyPI JSON lists the expected wheel and source
   archive and that their SHA-256 digests match the tagged artifact manifest.
   Record how the files were uploaded and whether provenance is available.
2. From a fresh disposable Git project and isolated user home, run the setup
   command in the [owner guide](../project-owner.md) with the exact public
   version. Verify the project-local runner version, CLI help, installed skill
   and idle state.
3. Record the tag, commit, workflow run, file hashes, smoke check results,
   and qualification limits in a release record in this directory. Update the
   owner guide and maintainer handoff if the published installation guidance changed.
