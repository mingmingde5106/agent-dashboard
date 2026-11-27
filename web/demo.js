// Entirely invented fixtures; times are relative to the demo launch date.
function demoBoard(now) {
    const state = Board.empty(), feed = [];
    const samples = [
        ["Atlas notebooks", "Codex", "atlas", "approval"], ["Atlas notebooks", "Work", "atlas-qa", "reply"],
        ["Orbit design system", "Codex", "orbit", "running"], ["Field guide", "ChatGPT", "guide", "completed"],
        ["Release notes", "Dot", "notes", "failed"], ["Signal lab", "Codex", "signal", "unknown"],
        ["Typography kit", "Codex", "type", "running"]
    ];
    const start = new Date(now * 1000);
    start.setHours(0, 0, 0, 0);
    samples.forEach(([label, agent, session, status], i) => {
        const w = label.toLowerCase().replaceAll(" ", "-");
        let p = state.projects.find(p => p.name === label);
        if (i < 5 && !p) {
            p = { id: w, name: label, pinned: i === 0, archived: false, links: [], workspaces: [] };
            state.projects.push(p);
        }
        if (p)
            p.links.push(Board.key(agent, session));
        const base = { v: 1, agent, session, workspace: w, label };
        for (let day = 0; day < 30; day++) {
            const n = (day * 5 + i * 3 + 2) % 7;
            for (let j = 0; j < n; j++) {
                const at = Math.min(now - 500, Math.floor(start.getTime() / 1000) - day * 86400 + 600 + j * 330);
                feed.push({ ...base, id: session + "-" + day + "-" + j, at, kind: "interaction", state: "unknown" });
            }
        }
        feed.push({ ...base, id: session + "-status", at: now - 20 - i * 32, kind: "status", state: status, evidence: "Demo" });
    });
    return { state, feed };
}
