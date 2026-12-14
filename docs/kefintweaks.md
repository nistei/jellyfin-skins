# Getting a skin into KefinTweaks

In a fork of [ranaldsgift/KefinTweaks](https://github.com/ranaldsgift/KefinTweaks), add this to `skins` in `scripts/skinConfig.js`, above `// Add more skins here as needed`, and open a pull request against `experimental`, where new skins land first. Keycap was requested in ranaldsgift/KefinTweaks#212. `12` stands for Jellyfin 12 and newer.

```js
            {
                //Keycap by nistei
                //@import url('https://nistei.github.io/jellyfin-skins/keycap/keycap.css');
                name: 'Keycap',
                author: 'nistei',
                url: [
                    {
                        majorServerVersions: [12],
                        urls: [
                            'https://nistei.github.io/jellyfin-skins/keycap/keycap.css'
                        ]
                    },
                ],
                colorSchemes: [
                    {
                        name: 'Day',
                        url: 'https://nistei.github.io/jellyfin-skins/keycap/day.css'
                    },
                    {
                        name: 'Night',
                        url: 'https://nistei.github.io/jellyfin-skins/keycap/night.css'
                    }
                ]
            },
```

Releases reach KefinTweaks users without another pull request, because the addresses always serve the newest one.
