const test = require("node:test"), assert = require("node:assert/strict");
const B = require("../web/model");
const now = Math.floor(new Date(2026, 10, 2, 10, 0).getTime() / 1000);
const s = B.empty();
s.projects.push({ id: "p", name: "Atlas", links: [], workspaces: [B.key("Codex", "abc")], pinned: false, archived: false });
const e = (at, kind = "interaction", state = "unknown", id = String(at)) => ({ v: 1, at, kind, state, id, agent: "Codex", workspace: "abc", session: "a", label: "Atlas" });
test("dedup, 7/30 local days, explicit interaction and last seen", () => {
    const today = e(now), earlier = e(now - 8 * 86400), seen = e(now - 1, "seen");
    const feed = [today, today, earlier, seen, e(now - 86400)];
    const week = B.project(s, feed, 7, now);
    assert.equal(week.stats.count, 2);
    assert.equal(week.stats.active, 2);
    assert.equal(week.stats.last, now);
    assert.equal(B.project(s, feed, 30, now).stats.count, 3);
    assert.equal(new Set(B.calendar(now, 30)).size, 30);
});
test("stale transient states expire, terminal states survive", () => {
    for (const status of B.states) {
        const v = B.project(s, [e(now - 901, "status", status)], 7, now);
        assert.equal(v.sessions[0].state, ["running", "reply", "approval"].includes(status) ? "unknown" : status);
    }
});
test("snapshot only and idle do not invent interactions or completion", () => {
    const v = B.project(s, [e(now - 2, "status", "approval"), e(now, "seen")], 7, now);
    assert.equal(v.stats.count, 0);
    assert.equal(v.stats.last, 0);
    assert.equal(v.sessions[0].state, "approval");
});
test("explicit link wins, archived projects retain sessions", () => {
    const two = structuredClone(s);
    two.projects.push({ id: "q", name: "Tests", links: [B.key("Codex", "a")], workspaces: [], archived: true, pinned: true });
    const v = B.project(two, [e(now)], 7, now);
    assert.equal(v.sessions.length, 0);
    assert.equal(v.suggestions.length, 0);
    assert.equal(v.groups[0].id, "q");
    assert.equal(v.groups[0].sessions.length, 1);
});
test("suggestion groups avoid basename/agent collisions and discard old work", () => {
    const f = [e(now), { ...e(now - 1), workspace: "def", session: "b" }, { ...e(now), agent: "Work" }, e(now - 45 * 86400)];
    f[3].session = "past";
    f[3].workspace = "past";
    assert.equal(B.project(B.empty(), f, 30, now).suggestions.length, 3);
});
test("cross-agent association combines metrics; same external session id stays distinct", () => {
    const local = structuredClone(s);
    local.projects[0].links = [B.key("Work", "a")];
    const v = B.project(local, [e(now), { ...e(now), agent: "Work" }], 7, now);
    assert.equal(v.sessions.length, 2);
    assert.equal(v.stats.count, 2);
});
test("reject unsafe links and permit documented navigation", () => {
    for (const bad of ["javascript:alert(1)", "file:///etc/test", "codex://new?prompt=x", "codex://threads/new", "https://name:password@example.org"])
        assert.equal(B.safeLink(bad), "");
    assert.equal(B.safeLink("codex://threads/synthetic"), "codex://threads/synthetic");
    assert.equal(B.safeLink("https://example.org/task"), "https://example.org/task");
});
