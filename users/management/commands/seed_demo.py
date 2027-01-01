"""Fill a local database with demo developers, projects, reviews and messages."""

from io import BytesIO

from django.conf import settings
from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from PIL import Image, ImageDraw, ImageFont

from projects.models import Project, Review, Tag
from users.models import Message

PASSWORD = "demo-pass-123"
ADMIN_USERNAME = "demo_admin"

DEVELOPERS = [
    {
        "username": "demo_asha",
        "name": "Asha Demo",
        "location": "Pune",
        "short_intro": "Backend developer working with Django",
        "bio": "I build web services and internal tools. I care about clear data models, "
        "useful error messages and tests that explain the rules.",
        "skills": {
            "Django": "Server-rendered apps, REST APIs and the admin site.",
            "PostgreSQL": "Schema design, indexes and query plans.",
            "Docker": "",
            "Redis": "",
        },
        "projects": [
            (
                "Expense Splitter",
                "Keeps track of shared costs in a group and works out the smallest "
                "number of payments that settles everyone up.",
                ["Django", "HTMX", "SQLite"],
                "#dbe7fc",
            ),
            (
                "Library Desk",
                "A small lending system for a school library with due dates, "
                "reminders and barcode search.",
                ["Python", "Django", "PostgreSQL"],
                "#d9efe6",
            ),
        ],
    },
    {
        "username": "demo_rohan",
        "name": "Rohan Demo",
        "location": "Bengaluru",
        "short_intro": "Frontend developer and accessibility fan",
        "bio": "I turn rough ideas into interfaces people can use with a mouse, a keyboard "
        "or a screen reader.",
        "skills": {
            "React": "Component design, state and testing.",
            "CSS": "Responsive layouts without a framework.",
            "Figma": "",
        },
        "projects": [
            (
                "Colour Contrast Checker",
                "Paste two colours and see whether the pair is readable, with "
                "suggestions for the nearest passing shade.",
                ["JavaScript", "CSS", "Accessibility"],
                "#fdeccd",
            ),
            (
                "Reading List",
                "Save articles for later and read them offline.",
                ["React", "IndexedDB"],
                "#f6dfe2",
            ),
        ],
    },
    {
        "username": "demo_meera",
        "name": "Meera Demo",
        "location": "Jaipur",
        "short_intro": "Mobile developer, Flutter and Kotlin",
        "bio": "Mobile apps that stay fast on old phones and poor networks.",
        "skills": {"Flutter": "Apps for Android and iOS from one codebase.", "Kotlin": ""},
        "projects": [
            (
                "Bus Buddy",
                "Shows the next buses from nearby stops and works offline.",
                ["Flutter", "Dart"],
                "#e4e0f5",
            ),
            (
                "Water Log",
                "A one-tap tracker for how much water you drink in a day.",
                ["Kotlin", "Android"],
                "#d5eef3",
            ),
        ],
    },
    {
        "username": "demo_kabir",
        "name": "Kabir Demo",
        "location": "Delhi",
        "short_intro": "Data engineer",
        "bio": "Pipelines, warehouses and dashboards.",
        "skills": {"Python": "Data pipelines and automation.", "Airflow": "", "SQL": ""},
        "projects": [
            (
                "Air Quality Notebook",
                "Cleans public air quality readings and charts them by city and month.",
                ["Python", "Pandas", "Jupyter"],
                "#e6ecd6",
            ),
        ],
    },
    {
        "username": "demo_zoya",
        "name": "Zoya Demo",
        "location": "Hyderabad",
        "short_intro": "DevOps engineer",
        "bio": "I automate the boring parts of shipping software.",
        "skills": {"Linux": "Servers, networking and debugging.", "Terraform": "", "Go": ""},
        "projects": [],
    },
    {
        "username": "demo_arjun",
        "name": "Arjun Demo",
        "location": "Kochi",
        "short_intro": "Student learning full stack development",
        "bio": "Learning in public. Feedback on my projects is welcome.",
        "skills": {"HTML": "", "JavaScript": "", "Node.js": ""},
        "projects": [],
    },
    {
        "username": "demo_nisha",
        "name": "Nisha Demo",
        "location": "Mumbai",
        "short_intro": "QA engineer who writes code",
        "bio": "I break things before users do.",
        "skills": {"Playwright": "End-to-end tests that are not flaky.", "Python": ""},
        "projects": [],
    },
]

# reviewer, project, vote, comment
REVIEWS = [
    ("demo_rohan", "Expense Splitter", "up", "The settle-up screen is very clear."),
    ("demo_meera", "Expense Splitter", "up", "Would love to have this on my phone."),
    ("demo_kabir", "Expense Splitter", "down", "Rounding is off when three people share 100."),
    ("demo_asha", "Colour Contrast Checker", "up", "Used it today. The suggestions are handy."),
    ("demo_nisha", "Colour Contrast Checker", "up", ""),
    ("demo_asha", "Bus Buddy", "up", "Offline mode works well on the metro."),
    ("demo_zoya", "Library Desk", "up", "Setup took five minutes. Nice documentation."),
]

# sender, subject, body, already read
MESSAGES_TO_ASHA = [
    ("demo_rohan", "Working together?", "Hi Asha,\n\nI could help with the front end.", False),
    ("demo_arjun", "Question about Django", "How did you learn the ORM?", True),
]


class Command(BaseCommand):
    help = "Create demo data for local use. Only the demo_* accounts are replaced."

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.DEBUG or settings.USE_CLOUDINARY:
            raise CommandError("seed_demo only runs locally: DEBUG on and no Cloudinary keys.")

        usernames = [developer["username"] for developer in DEVELOPERS]
        self._remove_old_demo_data(usernames)
        profiles = {
            developer["username"]: self._create_developer(developer) for developer in DEVELOPERS
        }
        User.objects.create_superuser(ADMIN_USERNAME, "demo_admin@example.com", PASSWORD)
        for reviewer, title, value, body in REVIEWS:
            Review.objects.create(
                owner=profiles[reviewer],
                project=Project.objects.get(title=title, owner__in=profiles.values()),
                value=value,
                body=body,
            )
        for sender, subject, body, is_read in MESSAGES_TO_ASHA:
            Message.objects.create(
                sender=profiles[sender],
                recipient=profiles["demo_asha"],
                name=profiles[sender].name,
                email=profiles[sender].email,
                subject=subject,
                body=body,
                is_read=is_read,
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"Demo data ready. Log in as demo_asha, demo_rohan or {ADMIN_USERNAME} (admin). "
                f"Password: {PASSWORD}"
            )
        )

    @staticmethod
    def _remove_old_demo_data(usernames):
        demo_projects = Project.objects.filter(owner__username__in=usernames)
        for project in demo_projects:
            project.featured_image.delete(save=False)
        Message.objects.filter(recipient__username__in=usernames).delete()
        User.objects.filter(username__in=[*usernames, ADMIN_USERNAME]).delete()

    def _create_developer(self, data):
        username = data["username"]
        user = User.objects.create_user(
            username, f"{username}@example.com", PASSWORD, first_name=data["name"]
        )
        profile = user.profile
        profile.location = data["location"]
        profile.short_intro = data["short_intro"]
        profile.bio = data["bio"]
        profile.social_github = "https://github.com/"
        profile.save()

        for name, description in data["skills"].items():
            profile.skill_set.create(name=name, description=description)
        for title, description, tag_names, colour in data["projects"]:
            project = profile.project_set.create(
                title=title,
                description=description,
                source_link="https://example.com/source",
                demo_link="https://example.com/demo",
            )
            project.featured_image.save(f"demo-{project.id}.png", self._draw_cover(title, colour))
            tags = [
                Tag.objects.filter(name__iexact=name).first() or Tag.objects.create(name=name)
                for name in tag_names
            ]
            project.tags.set(tags)
        return profile

    @staticmethod
    def _draw_cover(title, colour):
        image = Image.new("RGB", (960, 540), colour)
        draw = ImageDraw.Draw(image)
        draw.rounded_rectangle((120, 90, 840, 620), radius=18, fill="white")
        draw.rectangle((120, 150, 840, 153), fill=colour)
        for index in range(3):
            left = 150 + index * 30
            draw.ellipse((left, 113, left + 16, 129), fill=colour)
        draw.text((170, 195), title, fill="#16264c", font=ImageFont.load_default(44))
        for index, width in enumerate((560, 480, 520, 300)):
            top = 290 + index * 50
            draw.rounded_rectangle((170, top, 170 + width, top + 20), radius=10, fill=colour)
        output = BytesIO()
        image.save(output, format="PNG")
        return ContentFile(output.getvalue())
