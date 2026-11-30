# Advatek PixLite Mk3 branding

`core_integrations/advatek_pixlite` contains the eight PNG files for the proposed Home Assistant Core integration: normal and dark icon/logo variants at standard and double resolution. Copy that directory into the same path of the Home Assistant brands repository. Do not include `source` or this README in its domain directory.

The artwork comes from Advatek's dealer logo pack, using the supplied A icon and wordmark without a tagline. No new logo was generated. Vector path geometry and colours are preserved; only the wordmark viewport is trimmed to its path bounds before rasterization. Original source files remain unchanged. `source/provenance.json` records the original relative filenames, SHA-256 hashes, renderer versions and PNG hashes.

The icon sizes are 256 x 256 and 512 x 512. Logos are 2006 x 256 and 4012 x 512, retaining the supplied wordmark's proportions. All outputs use full-colour PNG, alpha transparency, lossless compression and progressive encoding. Light and dark variants are separate, with no Home Assistant imagery or Community Labs banner substituted for the product brand.

Regenerate into a new directory with Node.js and Sharp available:

```powershell
node script/prepare_branding.cjs C:/path/to/the/Advatek/Logo/pack C:/path/to/a/new/output
```

The script refuses an existing output directory, writes new files only and verifies the source hashes again after rendering. The wordmark viewport is specific to the recorded source revision; review a changed source before reusing it.

These assets identify Advatek products. The integration's Apache 2.0 source-code licence does not grant trademark rights. This prepared contribution does not imply Home Assistant acceptance or certification. The upstream rule remains pending until the corresponding branding contribution is linked and reviewed.

Requirements: [Home Assistant brands](https://github.com/home-assistant/brands#image-specification), checked on 30 November 2026.
