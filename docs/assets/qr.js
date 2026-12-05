/* Local QR presentation helper. No remote service, HTML injection, or URL fetch. */
(function (root, factory) {
  'use strict';
  if (typeof module === 'object' && module.exports) {
    module.exports = factory(require('./vendor/qrcode.js'));
  } else {
    root.CDA_QR = factory(root.qrcode);
  }
}(typeof globalThis !== 'undefined' ? globalThis : this, function (encoder) {
  'use strict';

  function resolveHref(href, pageHref, offlineSite) {
    if (typeof href !== 'string' || !href.trim() ||
        /[\u0000-\u0020\u007f\\]/.test(href) || href.startsWith('//')) return null;
    try {
      let base = new URL(pageHref);
      if (base.protocol === 'file:' && offlineSite) {
        const site = new URL(offlineSite);
        if (!['https:', 'http:'].includes(site.protocol) || site.username || site.password) return null;
        site.search = ''; site.hash = '';
        if (!site.pathname.endsWith('/')) site.pathname += '/';
        base = new URL('prezentare/', site);
      }
      const result = new URL(href, base);
      if (!['https:', 'http:'].includes(result.protocol) || result.username || result.password) return null;
      return result.href;
    } catch (_) {
      return null;
    }
  }

  function matrix(url) {
    if (typeof encoder !== 'function') throw new Error('Generatorul QR nu este disponibil.');
    if (typeof url !== 'string' || url.length > 1024) throw new Error('Adresa QR este prea lungă.');
    const code = encoder(0, 'M');
    code.addData(url, 'Byte');
    code.make();
    const size = code.getModuleCount();
    return Array.from({length: size}, (_, row) =>
      Array.from({length: size}, (_, col) => code.isDark(row, col)));
  }

  function graphic(doc, url) {
    const data = matrix(url);
    const quiet = 4;
    const size = data.length + 2 * quiet;
    const ns = 'http://www.w3.org/2000/svg';
    const svg = doc.createElementNS(ns, 'svg');
    svg.setAttribute('viewBox', '0 0 ' + size + ' ' + size);
    svg.setAttribute('width', String(size));
    svg.setAttribute('height', String(size));
    svg.setAttribute('class', 'qr-graphic');
    svg.setAttribute('shape-rendering', 'crispEdges');
    svg.setAttribute('aria-hidden', 'true');
    svg.setAttribute('focusable', 'false');
    const background = doc.createElementNS(ns, 'rect');
    background.setAttribute('width', String(size));
    background.setAttribute('height', String(size));
    background.setAttribute('fill', '#fff');
    svg.append(background);
    let pathData = '';
    for (let row = 0; row < data.length; row++) {
      for (let col = 0; col < data.length; col++) {
        if (data[row][col]) pathData += 'M' + (col + quiet) + ' ' + (row + quiet) + 'h1v1h-1z';
      }
    }
    const path = doc.createElementNS(ns, 'path');
    path.setAttribute('d', pathData);
    path.setAttribute('fill', '#000');
    svg.append(path);
    return svg;
  }

  return {resolveHref, matrix, graphic};
}));
