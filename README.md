# Jellyfin skins

Skins for the web interface of Jellyfin 12.

## Keycap

Paper, ink outlines and buttons that press down like keys. In Day and Night.

![Home page in Day](skins/keycap/screenshots/home-day.webp)
![Film page in Night](skins/keycap/screenshots/film-night.webp)
![Season page in Day](skins/keycap/screenshots/season-day.webp)
![Four pages on a phone](skins/keycap/screenshots/phones.webp)

The spotlight on the home page, the watchlist and the palette button come from [KefinTweaks](https://github.com/ranaldsgift/KefinTweaks). Keycap works without it and styles it when it is there.

## Installation

Use one of the two ways, not both.

### For everyone, as custom CSS

In Jellyfin, open **Dashboard → Branding**, paste one of these into **Custom CSS code** and save.

Day:

```css
@import url("https://nistei.github.io/jellyfin-skins/keycap/keycap.css");
```

Night:

```css
@import url("https://nistei.github.io/jellyfin-skins/keycap/keycap.css");
@import url("https://nistei.github.io/jellyfin-skins/keycap/night.css");
```

Day or Night, whichever the device is set to:

```css
@import url("https://nistei.github.io/jellyfin-skins/keycap/keycap.css");
@import url("https://nistei.github.io/jellyfin-skins/keycap/night.css") (prefers-color-scheme: dark);
```

`@import` lines have to stay above any other custom CSS. To uninstall, remove them.

### As a choice for each user, with KefinTweaks

1. In the **Dashboard**, open **KefinTweaks** in the side menu.
2. Edit **Skin Manager** and find **Skins JSON**.
3. Paste the block below and save. If there are skins in the field already, add only the part between the outer `[` and `]`, separated by a comma.
4. Reload Jellyfin, press the palette button at the top, choose **Keycap** and then **Day** or **Night**.

```json
[
  {
    "name": "Keycap",
    "author": "nistei",
    "url": [
      {
        "majorServerVersions": [12],
        "urls": ["https://nistei.github.io/jellyfin-skins/keycap/keycap.css"]
      }
    ],
    "colorSchemes": [
      { "name": "Day", "url": "https://nistei.github.io/jellyfin-skins/keycap/day.css" },
      { "name": "Night", "url": "https://nistei.github.io/jellyfin-skins/keycap/night.css" }
    ]
  }
]
```

## Good to know

- **Updates** arrive by themselves. To stay on one version, put it in every address: `…/jellyfin-skins/keycap/1.0.0/keycap.css`. The versions are listed under [Releases](https://github.com/nistei/jellyfin-skins/releases).
- **Fonts** are loaded from Google Fonts, the skin itself from GitHub Pages. Each browser that shows the skin contacts both.
- **Apps** show the skin only if they use Jellyfin's web interface. Native apps, such as most TV apps, keep their own look.

## License

[MIT](LICENSE): do what you like with it, just keep the license text with copies. The film and series artwork in the screenshots belongs to its owners.

Want to change a skin or add one? See [CONTRIBUTING.md](CONTRIBUTING.md).
