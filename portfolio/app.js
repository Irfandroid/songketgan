const seedImage = document.getElementById("seed-image");
const seedValue = document.getElementById("seed-value");
const seedPrev = document.getElementById("seed-prev");
const seedNext = document.getElementById("seed-next");
const seedThumbs = document.getElementById("seed-thumbs");

const SEEDS = [42, 3, 123, 77, 11, 777];
let seedIndex = 0;

const seedFile = (seed) => `assets/gen/seed-${String(seed).padStart(4, "0")}.png`;

function swapImage(img, src, alt) {
  img.classList.add("is-swapping");
  const next = new Image();
  const reveal = () => {
    img.src = src;
    img.alt = alt;
    img.classList.remove("is-swapping");
  };
  next.onload = reveal;
  next.onerror = () => img.classList.remove("is-swapping");
  next.src = src;
}

function renderSeed(index) {
  seedIndex = (index + SEEDS.length) % SEEDS.length;
  const seed = SEEDS[seedIndex];
  swapImage(seedImage, seedFile(seed), `Motif songket sintetis dari seed ${seed}`);
  seedValue.textContent = String(seed);
  seedThumbs.querySelectorAll("button").forEach((button, i) => {
    button.setAttribute("aria-pressed", i === seedIndex ? "true" : "false");
  });
}

if (seedThumbs) {
  SEEDS.forEach((seed, i) => {
    const button = document.createElement("button");
    button.type = "button";
    button.setAttribute("aria-label", `Pilih seed ${seed}`);
    button.setAttribute("aria-pressed", i === 0 ? "true" : "false");
    const img = document.createElement("img");
    img.src = seedFile(seed);
    img.alt = "";
    img.width = 256;
    img.height = 256;
    img.loading = "lazy";
    button.appendChild(img);
    button.addEventListener("click", () => renderSeed(i));
    seedThumbs.appendChild(button);
  });

  seedPrev.addEventListener("click", () => renderSeed(seedIndex - 1));
  seedNext.addEventListener("click", () => renderSeed(seedIndex + 1));

  const stage = seedImage.closest(".lab-stage");
  stage.tabIndex = 0;
  stage.setAttribute("aria-label", "Galeri seed. Gunakan tombol panah kiri dan kanan.");
  stage.addEventListener("keydown", (event) => {
    if (event.key === "ArrowLeft") { event.preventDefault(); renderSeed(seedIndex - 1); }
    if (event.key === "ArrowRight") { event.preventDefault(); renderSeed(seedIndex + 1); }
  });
}

const truncImage = document.getElementById("trunc-image");
const truncRange = document.getElementById("trunc-range");
const truncValue = document.getElementById("trunc-value");

const TRUNC = [
  { psi: "0.30", file: "assets/gen/seed-0042-psi-0.30.png" },
  { psi: "0.50", file: "assets/gen/seed-0042-psi-0.50.png" },
  { psi: "0.70", file: "assets/gen/seed-0042.png" },
  { psi: "0.85", file: "assets/gen/seed-0042-psi-0.85.png" },
  { psi: "1.00", file: "assets/gen/seed-0042-psi-1.00.png" }
];

if (truncImage && truncRange) {
  truncRange.addEventListener("input", () => {
    const item = TRUNC[Number(truncRange.value)];
    truncValue.textContent = item.psi;
    swapImage(truncImage, item.file, `Output seed 42 pada truncation ${item.psi}`);
  });
}

const dialog = document.getElementById("zoom");
const zoomImage = document.getElementById("zoom-img");
const zoomCaption = document.getElementById("zoom-caption");

if (dialog && zoomImage) {
  document.querySelectorAll("[data-zoom]").forEach((el) => {
    el.addEventListener("click", () => {
      zoomImage.src = el.currentSrc || el.src;
      zoomImage.alt = el.alt;
      zoomCaption.textContent = el.dataset.zoom || "";
      dialog.showModal();
    });
  });
  dialog.querySelector(".zoom-close").addEventListener("click", () => dialog.close());
  dialog.addEventListener("click", (event) => {
    if (event.target === dialog) dialog.close();
  });
}

const revealTargets = document.querySelectorAll("[data-reveal]");
if ("IntersectionObserver" in window) {
  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add("is-in");
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.1, rootMargin: "0px 0px -40px 0px" });
  revealTargets.forEach((el) => observer.observe(el));
} else {
  revealTargets.forEach((el) => el.classList.add("is-in"));
}
// Safety net: never leave content hidden if the observer misses it.
setTimeout(() => revealTargets.forEach((el) => el.classList.add("is-in")), 2500);
