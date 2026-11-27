"use strict";
const Board = (() => {
    const states = ["running", "approval", "reply", "completed", "failed", "unknown"];
    const key = (agent, session) => JSON.stringify([agent, session]);
    const workspaceKey = e => key(e.agent, e.workspace);
    const empty = () => ({ version: 1, projects: [], manual: [] });
    function safeLink(value) {
        try {
            const url = new URL(value);
            if (url.protocol === "https:" && !url.username && !url.password)
                return url.href;
            if (/^codex:\/\/threads\/[a-zA-Z0-9_-]+$/.test(value) && !value.endsWith("/new"))
                return value;
        }
        catch { /* Missing or invalid link. */ }
        return "";
    }
    function dateKey(time) {
        const d = new Date(time * 1000);
        return [d.getFullYear(), String(d.getMonth() + 1).padStart(2, "0"), String(d.getDate()).padStart(2, "0")].join("-");
    }
    function calendar(now, days) {
        const d = new Date(now * 1000);
        d.setHours(12, 0, 0, 0);
        d.setDate(d.getDate() - days + 1);
        return Array.from({ length: days }, () => {
            const day = dateKey(d.getTime() / 1000);
            d.setDate(d.getDate() + 1);
            return day;
        });
    }
    function summarize(sessions, dates) {
        const counts = new Map(dates.map(day => [day, 0]));
        let last = 0;
        for (const s of sessions)
            for (const at of s.interactions) {
                last = Math.max(last, at);
                const day = dateKey(at);
                if (counts.has(day))
                    counts.set(day, counts.get(day) + 1);
            }
        const series = [...counts.values()];
        return { count: series.reduce((sum, n) => sum + n, 0), active: series.filter(Boolean).length, last, series };
    }
    function project(state, feed, days, now = Date.now() / 1000) {
        const events = [...feed, ...state.manual].filter(e => e.at <= now + 5).sort((a, b) => a.at - b.at);
        const seen = new Set(), sessions = new Map();
        for (const e of events) {
            const id = key(e.agent, e.id);
            if (seen.has(id))
                continue;
            seen.add(id);
            const sid = key(e.agent, e.session);
            const s = sessions.get(sid) || { key: sid, agent: e.agent, session: e.session, interactions: [], state: "unknown", stamp: 0, link: "" };
            Object.assign(s, { workspace: workspaceKey(e), label: e.label, seen: e.at });
            if (e.title)
                s.title = e.title;
            if (e.link)
                s.link = safeLink(e.link);
            if (!s.link && e.agent === "Codex")
                s.link = safeLink("codex://threads/" + e.session);
            if (e.kind === "interaction")
                s.interactions.push(e.at);
            if (e.kind !== "seen") {
                s.state = states.includes(e.state) ? e.state : "unknown";
                s.stamp = e.at;
                s.evidence = e.evidence || e.agent;
            }
            sessions.set(sid, s);
        }
        for (const s of sessions.values()) {
            if (["running", "approval", "reply"].includes(s.state) && now - s.stamp > 900)
                s.state = "unknown";
        }
        const dates = calendar(now, days);
        const assigned = new Set();
        const groups = state.projects.map(p => ({ ...p, sessions: [] }));
        const byId = new Map(groups.map(p => [p.id, p]));
        for (const s of sessions.values()) {
            const owner = groups.find(p => p.links.includes(s.key)) || groups.find(p => p.workspaces.includes(s.workspace));
            if (owner) {
                byId.get(owner.id).sessions.push(s);
                assigned.add(s.key);
            }
        }
        const candidates = new Map();
        const cutoff = calendar(now, 30)[0];
        for (const s of sessions.values())
            if (!assigned.has(s.key) && dateKey(s.seen) >= cutoff) {
                const group = candidates.get(s.workspace) || { workspace: s.workspace, name: s.label, sessions: [], seen: 0 };
                group.sessions.push(s);
                group.seen = Math.max(group.seen, s.seen);
                candidates.set(s.workspace, group);
            }
        groups.sort((a, b) => Number(b.pinned) - Number(a.pinned));
        for (const g of [...groups, ...candidates.values()])
            g.stats = summarize(g.sessions, dates);
        const visible = groups.filter(g => !g.archived).flatMap(g => g.sessions);
        return { groups, suggestions: [...candidates.values()].sort((a, b) => b.seen - a.seen), dates,
            stats: summarize(visible, dates), sessions: visible, all: [...sessions.values()] };
    }
    return { states, key, workspaceKey, empty, safeLink, calendar, project };
})();
if (typeof module !== "undefined")
    module.exports = Board;
