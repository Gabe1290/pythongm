// OF3 of docs/WEB_OFFLINE_PLAN.md: when the "new version" notice appears, and what Reload does.
// Stand-ins replace the browser's service-worker objects; the real ones are in tests/test_web_offline_update.py.
import test from 'node:test';
import assert from 'node:assert/strict';
import { watchForUpdate, applyUpdate, wantsWorker, UPDATE_EVERY_MS } from '../src/offline.js';

class Events {
  constructor() { this.handlers = {}; }
  addEventListener(name, fn, opts) { (this.handlers[name] ||= []).push({ fn, once: opts?.once }); }
  fire(name) { for (const h of [...(this.handlers[name] || [])]) { h.fn(); if (h.once) this.handlers[name].splice(this.handlers[name].indexOf(h), 1); } }
}

function fakeWorker(state) {
  const w = new Events();
  w.state = state; w.sent = [];
  w.postMessage = (m) => w.sent.push(m);
  w.become = (s) => { w.state = s; w.fire('statechange'); };
  return w;
}

function fakeWindow({ controller = {}, waiting = null, installing = null } = {}) {
  const sw = new Events(); sw.controller = controller;
  const reg = new Events(); reg.waiting = waiting; reg.installing = installing; reg.updates = 0;
  reg.update = () => { reg.updates++; return Promise.resolve(); };
  const win = new Events();
  win.navigator = { serviceWorker: sw };
  win.timers = [];
  win.setInterval = (fn, ms) => win.timers.push({ fn, ms });
  win.reloads = 0;
  win.location = { reload: () => { win.reloads++; } };
  return { win, reg, sw };
}

test('a version already waiting when the page opens is announced once', () => {
  const { win, reg } = fakeWindow({ waiting: fakeWorker('installed') });
  let told = 0;
  watchForUpdate(reg, () => told++, win);
  assert.equal(told, 1);
  reg.fire('updatefound');
  assert.equal(told, 1);
});

test('a version found while the page runs is announced when it has installed, not before', () => {
  const { win, reg } = fakeWindow();
  let told = 0;
  watchForUpdate(reg, () => told++, win);
  const w = fakeWorker('installing');
  reg.installing = w;
  reg.fire('updatefound');
  assert.equal(told, 0);
  reg.installing = null; reg.waiting = w;
  w.become('installed');
  assert.equal(told, 1);
});

test('a version that fails to install is not announced', () => {
  const { win, reg } = fakeWindow();
  let told = 0;
  watchForUpdate(reg, () => told++, win);
  const w = fakeWorker('installing');
  reg.installing = w;
  reg.fire('updatefound');
  reg.installing = null;
  w.become('redundant');
  assert.equal(told, 0);
});

test('the first version of a first visit is not announced', () => {
  const { win, reg } = fakeWindow({ controller: null });
  let told = 0;
  watchForUpdate(reg, () => told++, win);
  const w = fakeWorker('installing');
  reg.installing = w; reg.fire('updatefound');
  reg.waiting = w; w.become('installed');
  assert.equal(told, 0);
});

test('an editor left open asks for new versions every hour and when the network comes back', () => {
  const { win, reg } = fakeWindow();
  watchForUpdate(reg, () => {}, win);
  assert.deepEqual(win.timers.map((x) => x.ms), [UPDATE_EVERY_MS]);
  assert.equal(UPDATE_EVERY_MS, 3600000);
  win.timers[0].fn(); win.fire('online');
  assert.equal(reg.updates, 2);
});

test('no registration (no worker here): nothing is watched', () => {
  const { win } = fakeWindow();
  watchForUpdate(null, () => assert.fail('told'), win);
  assert.deepEqual(win.timers, []);
});

test('Reload keeps the draft first, then lets the waiting version take over, then reloads', async () => {
  const waiting = fakeWorker('installed');
  const { win, reg, sw } = fakeWindow({ waiting });
  const order = [];
  waiting.postMessage = (m) => order.push(['message', m.type]);
  await applyUpdate(reg, async () => { order.push(['keep']); }, win);
  assert.deepEqual(order, [['keep'], ['message', 'take-over']]);
  assert.equal(win.reloads, 0);           // not before the new version is in charge
  sw.fire('controllerchange');
  assert.equal(win.reloads, 1);
});

test('Reload with no waiting version (another tab switched already) just reloads, after keeping the draft', async () => {
  const { win, reg } = fakeWindow();
  let kept = false;
  await applyUpdate(reg, async () => { kept = true; }, win);
  assert.ok(kept);
  assert.equal(win.reloads, 1);
});

test('wantsWorker is unchanged by OF3', () => {
  assert.equal(wantsWorker('https://gabe1290.github.io/pythongm/'), true);
  assert.equal(wantsWorker('http://127.0.0.1:8000/'), false);
});
