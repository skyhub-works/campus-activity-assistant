// 收藏狀態：僅存內存（種子缺陷 BUG-01：刷新後丟失）。hotfix 改為持久化。
const favs = new Set();
function render() {
  document.querySelectorAll(".fav").forEach((btn) => {
    const id = btn.dataset.id;
    const on = favs.has(id);
    btn.classList.toggle("text-rose-500", on);
    btn.classList.toggle("text-slate-300", !on && btn.classList.contains("text-2xl"));
    if (btn.tagName === "BUTTON" && !btn.classList.contains("text-2xl")) {
      btn.textContent = on ? "已收藏" : "收藏活動";
    }
  });
}
document.querySelectorAll(".fav").forEach((btn) => {
  btn.addEventListener("click", () => {
    const id = btn.dataset.id;
    favs.has(id) ? favs.delete(id) : favs.add(id);
    render();
  });
});
render();