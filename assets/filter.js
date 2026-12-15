const filters = document.querySelector(".filter-bar");

if (filters) {
  const buttons = filters.querySelectorAll("button[data-filter]");
  const entries = document.querySelectorAll(".entry[data-status]");
  const count = document.querySelector("#filter-count");

  for (const button of buttons) {
    button.addEventListener("click", () => {
      const status = button.dataset.filter;
      let visible = 0;

      for (const entry of entries) {
        entry.hidden = status !== "all" && entry.dataset.status !== status;
        if (!entry.hidden) visible++;
      }

      for (const filter of buttons) {
        filter.setAttribute("aria-pressed", String(filter === button));
      }
      count.textContent = `显示 ${visible} 条贡献记录。`;
    });
  }

  filters.hidden = false;
}
