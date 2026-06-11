#!/usr/bin/env node
/**
 * capture.js — Phase K 홍보 카드뉴스 PNG 캡처
 *
 * slide-preview.html 의 각 `<section class="slide" data-slide="N">` 을
 * 1080×1080 PNG 으로 캡처한다 (slide-1.png ~ slide-N.png).
 *
 * 사용:
 *   node capture.js <preview.html 경로> <출력 디렉토리>
 *
 * puppeteer 미설치 시 에러 P-1 으로 graceful 종료(exit 3) — PNG 없이 안내만.
 */
'use strict';

const fs = require('fs');
const path = require('path');

const SLIDE_SIZE = 1080; // 1080×1080

function fail(code, msg) {
  console.error(msg);
  process.exit(code);
}

async function main() {
  const [, , htmlArg, outArg] = process.argv;

  if (!htmlArg || !outArg) {
    fail(2, 'Usage: node capture.js <preview.html> <out_dir>');
  }

  const htmlPath = path.resolve(htmlArg);
  const outDir = path.resolve(outArg);

  if (!fs.existsSync(htmlPath)) {
    fail(2, `[K] preview HTML not found: ${htmlPath}`);
  }
  fs.mkdirSync(outDir, { recursive: true });

  // P-1: puppeteer 미설치 graceful 처리
  let puppeteer;
  try {
    puppeteer = require('puppeteer');
  } catch (err) {
    fail(
      3,
      '[K][P-1] puppeteer 가 설치되지 않아 PNG 캡처를 건너뜁니다.\n' +
        '  → `npm i puppeteer` 후 다시 실행하세요. ' +
        'slides.md / slide-preview.html 는 그대로 사용할 수 있습니다.'
    );
  }

  const browser = await puppeteer.launch({
    headless: 'new',
    args: ['--no-sandbox', '--disable-setuid-sandbox'],
  });

  try {
    const page = await browser.newPage();
    await page.setViewport({ width: SLIDE_SIZE, height: SLIDE_SIZE, deviceScaleFactor: 2 });
    await page.goto('file://' + htmlPath, { waitUntil: 'networkidle0' });

    const slideCount = await page.$$eval('.slide', (els) => els.length);
    if (slideCount === 0) {
      fail(2, '[K] preview 에 .slide 요소가 없습니다.');
    }

    const handles = await page.$$('.slide');
    const written = [];
    for (let i = 0; i < handles.length; i += 1) {
      const out = path.join(outDir, `slide-${i + 1}.png`);
      await handles[i].screenshot({ path: out });
      written.push(out);
    }

    console.log(`[K] captured ${written.length} slide(s):`);
    written.forEach((p) => console.log('  ' + p));
  } finally {
    await browser.close();
  }
}

main().catch((err) => {
  fail(1, '[K] capture failed: ' + (err && err.stack ? err.stack : err));
});
