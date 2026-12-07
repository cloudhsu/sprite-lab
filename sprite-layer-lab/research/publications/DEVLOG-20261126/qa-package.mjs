// Compatibility entry: run unified QA from repository root, require a new receipt path.
import path from 'node:path';import {fileURLToPath} from 'node:url';import {spawnSync} from 'node:child_process';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../../../..');const r=spawnSync(process.execPath,[path.join(root,'tools/qa_layer_series.mjs'),...process.argv.slice(2)],{cwd:root,stdio:'inherit'});process.exit(r.status??1);
