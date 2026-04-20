// ===== Elements =====
const grid = document.getElementById('grid');
const resultTitle = document.getElementById('resultTitle');
const heroSection = document.getElementById('heroSection');
const movieDetails = document.getElementById('movieDetails');
const detailsPoster = document.getElementById('detailsPoster');
const detailsTitle = document.getElementById('detailsTitle');
const detailsYearRating = document.getElementById('detailsYearRating');
const detailsOverview = document.getElementById('detailsOverview');
const similarGrid = document.getElementById('similarGrid');
const searchInput = document.getElementById('searchInput');
const searchBtn = document.getElementById('searchBtn');

// ===== Helper: Render Movies =====
function renderMovies(moviesList) {
    grid.innerHTML = '';
    if (!moviesList || moviesList.length === 0) {
        grid.innerHTML = '<p class="text-gray-400 col-span-full">No movies found.</p>';
        return;
    }
    moviesList.forEach(movie => {
        const card = document.createElement('div');
        card.className = "bg-slate-900 rounded-2xl overflow-hidden shadow-lg cursor-pointer transition transform hover:scale-105";
        card.innerHTML = `
            <img src="${movie.Poster_Link}" alt="${movie.Series_Title}" class="w-full h-auto object-contain"/>
            <div class="p-3">
                <h4 class="font-semibold text-lg">${movie.Series_Title}</h4>
                <p class="text-sm text-gray-400">${movie.IMDB_Rating} ⭐ • ${movie.Released_Year}</p>
            </div>
        `;
        card.addEventListener('click', () => showMovieDetails(movie));
        grid.appendChild(card);
    });
}

// ===== Show Movie Details =====
function showMovieDetails(movie) {
    movieDetails.classList.remove('hidden');
    detailsPoster.src = movie.Poster_Link;
    detailsTitle.innerText = movie.Series_Title;
    detailsYearRating.innerText = `${movie.Released_Year} • ${movie.IMDB_Rating} ⭐`;
    detailsOverview.innerText = movie.Overview || 'No description available.';

    // Fetch similar movies (same genre)
    const primaryGenre = movie.Genre ? movie.Genre.split(',')[0] : '';
    fetch('/genre', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ genre: primaryGenre })
    })
    .then(res => res.json())
    .then(similar => {
        similarGrid.innerHTML = '';
        similar.forEach(sim => {
            if (sim.Series_Title === movie.Series_Title) return;
            const simCard = document.createElement('div');
            simCard.className = "bg-slate-900 rounded-2xl overflow-hidden shadow-lg cursor-pointer transition transform hover:scale-105";
            simCard.innerHTML = `
                <img src="${sim.Poster_Link}" alt="${sim.Series_Title}" class="w-full h-auto object-contain"/>
                <div class="p-3">
                    <h4 class="font-semibold text-lg">${sim.Series_Title}</h4>
                    <p class="text-sm text-gray-400">${sim.IMDB_Rating} ⭐ • ${sim.Released_Year}</p>
                </div>
            `;
            simCard.addEventListener('click', () => showMovieDetails(sim));
            similarGrid.appendChild(simCard);
        });
    });

    detailsPoster.scrollIntoView({ behavior: 'smooth' });
}

// ===== Tabs =====
function loadPopular() {
    resultTitle.innerText = "Popular Movies";
    heroSection.scrollIntoView({ behavior: 'smooth' });
    fetch('/popular').then(r => r.json()).then(renderMovies);
}

function loadGenre(genre) {
    resultTitle.innerText = genre + " Movies";
    heroSection.scrollIntoView({ behavior: 'smooth' });
    fetch('/genre', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ genre })
    }).then(r => r.json()).then(renderMovies);
}

// ===== Event Listeners =====
document.getElementById('homeTab').addEventListener('click', loadPopular);
document.getElementById('popularTab').addEventListener('click', loadPopular);

document.querySelectorAll('.genreOption').forEach(el => {
    el.addEventListener('click', () => loadGenre(el.dataset.genre));
});

document.getElementById('aboutTab').addEventListener('click', () => {
    resultTitle.innerText = "About Movieverse";
    heroSection.scrollIntoView({ behavior: 'smooth' });
    grid.innerHTML = '';
    movieDetails.classList.add('hidden');
    similarGrid.innerHTML = '';
    grid.innerHTML = `<p class="text-gray-400 col-span-full text-center max-w-xl mx-auto">
        Movieverse is a smart movie recommendation web app that uses IMDb ratings and genres to suggest the best movies.
    </p>`;
});

// ===== Search =====
searchBtn.addEventListener('click', () => {
    const query = searchInput.value.trim();
    if (!query) return;
    fetch('/search', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ title: query })
    }).then(r => r.json()).then(renderMovies);
});

// ===== Initial Load =====
loadPopular();
