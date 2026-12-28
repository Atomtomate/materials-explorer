// Usage from any directory: node path/to/status.cjs [--json] [C M D S]
// Reads sibling Markdown files only. Filters limit rows, never the gate checks.
const fs = require('node:fs')
const path = require('node:path')

const cards = { C: 'COMPONENTS.md', M: 'MATERIALS.md', D: 'DIMENSIONS.md', S: 'SCENES.md' }
const read = file => fs.readFileSync(path.join(__dirname, file), 'utf8').trim().split(/\r?\n/).map(line => line.trimEnd())
const firstOpen = tasks => tasks.find(task => !task.checked) ?? null
const brief = task => task.id + ' ' + task.text.split(/(?<=[.!?])\s+/)[0]

function checklist(file, lines, prefix) {
  const heading = prefix === 'I' ? '## Checkpoints' : '## Work queue'
  const start = lines.indexOf(heading)
  if (start < 0 || lines.lastIndexOf(heading) !== start) throw Error(`${file} needs one "${heading}" section`)
  const tasks = []
  for (const line of lines.slice(start + 1)) {
    if (line.startsWith('## ')) break
    if (!line) continue
    const match = /^- \[([ xX])\] ([A-Z](?:0|[1-9]\d*))\s+(\S.*)$/.exec(line)
    if (!match || !match[2].startsWith(prefix)) throw Error(`${file} has an invalid task: ${line}`)
    const [, mark, id, text] = match
    if (tasks.some(task => task.id === id)) throw Error(`${file} repeats ${id}`)
    tasks.push({ id, checked: mark !== ' ', text })
  }
  if (tasks[0]?.id !== prefix + '0') throw Error(`${file} must start its checklist with ${prefix}0`)
  return tasks
}

function stream([id, file]) {
  const lines = read(file)
  const heading = '# ' + id + ' · '
  const name = lines[0].startsWith(heading) && lines[0].slice(heading.length).trim()
  if (!name) throw Error(`${file} needs a heading beginning with "${heading}"`)
  function field(label) {
    const key = '**' + label + '**'
    const matches = lines.filter(line => line.startsWith(key))
    const value = matches[0]?.slice(key.length).trim()
    if (matches.length !== 1 || !value) throw Error(`${file} needs one ${label} value`)
    return value
  }
  const tasks = checklist(file, lines, id)
  const implementation = tasks.slice(1)
  if (!implementation.length) throw Error(`${file} has no implementation tasks`)
  return {
    id, name, file, status: field('Status'), owner: field('Owner'),
    updated: field('Updated'), blockedBy: field('Blocked by'),
    baselineVerified: tasks[0].checked,
    completed: implementation.filter(task => task.checked).length,
    total: implementation.length, next: firstOpen(tasks), tasks
  }
}

function integration(streams) {
  const file = 'INTEGRATION.md'
  const tasks = new Map(streams.flatMap(s => s.tasks.map(t => [t.id, t.checked])))
  const gates = checklist(file, read(file), 'I')
  for (const gate of gates) {
    const clause = gate.text.match(/\bNeeds ([A-Z]\d+(?:, [A-Z]\d+)*)\.$/)
    if (!clause && (/\bNeeds\b/.test(gate.text) || /\bneeds\s+[a-z]\d+\b/i.test(gate.text))) {
      throw Error(`${file} has an invalid Needs list for ${gate.id}`)
    }
    gate.needs = clause ? clause[1].split(', ') : []
    gate.outstanding = gate.needs.filter(id => {
      if (!tasks.has(id)) throw Error(`${file} references unknown task ${id} in ${gate.id}`)
      return !tasks.get(id)
    })
    if (gate.checked && gate.outstanding.length) {
      throw Error(`${file} marks ${gate.id} complete but still needs ${gate.outstanding.join(', ')}`)
    }
  }
  return { file, next: firstOpen(gates), gates }
}

function main(args) {
  const ids = args.filter(arg => arg !== '--json').map(arg => arg.toUpperCase())
  if (ids.some(id => !Object.hasOwn(cards, id))) throw Error('Usage: node status.cjs [--json] [C M D S]')
  const all = Object.entries(cards).map(stream)
  const streams = all.filter(s => !ids.length || ids.includes(s.id))
  const shared = integration(all)
  if (args.includes('--json')) return console.log(JSON.stringify({ streams, integration: shared }, null, 2))
  console.log('Stream | Status | Owner | Updated | Baseline | Implementation | Next')
  for (const s of streams) {
    const blocked = s.blockedBy === 'None' ? '' : ' (blocked by ' + s.blockedBy + ')'
    const baseline = s.id + '0 [' + (s.baselineVerified ? 'x' : ' ') + ']'
    console.log([s.id + ' · ' + s.name, s.status + blocked, s.owner, s.updated, baseline,
      s.completed + '/' + s.total, s.next ? brief(s.next) : 'Complete'].join(' | '))
  }
  const gate = shared.next
  if (!gate) return console.log('All shared gates complete.')
  const pending = gate.outstanding.join(', ')
  console.log('Next gate ' + brief(gate) + (pending ? ' | Waiting on ' + pending : ' | Ready for review'))
}

try {
  main(process.argv.slice(2))
} catch (error) {
  console.error('status.cjs: ' + error.message)
  process.exitCode = 1
}
