# Node.js and TypeScript Diagnostics — commands for measuring a change

The commands a review of JavaScript or TypeScript reaches for, as they are typed. Run them in the scratch copy
of the change. The first part needs Node.js alone. The compiler and the linter of the second part are the
project's own where it has them; where it has not, they are missing in the sense of `review-toolbox.md`, and
installing them into the scratch copy is done once the requester agrees. Every command but those of the last
section was run on Node.js 24 before it was written here.

## Where the time goes

```bash
node --cpu-prof --cpu-prof-dir=prof src/main.js           # writes prof/*.cpuprofile when the process ends
node -e '
const p = JSON.parse(require("fs").readFileSync(process.argv[1]));
const total = p.nodes.reduce((s, n) => s + (n.hitCount || 0), 0);
p.nodes.filter(n => n.hitCount).sort((a, b) => b.hitCount - a.hitCount).slice(0, 10)
  .forEach(n => console.log((100 * n.hitCount / total).toFixed(1).padStart(5) + "%  " + (n.callFrame.functionName || "(anonymous)") + "  " + n.callFrame.url.split("/").pop() + ":" + (n.callFrame.lineNumber + 1)));
' prof/*.cpuprofile
```

The second command prints the functions with the most samples and their line. It reads one profile: empty
`prof/` between runs. The browser's performance panel opens the same file as a flame chart.

## Is the event loop blocked?

A server answers nothing while synchronous code runs. Measure the delay of the loop around the work:

```js
import { monitorEventLoopDelay } from 'node:perf_hooks';
const delay = monitorEventLoopDelay({ resolution: 10 });
delay.enable();
// … the work under review …
delay.disable();
console.log(`p50 ${(delay.percentile(50) / 1e6).toFixed(1)} ms  p99 ${(delay.percentile(99) / 1e6).toFixed(1)} ms  max ${(delay.max / 1e6).toFixed(1)} ms`);
```

A healthy loop stays within a few milliseconds of its resolution. A p99 of hundreds of milliseconds is the
finding, and the CPU profile names the function.

## Time for each call

```js
import { performance } from 'node:perf_hooks';
let sink = 0;
for (let i = 0; i < 20; i++) sink += operation();                  // warm up before timing
const ms = [];
for (let i = 0; i < runs; i++) {
  const start = performance.now();
  sink += operation();                                             // use the result
  ms.push(performance.now() - start);
}
ms.sort((a, b) => a - b);                                          // ms[runs >> 1], ms[Math.floor(runs * 0.95)]
```

Where the project has Vitest, `vitest bench` does the same with statistics.

## What it allocates, and what it keeps

```bash
node --heap-prof --heap-prof-dir=prof src/main.js         # sampled allocations, prof/*.heapprofile
node -e '
const p = JSON.parse(require("fs").readFileSync(process.argv[1]));
const rows = [];
(function walk(n) { if (n.selfSize) rows.push([n.selfSize, n.callFrame.functionName || "(anonymous)", n.callFrame.url.split("/").pop() + ":" + (n.callFrame.lineNumber + 1)]); n.children.forEach(walk); })(p.head);
rows.sort((a, b) => b[0] - a[0]).slice(0, 10).forEach(r => console.log(String(Math.round(r[0] / 1024)).padStart(7) + " KB  " + r[1] + "  " + r[2]));
' prof/*.heapprofile
```

It samples the JavaScript heap: memory outside it, such as a `Buffer`, shows in `process.memoryUsage().external`.
What stays after a collection is the evidence of a leak:

```js
// node --expose-gc retained.mjs
const used = () => { globalThis.gc(); return process.memoryUsage().heapUsed; };
const before = used();
for (let i = 0; i < 200; i++) operation();
console.log(`retained: ${((used() - before) / 200 / 1024).toFixed(1)} KB for each call`);
```

| Question | Command |
|---|---|
| What holds an object alive | `node --heapsnapshot-signal=SIGUSR2 src/main.js`, then `kill -USR2 PID`; two snapshots compared in the browser's memory panel |
| How often the collector runs | `node --trace-gc src/main.js`, counting its lines with `Scavenge` and `Mark-Compact` |
| How the process behaves at a small heap | `node --max-old-space-size=128 src/main.js` |

## Tests and their coverage

```bash
node --test --experimental-test-coverage                  # line, branch and function coverage for each file
```

It prints the uncovered lines of each file. A project with its own runner has its own flag: read its scripts.

## The compiler and the linter as a review imposes them

A project may have left a strict flag off. Imposing it from the command line shows what it hides:

```bash
ls node_modules/.bin/tsc node_modules/.bin/eslint                               # does the project have them?
npm install --no-save --ignore-scripts eslint typescript-eslint typescript      # if not: in the scratch copy, once agreed
npx tsc --noEmit -p tsconfig.json --strict --noUncheckedIndexedAccess --exactOptionalPropertyTypes \
        --noImplicitReturns --noFallthroughCasesInSwitch
npx tsc --noEmit -p tsconfig.json --extendedDiagnostics | grep -E 'Files:|Check time|Memory used'
```

The first line reads what the project's own install put there. `npx --no-install tsc` is no such probe: it
also answers from npx's own cache, where the package named `tsc` is not the compiler.

`--noUncheckedIndexedAccess` finds `names[0].toUpperCase()` on a list that may be empty. For the rules the
compiler does not have, a configuration written into the root of the scratch copy, where its import resolves:

```js
// eslint.review.config.mjs
import tseslint from 'typescript-eslint';

export default tseslint.config({
  files: ['**/*.ts', '**/*.tsx'],
  languageOptions: { parser: tseslint.parser, parserOptions: { projectService: true, tsconfigRootDir: import.meta.dirname } },
  plugins: { '@typescript-eslint': tseslint.plugin },
  rules: {
    '@typescript-eslint/no-floating-promises': 'error',        // a promise nobody awaits: its failure is lost
    '@typescript-eslint/no-misused-promises': 'error',
    '@typescript-eslint/no-explicit-any': 'error',
    '@typescript-eslint/no-unsafe-member-access': 'error',
    '@typescript-eslint/switch-exhaustiveness-check': 'error', // a union member no case handles
  },
});
```

```bash
npx eslint -c eslint.review.config.mjs src
```

Each hit is a candidate: an `any` at a boundary that is validated on the next line is no finding.

## Dependencies, from the lock file

Nothing is installed for these, and no script of a dependency runs.

```bash
npm audit --omit=dev --json | node -e 'const a=JSON.parse(require("fs").readFileSync(0)); console.log(JSON.stringify(a.metadata.vulnerabilities)); Object.values(a.vulnerabilities).forEach(v=>console.log("  "+v.severity+"  "+v.name+"  "+v.range))'

# dependencies that run a script when they are installed
node -e 'const l=JSON.parse(require("fs").readFileSync("package-lock.json")); Object.entries(l.packages).filter(([,p])=>p.hasInstallScript).forEach(([k,p])=>console.log(k.replace(/^node_modules\//,"")+"@"+p.version))'

# dependencies present in more than one version
node -e 'const l=JSON.parse(require("fs").readFileSync("package-lock.json")); const v={}; for (const [k,p] of Object.entries(l.packages)) { if(!k) continue; const n=k.split("node_modules/").pop(); (v[n]??=new Set()).add(p.version); } Object.entries(v).filter(([,s])=>s.size>1).forEach(([n,s])=>console.log(n+": "+[...s].join(", ")))'

npm ls NAME --package-lock-only                           # why a version is in the tree
```

`--omit=dev` keeps the audit to what ships. A new dependency with an install script is read before it is
trusted.

## What is shipped

```bash
npm pack --dry-run --json --ignore-scripts | node -e 'const p=JSON.parse(require("fs").readFileSync(0))[0]; console.log(p.files.length+" files, "+p.unpackedSize+" bytes"); p.files.forEach(f=>console.log("  "+f.size+"  "+f.path))'
gzip -c dist/assets/main.js | wc -c                       # the size of a built file as it is sent
```

The first lists what a published package would contain, from what is on disk: a test fixture, a source map or
an `.env` file in that list is the finding. Without `--ignore-scripts`, `npm pack` runs the package's own
`prepack` and `prepare` scripts, on a dry run too, and what they print ahead of the JSON breaks the reader. A
package that builds in one of them is built first, with the project's own script. For a bundle, compare the
compressed size of each built file before and after the change.

## Not run here

These need a browser and were not run for this reference: Lighthouse for the speed and accessibility of a
page (`npx lighthouse URL --only-categories=performance,accessibility --output=json`), axe for accessibility
(`npx @axe-core/cli URL`), and the React and Angular profilers of the browser's developer tools. Treat the
commands as a starting point and check their flags against the tool's own help.
