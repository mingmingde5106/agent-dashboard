"use strict";
const $ = id => document.getElementById(id);
const esc = v => String(v ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const id = () => crypto.randomUUID();
const now = () => Math.floor(Date.now() / 1000);
const query = new URLSearchParams(location.search);
const offline = location.protocol === "file:";
let demo = query.has("demo");
let lang = localStorage.getItem("ad.lang") || (navigator.language.startsWith("zh") ? "zh" : "en");
let theme = localStorage.getItem("ad.theme") || (matchMedia("(prefers-color-scheme:dark)").matches ? "dark" : "light");
let page = "home", days = 7, filter = "all", expanded = null, feed = [], state, stored, health = "", refreshNo = 0;
const t = (en, zh) => lang === "zh" ? zh : en;
const skey = () => demo ? "ad.v1.demo" : "ad.v1.board";
const stamp = at => at ? new Date(at * 1000).toLocaleString(lang === "zh" ? "zh-CN" : "en-US", { month: "short", day: "numeric", hour: "2-digit", minute: "2-digit" }) : "—";
function label(s) { return ({ running: t("Running", "运行中"), approval: t("Needs approval", "待审批"), reply: t("Needs reply", "待回复"), completed: t("Completed", "已完成"), failed: t("Failed", "失败"), unknown: t("Unknown", "未知") })[s]; }
const navName = p => ({ home: t("Overview", "总览"), tasks: t("Task monitor", "任务监控"), discover: t("Discover", "发现项目"), archive: t("Archive", "已归档") })[p];
function note(str) { $("message").textContent = str; $("message").hidden = false; clearTimeout(note.timer); note.timer = setTimeout(() => $("message").hidden = true, 5000); }
function readBoard() {
    stored = localStorage.getItem(skey());
    const example = demo ? demoBoard(now()) : null;
    state = stored ? JSON.parse(stored) : example?.state ?? Board.empty();
    feed = example?.feed ?? [];
}
function save() {
    if (localStorage.getItem(skey()) !== stored) {
        readBoard();
        render();
        throw Error(t("Board changed in another window. Try again.", "另一窗口更新了看板，请重试。"));
    }
    const next = JSON.stringify(state);
    try {
        localStorage.setItem(skey(), next);
        stored = next;
    }
    catch (err) {
        readBoard();
        throw err;
    }
}
function button(text, action, data = "", cls = "", extra = "") { return '<button type="button" class="' + cls + '" data-act="' + action + '" data-id="' + esc(data) + '" ' + extra + '>' + esc(text) + '</button>'; }
function projectBy(pid) { return state.projects.find(p => p.id === pid); }
function view() { return Board.project(state, feed, days); }
function badge(s) { return '<span class="badge ' + s + '">' + esc(label(s)) + '</span>'; }
function count(n) { return '<span class="count">' + n + '</span>'; }
function block(title, body, side = "") { return '<div class="section-head"><h2>' + title + '</h2>' + side + '</div>' + body; }
function empty(msg) { return '<div class="panel empty">' + esc(msg) + '</div>'; }
function sessionTitle(s) { return s.title || s.agent + " · " + s.session.slice(0, 12); }
function sessionRow(s, pid) {
    const origin = s.evidence === "manual" ? t("Manual", "手动记录") : s.evidence === "Demo" ? t("Demo", "演示") : s.agent;
    const link = s.link && (!demo || s.title) ? '<a class="quiet" href="' + esc(s.link) + '" target="_blank" rel="noopener noreferrer">' + t("Open ↗", "打开 ↗") + '</a>' : "";
    return '<div class="session"><div class="srow"><div><b>' + esc(sessionTitle(s)) + '</b><div class="meta">' + esc(origin) + ' · ' + esc(stamp(s.stamp || s.seen)) + '</div></div><span>' + badge(s.state) + link + '</span></div><div class="actions">' + button(t("Set status", "记录状态"), "status", s.key, "quiet") + button(t("Log interaction", "记一次交互"), "log", s.key, "quiet") + button(t("Move to project", "关联到项目"), "assign", s.key, "quiet") + '</div></div>';
}
function projectCard(g) {
    const open = expanded === g.id;
    const sessionCount = g.sessions.length + t(" sessions", " 个会话");
    const peers = state.projects.filter(p => p.pinned === g.pinned && p.archived === g.archived);
    const index = peers.findIndex(p => p.id === g.id);
    const detail = open ? '<div class="details">' + g.sessions.map(s => sessionRow(s, g.id)).join("") + '<div class="actions">' + button(t("+ Link session", "＋ 关联会话"), "link", g.id, "quiet") + button(g.pinned ? t("Unpin", "取消置顶") : t("Pin", "置顶"), "pin", g.id, "quiet") + button(t("Move up", "上移"), "up", g.id, "quiet", index === 0 ? "disabled" : "") + button(t("Move down", "下移"), "down", g.id, "quiet", index === peers.length - 1 ? "disabled" : "") + button(g.archived ? t("Restore", "恢复") : t("Archive", "归档"), "archive", g.id, "quiet") + '</div></div>' : "";
    return '<article class="card"><div class="entry"><div class="identity"><div class="tile">' + esc(Array.from(g.name.trim())[0] || "•") + '</div><div><span class="name">' + esc(g.name) + '</span>' + (g.pinned ? '<span class="pinned">' + t("Pinned", "已置顶") + '</span>' : "") + '<div class="meta">' + sessionCount + ' · ' + g.stats.count + t(" interactions", " 次交互") + ' · ' + g.stats.active + t(" active days", " 个活跃日") + '</div><div class="meta">' + t("Last interaction", "最近交互") + ' · ' + stamp(g.stats.last) + '</div></div></div>' + button(open ? t("Close ↑", "收起 ↑") : t("Details ↓", "详情 ↓"), "expand", g.id, "quiet", 'aria-expanded="' + open + '"') + '</div>' + detail + '</article>';
}
function render() {
    document.documentElement.lang = lang;
    document.documentElement.dataset.theme = theme;
    const v = view(), followed = v.groups.filter(g => !g.archived);
    $("nav").innerHTML = ["home", "tasks", "discover", "archive"].map((p, i) => button(["▦  ", "◴  ", "⌕  ", "▤  "][i] + navName(p), "page", p, p === page ? "on" : "", p === page ? 'aria-current="page"' : "")).join("");
    $("settings").innerHTML = button(demo ? t("Exit demo", "退出演示") : t("Explore demo", "体验演示"), "demo") + "<hr>" + button(lang === "en" ? "中文" : "English", "lang") + button(theme === "dark" ? t("☼  Light mode", "☼  浅色模式") : t("◑  Dark mode", "◑  深色模式"), "theme") + button(t("Back up / restore", "备份与恢复"), "backup");
    const titles = { home: t("Workspace overview", "工作看板"), tasks: navName("tasks"), discover: navName("discover"), archive: navName("archive") };
    $("top").innerHTML = '<div><h1>' + titles[page] + '</h1><p class="sub">' + (demo ? t("Demo workspace · Synthetic activity", "演示工作区 · 合成活动数据") : t("Personal workspace · Stored locally", "个人工作区 · 本地保存")) + '</p></div>' + button(t("+ New project", "＋ 新建项目"), "create", "", "primary");
    let html = "";
    if (page === "home") {
        const range = '<div class="range">' + [7, 30].map(n => button(n + t(" days", " 天"), "range", n, n === days ? "on" : "")).join("") + '</div>';
        const peak = Math.max(1, ...v.stats.series);
        const stats = [[v.stats.count, t("Interactions", "交互次数")], [v.stats.active, t("Active days", "活跃天数")], [followed.length, t("Projects", "关注项目")]];
        const metrics = stats.map(([n, name]) => '<div class="stat"><b>' + n + '</b><small>' + name + '</small></div>').join("");
        const bars = v.stats.series.map((n, i) => '<i title="' + v.dates[i] + ' · ' + n + '" style="height:' + Math.max(1, n / peak * 100) + '%"></i>').join("");
        html = block(t("Activity", "活跃度"), '<div class="overview panel"><div class="kpis">' + metrics + '</div><div class="chart"><div class="bars" role="img" aria-label="' + esc(v.dates.map((d, i) => d + ': ' + v.stats.series[i]).join(", ")) + '">' + bars + '</div><div class="axis"><span>' + v.dates[0] + '</span><span>' + v.dates.at(-1) + '</span></div></div></div>', range);
        const attention = followed.flatMap(g => g.sessions.filter(s => ["approval", "reply", "failed"].includes(s.state)).map(s => ({ g, s })));
        if (attention.length)
            html += block(t("Needs attention", "需要处理") + count(attention.length), '<div class="attention">' + attention.slice(0, 3).map(({ g, s }) => '<div class="panel task">' + badge(s.state) + '<button class="task-btn" data-act="expand" data-id="' + esc(g.id) + '"><b>' + esc(g.name) + '</b><div class="meta">' + esc(s.agent) + ' · ' + stamp(s.stamp) + '</div></button></div>').join("") + '</div>', button(t("All tasks →", "全部任务 →"), "page", "tasks", "quiet"));
        html += block(t("Followed projects", "关注项目") + count(followed.length), followed.length ? '<div class="cards">' + followed.map(projectCard).join("") + '</div>' : empty(t("Create a project or follow an active workspace in Discover.", "新建项目，或到「发现项目」中关注近期活跃的工作区。")));
    }
    else if (page === "discover") {
        html = block(t("Active in the last 30 days", "近 30 天活跃") + count(v.suggestions.length), v.suggestions.length ? '<div class="cards">' + v.suggestions.map(g => '<article class="panel entry"><div><div class="name">' + esc(g.name) + '</div><div class="meta">' + esc(g.sessions[0].agent) + ' · ' + g.sessions.length + t(" sessions", " 个会话") + ' · ' + stamp(g.seen) + '</div></div>' + button(t("＋ Follow", "＋ 关注"), "follow", g.workspace, "quiet") + '</article>').join("") + '</div>' : empty(t("No new workspaces. Start the local board with --codex to discover recent Codex activity.", "暂无新工作区。启动本地看板时加上 --codex 即可发现近期 Codex 项目。")));
    }
    else if (page === "archive") {
        const archived = v.groups.filter(g => g.archived);
        html = block(navName("archive") + count(archived.length), archived.length ? '<div class="cards">' + archived.map(projectCard).join("") + '</div>' : empty(t("Archived projects appear here.", "归档的项目会显示在这里。")));
    }
    else {
        const ss = v.sessions.filter(s => filter === "all" || s.state === filter).sort((a, b) => (b.stamp || b.seen) - (a.stamp || a.seen));
        html = block(t("Session status", "会话状态"), '<div class="chips">' + ["all", ...Board.states].map(s => button(s === "all" ? t("All", "全部") : label(s), "filter", s, s === filter ? "primary quiet" : "quiet")).join("") + '</div><div class="section-head"><small>' + t("Latest observation per session · Transient states expire after 15 min", "每个会话的最近记录 · 运行或等待状态在 15 分钟后过期") + '</small></div>' + (ss.length ? '<div class="panel details">' + ss.map(s => sessionRow(s)).join("") + '</div>' : empty(t("No matching tasks.", "没有符合条件的任务。"))));
    }
    $("board").innerHTML = html;
    $("foot").textContent = demo ? t("Demo data · No accounts connected", "演示数据 · 未连接账户") : offline ? t("Offline board · Manual entries", "离线看板 · 手动记录") : ({ off: t("Local feed · Hooks and imported events", "本地事件 · Hooks 与导入记录"), ok: t("Codex discovery enabled · Refreshes every minute", "已启用 Codex 发现 · 每分钟更新"), starting: t("Connecting to Codex…", "正在连接 Codex…"), error: t("Codex discovery unavailable · Showing saved observations", "Codex 发现暂不可用 · 显示已保存记录"), unavailable: t("Local feed unavailable · Showing last loaded data", "本地事件源不可用 · 显示上次载入的数据") })[health] || t("Reading local feed…", "正在读取本地事件…");
}
function field(name, title, type = "text", required = true) { return '<label>' + title + '<input name="' + name + '" type="' + type + '" ' + (required ? "required" : "") + ' maxlength="' + (name === "url" ? 2048 : 100) + '"></label>'; }
function choose(name, title, opts) { return '<label>' + title + '<select name="' + name + '">' + opts.map(([v, n]) => '<option value="' + esc(v) + '">' + esc(n) + '</option>').join("") + '</select></label>'; }
let onSubmit = null;
function modal(title, fields, handler, confirm = t("Save", "保存")) {
    onSubmit = handler;
    $("form").innerHTML = '<h2>' + title + '</h2>' + fields + '<p id="form-error" class="error" role="alert"></p><div class="actions"><button class="primary">' + confirm + '</button>' + button(t("Cancel", "取消"), "cancel") + '</div>';
    $("dialog").showModal();
}
$("form").onsubmit = async (e) => {
    e.preventDefault();
    try {
        await onSubmit(new FormData(e.target));
        save();
        $("dialog").close();
        render();
    }
    catch (err) {
        $("form-error").textContent = err.message;
    }
};
function addProject(name, workspace) { const p = { id: id(), name: name.trim(), archived: false, pinned: false, links: [], workspaces: workspace ? [workspace] : [] }; if (!p.name)
    throw Error(t("Enter a name.", "请输入名称。")); state.projects.push(p); return p; }
function assign(s, pid) { state.projects.forEach(p => p.links = p.links.filter(k => k !== s)); projectBy(pid).links.push(s); }
function manual(s, kind, status, extra = {}) {
    state.manual.push({ v: 1, id: id(), agent: s.agent, session: s.session, workspace: JSON.parse(s.workspace)[1], label: s.label, kind, state: status, at: now(), evidence: "manual", ...extra });
}
function validBoard(b) {
    if (b?.version !== 1 || !Array.isArray(b.projects) || !Array.isArray(b.manual))
        return false;
    const string = v => typeof v === "string";
    const list = a => Array.isArray(a) && a.every(string);
    const ids = new Set();
    return b.projects.every(p => p && string(p.id) && !ids.has(p.id) && ids.add(p.id) && string(p.name) && p.name.trim() && list(p.links) && list(p.workspaces) && typeof p.pinned === "boolean" && typeof p.archived === "boolean") &&
        b.manual.every(e => e && e.v === 1 && ["agent", "session", "workspace", "label", "id"].every(k => string(e[k])) && ["seen", "status", "interaction"].includes(e.kind) && Board.states.includes(e.state) && Number.isSafeInteger(e.at) && e.at > 0 && (!e.link || Board.safeLink(e.link)) && (!e.title || string(e.title)));
}
document.addEventListener("click", async (e) => {
    const b = e.target.closest("[data-act]");
    if (!b)
        return;
    const a = b.dataset.act, k = b.dataset.id, p = projectBy(k), v = view(), s = v.all.find(s => s.key === k);
    try {
        if (a === "cancel") {
            $("dialog").close();
            return;
        }
        if (a === "page") {
            page = k;
            expanded = null;
        }
        if (a === "range")
            days = Number(k);
        if (a === "filter")
            filter = k;
        if (a === "expand")
            expanded = expanded === k ? null : k;
        if (a === "theme") {
            theme = theme === "dark" ? "light" : "dark";
            localStorage.setItem("ad.theme", theme);
        }
        if (a === "lang") {
            lang = lang === "en" ? "zh" : "en";
            localStorage.setItem("ad.lang", lang);
        }
        if (a === "demo") {
            demo = !demo;
            refreshNo++;
            page = "home";
            expanded = null;
            readBoard();
            const url = new URL(location.href);
            if (demo)
                url.searchParams.set("demo", "1");
            else
                url.searchParams.delete("demo");
            try {
                history.replaceState(null, "", url);
            }
            catch { }
            refresh();
        }
        if (a === "create") {
            modal(t("New project", "新建项目"), field("name", t("Project name", "项目名称")), d => { expanded = addProject(d.get("name")).id; page = "home"; });
            return;
        }
        if (a === "follow") {
            const g = v.suggestions.find(g => g.workspace === k);
            addProject(g.name, k);
            save();
            note(t("Added to followed projects.", "已添加至关注项目。"));
        }
        if (a === "pin") {
            p.pinned = !p.pinned;
            save();
        }
        if (a === "archive") {
            p.archived = !p.archived;
            expanded = null;
            save();
        }
        if (a === "up" || a === "down") {
            const peers = state.projects.filter(q => q.pinned === p.pinned && q.archived === p.archived);
            const other = peers[peers.indexOf(p) + (a === "up" ? -1 : 1)];
            if (other) {
                const i = state.projects.indexOf(p), j = state.projects.indexOf(other);
                [state.projects[i], state.projects[j]] = [state.projects[j], state.projects[i]];
                save();
            }
        }
        if (a === "link") {
            const choices = v.all.map(s => [s.key, sessionTitle(s)]);
            modal(t("Link session or task", "关联会话或任务"), choose("existing", t("Existing session", "已有会话"), [["", t("Add a new link", "添加新链接")], ...choices]) + choose("agent", t("Agent", "平台"), ["Codex", "ChatGPT", "Work", "Dot", "Other"].map(x => [x, x])) + field("name", t("New link title", "新链接名称"), "text", false) + field("url", t("Original conversation URL", "原始会话链接"), "text", false), d => {
                if (d.get("existing")) {
                    assign(d.get("existing"), k);
                    return;
                }
                const url = Board.safeLink(d.get("url")), title = d.get("name").trim();
                if (!url || !title)
                    throw Error(t("Enter a title and HTTPS or Codex thread URL.", "请填写名称及 HTTPS 或 Codex 会话链接。"));
                const agent = d.get("agent");
                const existing = v.all.find(q => q.agent === agent && q.link === url);
                if (existing) {
                    assign(existing.key, k);
                    return;
                }
                const sid = agent === "Codex" && url.startsWith("codex://threads/") ? url.slice("codex://threads/".length) : id();
                manual({ agent, session: sid, workspace: Board.key(agent, k), label: p.name }, "seen", "unknown", { link: url, title });
                assign(Board.key(agent, sid), k);
            });
            return;
        }
        if (a === "status") {
            modal(t("Record observed status", "记录观察到的状态"), choose("status", t("Status", "状态"), Board.states.map(x => [x, label(x)])), d => manual(s, "status", d.get("status")));
            return;
        }
        if (a === "log") {
            manual(s, "interaction", "unknown");
            save();
            note(t("Interaction recorded.", "已记录一次交互。"));
        }
        if (a === "assign") {
            modal(t("Move session to project", "将会话关联到项目"), choose("project", t("Project", "项目"), state.projects.filter(p => !p.archived).map(p => [p.id, p.name])), d => assign(s.key, d.get("project")));
            return;
        }
        if (a === "backup") {
            modal(t("Back up / restore", "备份与恢复"), '<p>' + t("Export projects, links and manual events. Restoring replaces this board. The local adapter feed is stored separately.", "导出项目、链接与手动记录。恢复会替换当前看板；适配器事件另存于本地。") + '</p>' + button(t("Download backup", "下载备份"), "download") + field("file", t("Choose backup to restore", "选择要恢复的备份"), "file"), async (d) => {
                const next = JSON.parse(await d.get("file").text());
                if (!validBoard(next))
                    throw Error(t("Invalid backup.", "备份格式有误。"));
                state = next;
                expanded = null;
            }, t("Restore backup", "恢复备份"));
            return;
        }
        if (a === "download") {
            const u = URL.createObjectURL(new Blob([JSON.stringify(state)], { type: "application/json" }));
            const link = document.createElement("a");
            link.href = u;
            link.download = "agent-dashboard-board.json";
            link.click();
            setTimeout(() => URL.revokeObjectURL(u), 1000);
            return;
        }
        render();
    }
    catch (err) {
        note(err.message);
        render();
    }
});
async function refresh() {
    const token = ++refreshNo;
    if (!demo && !offline) {
        try {
            const response = await fetch("/api/feed", { cache: "no-store" });
            if (!response.ok)
                throw Error();
            const data = await response.json();
            if (token !== refreshNo)
                return;
            feed = data.events;
            health = data.collector;
        }
        catch {
            if (token !== refreshNo)
                return;
            health = "unavailable";
        }
    }
    render();
}
window.addEventListener("storage", e => { if (e.key === skey()) {
    readBoard();
    refresh();
} });
readBoard();
render();
refresh();
setInterval(refresh, 5000);
