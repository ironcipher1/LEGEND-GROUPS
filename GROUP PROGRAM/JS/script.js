

// MOBILE MENU

function toggleMenu() {
  document.getElementById("navLinks").classList.toggle("active");
}

function closeMenu() {
  document.getElementById("navLinks").classList.remove("active");
}

// IMAGE LIGHTBOX

function openImage(img) {
  if (!img.src || img.style.display === "none") return;

  document.getElementById("lightboxImage").src = img.src;
  document.getElementById("lightbox").classList.add("active");
}

function closeImage() {
  document.getElementById("lightbox").classList.remove("active");
}

// ESCAPE KEY

document.addEventListener("keydown", function(e) {
  if (e.key === "Escape") closeImage();
});

// SCROLL ANIMATION

const observer = new IntersectionObserver(entries => {
  entries.forEach(entry => {
    if (entry.isIntersecting) {
      entry.target.classList.add("show");
    }
  });
}, {threshold: 0.12});

document.querySelectorAll(".reveal").forEach(el => {
  observer.observe(el);
});

// AUTOMATIC YEAR

document.getElementById("year").textContent =
  new Date().getFullYear();