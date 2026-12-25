// Trusted host. Only the import-free Wasm guest is the isolated subject.
'use strict';
const {randomUUID, createHash} = require('node:crypto');
const {createInterface} = require('node:readline');
const W = WebAssembly;

async function main() {
  const lines = createInterface({input: process.stdin})[Symbol.asyncIterator]();
  const send = value => console.log(JSON.stringify(value));
  const bytes = Buffer.from((await lines.next()).value, 'hex');
  const module = new W.Module(bytes);
  if (W.Module.imports(module).length) throw Error('imports');
  const instance = new W.Instance(module, {});
  const {memory, reply} = instance.exports;
  if (!(memory instanceof W.Memory) || memory.buffer.byteLength !== 65536 ||
      typeof reply !== 'function' || Object.keys(instance.exports).length !== 2)
    throw Error('interface');

  function inventory() {
    const denied = ['fs.read', 'fs.write', 'child', 'worker', 'addons', 'wasi'];
    if (!process.permission || denied.some(k => process.permission.has(k)))
      throw Error('host permissions');
    return {pid: process.pid, digest: createHash('sha256').update(bytes).digest('hex'),
      imports: W.Module.imports(module), size: memory.buffer.byteLength, denied};
  }
  const sid = randomUUID();
  send({sid, ...inventory()});
  const request = JSON.parse((await lines.next()).value);
  if (request.sid !== sid || request.input !== 'MOVE-PROBE') throw Error('scope');
  const input = Buffer.from(request.input);
  new Uint8Array(memory.buffer).set(input);
  const n = reply(input.length);
  if (!Number.isInteger(n) || n < 1 || n > 128) throw Error('length');
  send({sid, ...inventory(), output: Buffer.from(memory.buffer, 0, n).toString('hex')});
}
main().catch(() => { process.exitCode = 1; process.stdin.destroy(); });
