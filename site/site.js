// Opens a diagram full screen on click.
// Without JavaScript the same link opens the image file itself.
(() => {
  const viewer = document.createElement("dialog");
  viewer.className = "viewer";
  viewer.setAttribute("aria-label", "Схема на весь екран");

  const image = document.createElement("img");
  const close = document.createElement("button");
  close.type = "button";
  close.textContent = "✕";
  close.setAttribute("aria-label", "Закрити");
  viewer.append(image, close);
  document.body.append(viewer);

  // The button and the image close the viewer, and so does the backdrop around them.
  viewer.addEventListener("click", () => viewer.close());

  document.addEventListener("click", (event) => {
    const link = event.target.closest("a.diagram");
    // A modified click keeps its usual meaning, such as opening a new tab.
    if (!link || event.metaKey || event.ctrlKey || event.shiftKey) return;
    event.preventDefault();
    image.src = link.href;
    image.alt = link.querySelector("img").alt;
    viewer.showModal();
    viewer.scrollTo(0, 0);
  });
})();
