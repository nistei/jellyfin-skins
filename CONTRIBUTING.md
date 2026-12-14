# Working on the skins

## Layout

```
skins/<skin>/
  skin.json        name, author, Jellyfin versions, colour schemes
  CHANGELOG.md     one "## 1.2.3" section per release
  src/*.css        joined in file name order into <skin>.css
  schemes/*.css    one file per colour scheme, named like it in lower case
  assets/*.svg     used in CSS as asset("name.svg"), built in as a data URI
  screenshots/
```

`skins/keycap/src/30-kefintweaks-colors.css` is generated: `python scripts/kefintweaks_colors.py <KefinTweaks checkout>`.

## Try a change

```
python scripts/build.py --serve
```

Use `http://localhost:8123/keycap/keycap.css` in a test Jellyfin and reload the page after a change. It needs Python 3.10 or newer and nothing else.

## Release a skin

Changes on `main` reach nobody until they are released.

1. Add a `## 1.2.3` section to the skin's `CHANGELOG.md` and push to `main`.
2. Run **Actions → Release → Run workflow** with the skin's folder name and the version, or:
   `gh workflow run release.yml -f skin=keycap -f version=1.2.3`

The workflow checks the skin, creates the tag `keycap-v1.2.3` with a GitHub release and publishes the site. Every release stays available at `/<skin>/<version>/`, the newest one is also at `/<skin>/`. Each skin has its own version numbers.

Only once, before the first release: set **Settings → Pages → Source** to **GitHub Actions**.

To undo a bad release, delete it together with its tag and run the **Pages** workflow.

## Add a skin

1. Create `skins/<skin>/` as shown above. The folder name becomes the address, so it stays as it is after the first release.
2. KefinTweaks always applies a skin's first colour scheme. List the default look first; its file may contain just a comment.
3. Add it to `README.md` with screenshots. Take them on a server without personal data.
4. Release it as `1.0.0`. It is added to `kefintweaks.json` on the site by itself.

## KefinTweaks

KefinTweaks keeps its built-in skins in `scripts/skinConfig.js`. [docs/kefintweaks.md](docs/kefintweaks.md) has the entry to propose there.
