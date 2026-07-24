(() => {
    const form = document.querySelector(
        "#booking-form"
    );

    if (!form) {
        return;
    }

    const specialistSelect =
        form.querySelector("#id_specialist");

    const serviceSelect =
        form.querySelector("#id_service");

    const serviceInfo =
        form.querySelector("#service-info");

    const endpoint =
        form.dataset.servicesUrl;

    let services = [];

   
function money(value) {
    return `${Number(value).toFixed(0)} ₽`;
}


    function showServiceInfo() {
        const selected = services.find(
            (item) =>
                String(item.id)
                === serviceSelect.value
        );

        if (!selected) {
            serviceInfo.hidden = true;

            form.querySelectorAll(
                "[data-price-type]"
            ).forEach((node) => {
                node.textContent = "";
            });

            return;
        }

        serviceInfo.textContent =
            `Длительность: ${selected.duration} мин. `
            + `Основная встреча: ${money(selected.base_price)}. `
            + `Пробная встреча: ${money(selected.trial_price)}.`;

        serviceInfo.hidden = false;

        const probePrice = form.querySelector(
            '[data-price-type="probe"]'
        );

        const mainPrice = form.querySelector(
            '[data-price-type="main"]'
        );

        if (probePrice) {
            probePrice.textContent =
                money(selected.trial_price);
        }

        if (mainPrice) {
            mainPrice.textContent =
                money(selected.base_price);
        }
    }

    async function loadServices(
        keepCurrent = false
    ) {
        const specialistId =
            specialistSelect.value;

        const currentService =
            keepCurrent
                ? serviceSelect.value
                : "";

        serviceSelect.disabled = true;

        serviceSelect.innerHTML =
            '<option value="">Загрузка...</option>';

        services = [];

        if (!specialistId) {
            serviceSelect.innerHTML =
                '<option value="">Сначала выберите специалиста</option>';

            serviceSelect.disabled = false;

            showServiceInfo();

            return;
        }

        try {
            const response = await fetch(
                `${endpoint}?specialist=${encodeURIComponent(specialistId)}`,
                {
                    headers: {
                        "X-Requested-With":
                            "XMLHttpRequest",
                    },
                }
            );

            if (!response.ok) {
                throw new Error(
                    "Ошибка загрузки услуг"
                );
            }

            const data =
                await response.json();

            services = data.services;

            serviceSelect.innerHTML =
                '<option value="">Выберите услугу</option>';

            services.forEach((item) => {
                const option = new Option(
                    `${item.name} — ${item.duration} мин`,
                    item.id
                );

                serviceSelect.add(option);
            });

            if (currentService) {
                serviceSelect.value =
                    currentService;
            }
        } catch (error) {
            serviceSelect.innerHTML =
                '<option value="">Не удалось загрузить услуги</option>';
        } finally {
            serviceSelect.disabled = false;

            showServiceInfo();
        }
    }

    specialistSelect.addEventListener(
        "change",
        () => loadServices(false)
    );

    serviceSelect.addEventListener(
        "change",
        showServiceInfo
    );

    if (specialistSelect.value) {
        loadServices(true);
    }
})();


