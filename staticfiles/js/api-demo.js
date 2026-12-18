// Small demo on the API page - calls GET /api/trails/ with a filter
document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('api-search');
    const results = document.getElementById('api-results');

    form.addEventListener('submit', (event) => {
        event.preventDefault();

        const params = new URLSearchParams(new FormData(form));

        fetch(`${results.dataset.apiUrl}?${params}`)
            .then(response => response.json())
            .then(data => {
                results.innerHTML = '';

                if (data.results.length === 0) {
                    const empty = document.createElement('li');
                    empty.className = 'list-group-item text-muted';
                    empty.textContent = 'No trails found.';
                    results.append(empty);
                    return;
                }

                data.results.forEach(trail => {
                    const item = document.createElement('li');
                    item.className = 'list-group-item d-flex justify-content-between';
                    item.textContent = `${trail.name} (${trail.region.name}) - ${trail.length_km} km`;

                    const rating = document.createElement('span');
                    rating.className = 'text-muted';
                    rating.textContent = trail.average_rating ? `${trail.average_rating} / 5` : 'no reviews';

                    item.append(rating);
                    results.append(item);
                });
            })
            .catch(() => {
                results.innerHTML = '<li class="list-group-item text-danger">Could not load the trails.</li>';
            });
    });
});
