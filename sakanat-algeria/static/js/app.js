// This file contains the JavaScript code for the frontend, including API calls and dynamic content updates.

document.addEventListener("DOMContentLoaded", function() {
    const contentArea = document.getElementById("contentArea");
    const searchInput = document.getElementById("searchInput");
    const wilayaFilter = document.getElementById("wilayaFilter");
    const areaFilter = document.getElementById("areaFilter");
    const maxBudgetFilter = document.getElementById("maxBudgetFilter");
    const toggleViewBtn = document.getElementById("toggleViewBtn");
    const toastBox = document.getElementById("toastBox");
    let activeCat = "all";
    let isMapView = false;

    function showToast(msg) {
        toastBox.textContent = msg;
        toastBox.classList.add("show");
        clearTimeout(window.__toastTimer);
        window.__toastTimer = setTimeout(() => toastBox.classList.remove("show"), 2200);
    }

    async function fetchListings() {
        const query = new URLSearchParams({
            category: activeCat,
            wilaya: wilayaFilter.value,
            area: areaFilter.value,
            budget: maxBudgetFilter.value
        });

        try {
            const response = await fetch(`/api/listings?${query}`);
            if (!response.ok) throw new Error("Failed to fetch listings");
            const data = await response.json();
            renderListings(data);
        } catch (error) {
            showToast("تعذر تحميل الإعلانات");
            console.error(error);
        }
    }

    function renderListings(listings) {
        contentArea.innerHTML = listings.length ? listings.map(renderListingCard).join("") : `
            <div class="box-panel empty-state">
                <div class="empty-icon">🏠</div>
                <div class="box-title">لا توجد إعلانات سكن بعد</div>
                <div class="box-sub">كن أول من ينشر إعلاناً. أضف السكن وصور الإعلان ليظهر هنا للبحث والمفضلة.</div>
                <button class="btn-primary" onclick="activeTab='add'; render();">➕ أضف أول سكن</button>
            </div>
        `;
    }

    function renderListingCard(item) {
        return `
            <div class="card" onclick="openModal(${item.id})">
                <div class="card-banner ${item.images.length ? "has-photo" : ""}" style="${item.images.length ? `background-image:url('${item.images[0]}')` : ""}">
                    <span class="price-tag">${item.priceLabel}</span>
                </div>
                <div class="card-body">
                    <div class="card-title">${item.title}</div>
                    <div class="card-loc">${item.area} • ${item.rooms} • ${item.floor}</div>
                </div>
            </div>
        `;
    }

    function toggleView() {
        isMapView = !isMapView;
        toggleViewBtn.textContent = isMapView ? "قائمة" : "خريطة";
        fetchListings();
    }

    searchInput.addEventListener("input", fetchListings);
    wilayaFilter.addEventListener("change", fetchListings);
    areaFilter.addEventListener("input", fetchListings);
    maxBudgetFilter.addEventListener("change", fetchListings);
    toggleViewBtn.addEventListener("click", toggleView);

    fetchListings();
});