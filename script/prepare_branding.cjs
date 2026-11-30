/** Render the supplied Advatek vector artwork into Home Assistant brand assets. */
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const sharp = require('sharp');

async function main() {
  const [source, output] = process.argv.slice(2);
  if (!source || !output) throw new Error('Usage: node script/prepare_branding.cjs SOURCE_LOGO_PACK NEW_OUTPUT');
  fs.mkdirSync(output, { recursive: false });
  const originals = {
    icon: path.join(source, 'Icon/SVG/Black A Logo.svg'),
    dark_icon: path.join(source, 'Icon/SVG/White A Logo.svg'),
    logo: path.join(source, 'Logo without Tagline/SVG/Advatek_Logo_CMYK.svg'),
    dark_logo: path.join(source, 'Logo without Tagline/SVG/Advatek_Logo_White.svg'),
  };
  const report = { sharp: sharp.versions, sources: {}, outputs: {} };
  for (const [name, file] of Object.entries(originals)) {
    const original = fs.readFileSync(file);
    const sha256 = crypto.createHash('sha256').update(original).digest('hex');
    report.sources[name] = { file: path.relative(source, file), sha256 };
    let vector = original.toString('utf8');
    if (name.endsWith('logo')) {
      // Trim the supplied vector viewport to the wordmark's path bounds.
      vector = vector.replace('viewBox="0 0 311.81 64.2"', 'viewBox="14.17 14.2 283.06 36.12"');
      if (vector === original.toString('utf8')) throw new Error('Unexpected wordmark viewport');
    }
    fs.writeFileSync(path.join(output, name + '.svg'), vector, { flag: 'wx' });
    for (const scale of [1, 2]) {
      const filename = name + (scale === 2 ? '@2x' : '') + '.png';
      const height = 256 * scale;
      const width = name.endsWith('icon') ? height : Math.round(height * 283.06 / 36.12);
      const png = await sharp(Buffer.from(vector), { density: 600 })
        .resize(width, height, { fit: 'fill' })
        .ensureAlpha()
        .png({ compressionLevel: 9, progressive: true, adaptiveFiltering: true })
        .toBuffer();
      fs.writeFileSync(path.join(output, filename), png, { flag: 'wx' });
      report.outputs[filename] = { width, height, sha256: crypto.createHash('sha256').update(png).digest('hex') };
    }
    if (crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex') !== sha256) {
      throw new Error('Original artwork changed during rendering');
    }
  }
  fs.writeFileSync(path.join(output, 'provenance.json'), JSON.stringify(report, null, 2) + '\n', { flag: 'wx' });
}

main().catch(error => { console.error(error); process.exitCode = 1; });
