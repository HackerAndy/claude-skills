import { expect, test } from 'claude-code/testing'

// the test runner has timers; the mod's type library doesn't declare them
declare const setTimeout: (run: () => void, ms: number) => unknown

const STATUS = [' M src/app.ts', '?? notes.md', ' D old.txt', 'UU merge.ts', ''].join('\0')
const FILES = ['src/app.ts', 'src/util.ts', 'notes.md', 'old.txt', 'merge.ts', 'README.md', ''].join('\0')

test('Windows paths: project files stay in the tree, outside files get a short label', async ($, on) => {
  on('ui.open', async () => ({ value: { isPlaced: true } }))
  on('session.cwd', async () => ({ value: 'C:\\Users\\me\\code\\ai-sdlc' }))
  on('process.run', async (_$, e) => {
    const argv = e.argv.join(' ')
    const inProject = !(e as { init?: { cwd?: string } }).init?.cwd
    const out = argv.includes('rev-parse') ? 'C:/Users/me/code/ai-sdlc\n' : argv.includes('ls-files') ? ['src/util.ts', ''].join('\0') : ''
    const exitCode = argv.includes('rev-parse') && !inProject ? 128 : 0
    return { value: { exitCode, stdout: exitCode ? '' : out, stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
  })
  on('tool.call', async () => ({ result: { type: 'update' } as never }))

  await $.command.run({ command: 'files' } as never)
  for (const file_path of [
    'C:\\Users\\me\\code\\ai-sdlc\\src\\util.ts',
    'C:\\Users\\me\\.claude\\settings.json',
    'C:\\Users\\me\\AppData\\Local\\Temp\\claude\\ab12cd\\scratchpad\\x.png',
  ]) {
    await $.tool.call({ tool: 'Edit', file_path, old_string: 'a', new_string: 'b' } as never)
  }

  const ui = await $.ui.mount({
    plugin: 'session-files',
    surface: 'terminal',
    component: 'Pane',
    requestId: 'session-files',
    props: { title: 'Files', isFocused: false, bodyColumns: 60, placement: 'dock' } as never,
  })
  expect(await ui.find({ text: /3 edited by Claude/ })).toBeDefined()
  expect(await ui.find({ text: /ai-sdlc/ })).toBeDefined()
  expect(await ui.find({ text: /\.claude\// })).toBeDefined()
  expect(await ui.find({ text: /settings\.json/ })).toBeDefined()
  expect(await ui.find({ text: /Temp\// })).toBeDefined()
  expect(await ui.find({ text: /x\.png/ })).toBeDefined()
  expect(await ui.find({ text: /AppData|ab12cd|C:/ })).toBeUndefined()
  await ui.unmount()
})

test('marks Claude edits and git changes in the pane', async ($, on) => {
  on('ui.open', async () => ({ value: { isPlaced: true } }))
  on('session.cwd', async () => ({ value: '/repo' }))
  on('process.run', async (_$, e) => {
    const argv = e.argv.join(' ')
    const out = argv.includes('rev-parse')
      ? '/repo\n'
      : argv.includes('ls-files')
        ? FILES
        : argv.includes('status')
          ? STATUS
          : ''
    return { value: { exitCode: 0, stdout: out, stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
  })
  on('tool.call', async () => ({ result: { type: 'update', filePath: '/repo/src/util.ts' } as never }))

  await $.command.run({ command: 'files' } as never)
  await $.tool.call({
    tool: 'Edit',
    file_path: '/repo/src/util.ts',
    old_string: 'a',
    new_string: 'b',
  } as never)

  for (const surface of ['terminal', 'desktop'] as const) {
    const ui = await $.ui.mount({
      plugin: 'session-files',
      surface,
      component: 'Pane',
      requestId: 'session-files',
      props: { title: 'Files', isFocused: false, bodyColumns: 60, placement: 'dock' } as never,
    })
    expect(await ui.find({ text: /1 edited by Claude · 5 changed/ })).toBeDefined()
    expect(await ui.find({ text: /util\.ts/ })).toBeDefined()
    expect(await ui.find({ text: / M/ })).toBeDefined()
    expect(await ui.find({ text: / !/ })).toBeDefined()
    expect(await ui.find({ text: / U/ })).toBeDefined()

    await ui.press({ key: 'mode' })
    expect(await ui.find({ text: /README\.md/ })).toBeUndefined()
    await ui.press({ key: 'mode' })
    expect(await ui.find({ text: /README\.md/ })).toBeDefined()
    await ui.unmount()
  }
})

const GOALS_MD = [
  '# Project goals',
  '',
  '## Quick build',
  'Build the project quickly from its requirements.',
  '- Helps: fewer manual steps',
  '- Hurts: new setup steps',
  '',
  '## Easy review',
  'Users can easily review requirements and update them.',
  '- Helps: fewer clicks to review',
  '- Hurts: hidden requirements',
].join('\n')

test('goals: scores a finished turn against each goal and shows the trend', async ($, on) => {
  const written: Record<string, string> = {}
  let sentSystem = ''
  on('ui.open', async () => ({ value: { isPlaced: true } }))
  on('session.cwd', async () => ({ value: '/repo' }))
  on('session.root', async () => ({ value: '/repo' }))
  on('fs.read', async (_$, e) => {
    const path = (e as { path: string }).path
    if (path in written) return { value: written[path]! }
    if (path.endsWith('goals.md')) return { value: GOALS_MD }
    return { value: '' }
  })
  on('fs.write', async (_$, e) => {
    const { path, text } = e as { path: string; text: string }
    written[path] = text
    return { value: undefined }
  })
  on('fs.exists', async () => ({ value: true }))
  on('process.run', async (_$, e) => {
    const argv = e.argv.join(' ')
    const out = argv.includes('rev-parse') ? '/repo\n' : argv.includes('diff') ? '+bulk edit\n' : ''
    return { value: { exitCode: 0, stdout: out, stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
  })
  on('model.complete', async (_$, e) => {
    sentSystem = (e as { prompt: string }).prompt
    return {
      value: {
        isAnswered: true,
        text: '{"scores":[{"goal":"Quick build","score":null,"reason":"not related"},{"goal":"Easy review","score":2,"reason":"bulk edit cuts review clicks"}]}',
        usage: {},
      },
    } as never
  })
  on('tool.call', async () => ({ result: { type: 'update' } as never }))
  on('prompt.submit', async (_$, e) => ({ text: (e as { text: string }).text }) as never)
  on('turn.complete', async () => ({ text: '' }) as never)
  on('prompt.compose', async () => ({ sections: [] }) as never)

  await $.command.run({ command: 'goals' } as never)
  await $.prompt.submit({ text: 'add bulk edit to the review screen' } as never)
  await $.tool.call({ tool: 'Edit', file_path: '/repo/src/review.ts', old_string: 'a', new_string: 'b' } as never)
  await $.turn.complete({ answer: 'Added bulk edit.', durationMs: 5, isAborted: false, turnId: 't1', reason: 'answer' } as never)
  // scoring runs in the background after the turn ends
  await new Promise<void>(r => setTimeout(r, 50))

  expect(sentSystem.includes('src/review.ts')).toBe(true)
  const composed = await $.prompt.compose({ model: 'm', promptModel: 'm', surfaces: ['terminal'], tools: [], outputStyle: null, traits: [] } as never)
  expect(composed.sections.some(x => x.id === 'session-files:goals' && x.text.includes('Easy review'))).toBe(true)
  expect(written['/repo/.claude/goals-log.jsonl']?.includes('"Easy review","score":2')).toBe(true)

  const ui = await $.ui.mount({
    plugin: 'session-files',
    surface: 'terminal',
    component: 'Pane',
    requestId: 'session-files',
    props: { title: 'Project', isFocused: false, bodyColumns: 60, placement: 'dock' } as never,
  })
  expect(await ui.find({ text: /Quick build/ })).toBeDefined()
  expect(await ui.find({ text: /\+2/ })).toBeDefined()
  expect(await ui.find({ text: /bulk edit cuts review clicks/ })).toBeDefined()
  await ui.unmount()
})
