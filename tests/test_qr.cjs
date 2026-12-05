'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const qr = require('../docs/assets/qr.js');

const production = 'https://example.github.io/course/prezentare/#slide-34';
const preview = 'https://example.github.io/course/preview/pr-11/prezentare/#slide-34';

test('relative URLs use the actual page and preserve the preview prefix', () => {
  assert.equal(qr.resolveHref('../bibliografie/', production), 'https://example.github.io/course/bibliografie/');
  assert.equal(qr.resolveHref('../bibliografie/', preview), 'https://example.github.io/course/preview/pr-11/bibliografie/');
  assert.equal(qr.resolveHref('../bibliografie/?lang=ro#sources', preview), 'https://example.github.io/course/preview/pr-11/bibliografie/?lang=ro#sources');
  assert.equal(qr.resolveHref('../bibliografie/', 'https://teacher.example/course/prezentare/index.html'), 'https://teacher.example/course/bibliografie/');
  assert.equal(qr.resolveHref('../seminar/', 'http://localhost:8000/prezentare/'), 'http://localhost:8000/seminar/');
});

test('offline links use a configured public site, never a file URL', () => {
  assert.equal(qr.resolveHref('../bibliografie/', 'file:///tmp/deck.html', 'https://teacher.github.io/copy'), 'https://teacher.github.io/copy/bibliografie/');
  assert.equal(qr.resolveHref('../bibliografie/', 'file:///tmp/deck.html'), null);
  assert.equal(qr.resolveHref('https://example.org/a', 'file:///tmp/deck.html'), 'https://example.org/a');
});

test('non-web URLs, credentials and protocol-relative URLs are rejected', () => {
  for (const raw of ['javascript:alert(1)', 'data:text/html,test', 'file:///tmp/a', '//example.org/x',
    'https://u:p@example.org', 'https://example.org/a\\b', 'https://example.org/a\nb', 'mailto:a@example.org']) {
    assert.equal(qr.resolveHref(raw, preview), null, raw);
  }
});

test('matrix is a square QR symbol and changes when destination changes', () => {
  const a = qr.matrix(qr.resolveHref('../bibliografie/', production));
  const b = qr.matrix(qr.resolveHref('../bibliografie/', preview));
  assert.ok(a.length >= 21 && (a.length - 21) % 4 === 0);
  assert.ok(a.every(row => row.length === a.length && row.every(v => typeof v === 'boolean')));
  assert.notDeepEqual(a, b);
  assert.deepEqual(a.slice(0,7).map(row => row.slice(0,7).map(Number).join('')),
    ['1111111','1000001','1011101','1011101','1011101','1000001','1111111']);
  assert.throws(() => qr.matrix('x'.repeat(1025)), /prea lung/);
});

test('graphic uses DOM SVG only and preserves four white modules on all sides', () => {
  const doc = {createElementNS(namespace, tag) {
    return {namespace, tag, attrs: {}, children: [], setAttribute(k,v) {this.attrs[k]=v;}, append(child){this.children.push(child);}};
  }};
  const url = qr.resolveHref('../bibliografie/', preview);
  const size = qr.matrix(url).length + 8;
  const svg = qr.graphic(doc, url);
  assert.equal(svg.tag, 'svg');
  assert.equal(svg.attrs.viewBox, '0 0 ' + size + ' ' + size);
  assert.equal(svg.attrs['aria-hidden'], 'true');
  assert.equal(svg.children[0].attrs.fill, '#fff');
  assert.equal(svg.children[1].attrs.fill, '#000');
  assert.match(svg.children[1].attrs.d, /^M4 4h1v1h-1z/);
});
