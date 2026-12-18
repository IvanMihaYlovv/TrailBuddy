// Refreshes the "Upcoming group hikes" box on the home page with data from our REST API
document.addEventListener('DOMContentLoaded', () => {
    const container = document.getElementById('upcoming-hikes');

    if (!container) {
        return;
    }

    fetch(container.dataset.apiUrl, {headers: {'Accept': 'application/json'}})
        .then(response => {
            if (!response.ok) {
                throw new Error(`API error ${response.status}`);
            }
            return response.json();
        })
        .then(data => {
            const hikes = data.results.slice(0, 4);

            if (hikes.length === 0) {
                return;
            }

            container.innerHTML = '';

            hikes.forEach(hike => {
                const link = document.createElement('a');
                link.className = 'list-group-item list-group-item-action d-flex justify-content-between align-items-center';
                link.href = hike.details_url;

                const info = document.createElement('div');
                const title = document.createElement('div');
                title.className = 'fw-semibold';
                title.textContent = hike.title;  // textContent - no XSS

                const meta = document.createElement('div');
                meta.className = 'small text-muted';
                const date = new Date(hike.start_datetime);
                meta.textContent = `🥾 ${hike.trail_name} · 📅 ${date.toLocaleString()}`;

                info.append(title, meta);

                const badge = document.createElement('span');
                badge.className = 'badge rounded-pill text-bg-success';
                badge.textContent = `${hike.spots_left} free`;

                link.append(info, badge);
                container.append(link);
            });
        })
        .catch(error => console.log(error));  // the server rendered list stays if the API fails
});
