// SkillBridge frontend helpers
document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("textarea").forEach((area) => {
    area.addEventListener("input", () => {
      area.style.height = "auto";
      area.style.height = Math.min(area.scrollHeight, 420) + "px";
    });
  });
});
