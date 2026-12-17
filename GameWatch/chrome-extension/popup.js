const url = "https://raw.githubusercontent.com/YOUR_GITHUB_USERNAME/GameWatch/main/data/state.json";
fetch(url).then(r => { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); })
.then(data => { document.getElementById("status").textContent =
  (data.games || []).map(g => `${g.name}: ${g.status}`).join("\n") +
  "\n\n仅表示端点探测结果，不代表官方登录状态。"; })
.catch(e => { document.getElementById("status").textContent = "请先在 popup.js 中填写 GitHub 用户名。\n" + e; });
