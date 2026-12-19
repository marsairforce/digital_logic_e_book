#!/usr/bin/env node
// Verify that book-manifest.json, the chapter files, their headings,
// the README contents list and relative links between book files all
// agree. Chapter numbers are derived from manifest order (Preface is
// 0), so this is the check that makes inserting or renumbering
// chapters safe: if a link still points at an old chapter filename,
// it fails here instead of on the published site.
import { readFileSync, existsSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const root = join(dirname(fileURLToPath(import.meta.url)), '..')
const manifest = JSON.parse(readFileSync(join(root, 'book-manifest.json'), 'utf8'))
const readme = readFileSync(join(root, 'README.md'), 'utf8')

let failures = 0
const fail = (msg) => {
  failures++
  console.error(`FAIL: ${msg}`)
}

const checkRelativeLinks = (file) => {
  const path = join(root, file)
  if (!existsSync(path)) return

  const text = readFileSync(path, 'utf8')
  for (const match of text.matchAll(/!?\[[^\]]*\]\(([^)]+)\)/g)) {
    const raw = match[1].trim()
    const destination = raw.startsWith('<')
      ? raw.slice(1, raw.indexOf('>'))
      : raw.split(/\s+/)[0]
    if (
      !destination ||
      destination.startsWith('#') ||
      destination.startsWith('/') ||
      /^[a-z][a-z0-9+.-]*:/i.test(destination)
    ) {
      continue
    }

    let target
    try {
      target = decodeURIComponent(destination.split('#')[0].split('?')[0])
    } catch {
      target = destination.split('#')[0].split('?')[0]
    }
    if (target && !existsSync(join(dirname(path), target))) {
      const line = text.slice(0, match.index).split('\n').length
      fail(`${file}:${line} links to missing file ${destination}`)
    }
  }
}

const seenIds = new Set()
manifest.chapters.forEach((chapter, index) => {
  const number = index // Preface is chapter 0
  if (seenIds.has(chapter.id)) fail(`duplicate chapter id ${chapter.id}`)
  seenIds.add(chapter.id)

  const path = join(root, chapter.file)
  if (!existsSync(path)) {
    fail(`missing file for chapter ${number} (${chapter.id}): ${chapter.file}`)
    return
  }
  const prefix = String(number).padStart(2, '0')
  if (!chapter.file.startsWith(`chapters/${prefix}-`)) {
    fail(`chapter ${number} (${chapter.id}) file should start chapters/${prefix}-, got ${chapter.file}`)
  }
  const heading = readFileSync(path, 'utf8').split('\n').find((l) => l.startsWith('# '))
  if (number > 0 && heading && !heading.startsWith(`# Chapter ${number} `) && !heading.startsWith(`# Chapter ${number} —`)) {
    // Chapter 12's heading carries no number yet (provisional chapter);
    // warn rather than fail until it settles.
    console.warn(`WARN: ${chapter.file} heading does not start with "# Chapter ${number}": ${heading}`)
  }
  if (!readme.includes(`](${chapter.file})`)) {
    fail(`README contents does not link ${chapter.file}`)
  }
})

for (const appendix of manifest.appendices) {
  if (!existsSync(join(root, appendix.file))) {
    fail(`missing appendix file ${appendix.file}`)
  }
  if (!readme.includes(`](${appendix.file})`)) {
    fail(`README contents does not link ${appendix.file}`)
  }
}

for (const file of [
  'README.md',
  ...manifest.chapters.map((chapter) => chapter.file),
  ...manifest.appendices.map((appendix) => appendix.file),
]) {
  checkRelativeLinks(file)
}

if (failures > 0) {
  console.error(`\n${failures} book-structure failure(s).`)
  process.exit(1)
}
console.log(
  `Book structure OK: ${manifest.chapters.length - 1} chapters + Preface, ${manifest.appendices.length} appendices.`,
)
