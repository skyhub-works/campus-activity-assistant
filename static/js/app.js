// 收藏狀態：僅存內存（種子缺陷 BUG-01：刷新後丟失）。hotfix 改為持久化。
const favs = new Set();
function render() {
  document.querySelectorAll(".fav").forEach((btn) => {
    const on = favs.has(btn.dataset.id);
    if (btn.querySelector("svg")) {
      btn.classList.toggle("text-rose-500", on);
      btn.classList.toggle("text-slate-300", !on);
    } else {
      btn.textContent = on ? "已收藏" : "收藏活動";
      btn.classList.toggle("bg-rose-500", on);
      btn.classList.toggle("bg-indigo-600", !on);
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