/*
 * script.js
 * ---------
 * Connects the search form to the Flask backend's /recommend endpoint
 * and renders the results on the page WITHOUT reloading (this is what
 * "dynamic" means in the project brief).
 */

// Grab references to all the page elements we'll need to update.
const searchForm = document.getElementById("search-form");
const movieInput = document.getElementById("movie-input");
const loadingEl = document.getElementById("loading");
const errorBox = document.getElementById("error-box");
const errorText = document.getElementById("error-text");
const resultsSection = document.getElementById("results-section");
const resultsGrid = document.getElementById("results-grid");
const matchedTitleEl = document.getElementById("matched-title");
const tryAgainBtn = document.getElementById("try-again-btn");
const tryAgainBtn2 = document.getElementById("try-again-btn-2");

// Hide the results/error sections and go back to just the search bar.
function resetView() {
  errorBox.classList.add("d-none");
  resultsSection.classList.add("d-none");
  movieInput.value = "";
  movieInput.focus();
}

// Show a friendly error message with a "Try Again" button.
function showError(message) {
  loadingEl.classList.add("d-none");
  resultsSection.classList.add("d-none");
  errorText.textContent = message;
  errorBox.classList.remove("d-none");
}

// Build one Bootstrap card for a single recommended movie.
function buildMovieCard(movie) {
  const col = document.createElement("div");
  col.className = "col-12 col-sm-6 col-lg-4";

  col.innerHTML = `
    <div class="movie-card card">
      <img src="${movie.poster_url}" alt="${movie.title} poster"
           onerror="this.src='https://placehold.co/300x450/333333/ffffff?text=No+Image'" />
      <div class="card-body">
        <h5 class="card-title">${movie.title}</h5>
        <p class="match-score">Match score: ${(movie.score * 100).toFixed(0)}%</p>
        <p class="card-text">${movie.overview}</p>
      </div>
    </div>
  `;
  return col;
}

// Render the full results grid from the API response.
function renderResults(data) {
  loadingEl.classList.add("d-none");
  errorBox.classList.add("d-none");

  matchedTitleEl.textContent = data.matched_title;
  resultsGrid.innerHTML = ""; // clear old results first

  data.recommendations.forEach((movie) => {
    resultsGrid.appendChild(buildMovieCard(movie));
  });

  resultsSection.classList.remove("d-none");
}

// Call the Flask backend's /recommend endpoint.
async function fetchRecommendations(title) {
  loadingEl.classList.remove("d-none");
  errorBox.classList.add("d-none");
  resultsSection.classList.add("d-none");

  try {
    const response = await fetch(`/recommend?title=${encodeURIComponent(title)}`);
    const data = await response.json();

    if (!response.ok) {
      // Backend sends { error: "..." } for both "empty title" and
      // "movie not found" cases.
      showError(data.error || "Something went wrong. Please try again.");
      return;
    }

    renderResults(data);
  } catch (err) {
    // Network error, server down, etc.
    showError("Could not reach the server. Is app.py running?");
  }
}

// Handle the search form submit.
searchForm.addEventListener("submit", (event) => {
  event.preventDefault(); // stop the normal full-page form submit
  const title = movieInput.value.trim();
  if (title) {
    fetchRecommendations(title);
  }
});

// "Try Again" buttons just clear everything and refocus the search bar.
tryAgainBtn.addEventListener("click", resetView);
tryAgainBtn2.addEventListener("click", resetView);
