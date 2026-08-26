from decimal import Decimal

from django.core.management.base import (
    BaseCommand,
)

from main.models import (
    Direction,
    Service,
    SiteSettings,
    Specialist,
)


class Command(BaseCommand):
    help = (
        "Заполняет сайт контактами, "
        "специалистами и услугами"
    )

    def handle(
        self,
        *args,
        **options,
    ):
        SiteSettings.objects.get_or_create(
            pk=1,
            defaults={
                "site_name": (
                    "НейроАрт Терапия"
                ),

                "tagline": (
                    "Бережное пространство "
                    "для развития, самопознания "
                    "и внутренних изменений."
                ),

                "phone": (
                    "+7 (928) 068-71-45"
                ),

                "email": (
                    "fontalchaka@mail.ru"
                ),

                "address": (
                    "г. Владикавказ, "
                    "ул. Леонова, 6А"
                ),

                "working_hours": (
                    "По предварительной записи"
                ),

                "whatsapp_url": (
                    "https://wa.me/79280687145"
                ),
            },
        )

        neuropsychologist = (
            self.get_specialist(
                direction=(
                    Direction.NEUROPSYCHOLOGY
                ),

                name="Нейропсихолог",

                bio=(
                    "Помогает детям и взрослым "
                    "развивать внимание, память, "
                    "мышление и навыки "
                    "саморегуляции."
                ),

                order=1,
            )
        )

        art_therapist = (
            self.get_specialist(
                direction=(
                    Direction.ART_THERAPY
                ),

                name="Арт-терапевт",

                bio=(
                    "Создаёт безопасное "
                    "пространство для исследования "
                    "эмоций через рисование, "
                    "коллаж и лепку."
                ),

                order=2,
            )
        )

        services = [
            {
                "name": (
                    "Нейропсихологическая "
                    "диагностика"
                ),

                "specialist": (
                    neuropsychologist
                ),

                "description": (
                    "Комплексная оценка внимания, "
                    "памяти, мышления, речи "
                    "и саморегуляции."
                ),

                "base_price": Decimal("3000"),
                "trial_price": Decimal("2000"),
                "duration_minutes": 60,

                "service_type": (
                    Direction.NEUROPSYCHOLOGY
                ),

                "order": 1,
            },

            {
                "name": (
                    "Индивидуальная "
                    "нейрокоррекция"
                ),

                "specialist": (
                    neuropsychologist
                ),

                "description": (
                    "Индивидуальное занятие "
                    "для развития познавательных "
                    "функций и учебных навыков."
                ),

                "base_price": Decimal("2500"),
                "trial_price": Decimal("1800"),
                "duration_minutes": 50,

                "service_type": (
                    Direction.NEUROPSYCHOLOGY
                ),

                "order": 2,
            },

            {
                "name": (
                    "Консультация для родителей"
                ),

                "specialist": (
                    neuropsychologist
                ),

                "description": (
                    "Разбор трудностей ребёнка "
                    "и рекомендации для поддержки "
                    "и занятий дома."
                ),

                "base_price": Decimal("2500"),
                "trial_price": Decimal("1500"),
                "duration_minutes": 60,

                "service_type": (
                    Direction.NEUROPSYCHOLOGY
                ),

                "order": 3,
            },

            {
                "name": (
                    "Индивидуальная арт-терапия"
                ),

                "specialist": art_therapist,

                "description": (
                    "Бережная работа с эмоциями "
                    "через цвет, образы "
                    "и творческий процесс."
                ),

                "base_price": Decimal("2500"),
                "trial_price": Decimal("1500"),
                "duration_minutes": 60,

                "service_type": (
                    Direction.ART_THERAPY
                ),

                "order": 4,
            },

            {
                "name": (
                    "Групповое "
                    "арт-терапевтическое занятие"
                ),

                "specialist": art_therapist,

                "description": (
                    "Творческая встреча "
                    "в небольшой группе "
                    "для снятия напряжения."
                ),

                "base_price": Decimal("1800"),
                "trial_price": Decimal("1200"),
                "duration_minutes": 90,

                "service_type": (
                    Direction.ART_THERAPY
                ),

                "order": 5,
            },

            {
                "name": (
                    "Творческая мастерская"
                ),

                "specialist": art_therapist,

                "description": (
                    "Тематическое занятие "
                    "с красками, коллажем "
                    "или глиной."
                ),

                "base_price": Decimal("2000"),
                "trial_price": Decimal("1500"),
                "duration_minutes": 120,

                "service_type": (
                    Direction.ART_THERAPY
                ),

                "order": 6,
            },
        ]

        for service_data in services:
            name = service_data.pop("name")
            specialist = service_data.pop(
                "specialist"
            )

            Service.objects.get_or_create(
                name=name,
                specialist=specialist,
                defaults=service_data,
            )

        self.stdout.write(
            self.style.SUCCESS(
                "Сайт успешно заполнен."
            )
        )

    def get_specialist(
        self,
        direction,
        name,
        bio,
        order,
    ):
        specialist = (
            Specialist.objects
            .filter(direction=direction)
            .first()
        )

        if specialist:
            return specialist

        return Specialist.objects.create(
            name=name,
            direction=direction,
            bio=bio,
            order=order,
        )

