import math

from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify


# ================= CONTACT MODEL =================

class ContactMessage(models.Model):

    name = models.CharField(max_length=100)

    email = models.EmailField()

    subject = models.CharField(max_length=200)

    PROJECT_TYPE_CHOICES = [
        ('business', 'Business / Brand Website'),
        ('ecommerce', 'Online Store (E-commerce)'),
        ('webapp', 'Custom Web App / Management System'),
        ('landing', 'Landing Page / Portfolio'),
        ('redesign', 'Website Redesign / Fix'),
        ('other', 'Something Else'),
    ]

    BUDGET_CHOICES = [
        ('unsure', 'Not sure yet'),
        ('under_25k', 'Under Rs 25,000'),
        ('25k_50k', 'Rs 25,000 - 50,000'),
        ('50k_100k', 'Rs 50,000 - 100,000'),
        ('100k_plus', 'Rs 100,000+'),
    ]

    TIMELINE_CHOICES = [
        ('asap', 'As soon as possible'),
        ('1_month', 'Within a month'),
        ('1_3_months', '1 to 3 months'),
        ('flexible', 'Flexible'),
    ]

    FEATURE_CHOICES = [
        ('admin', 'Admin panel'),
        ('accounts', 'User accounts & login'),
        ('payments', 'Online payments'),
        ('booking', 'Booking system'),
        ('blog', 'Blog / news'),
        ('multilang', 'English + Urdu'),
        ('whatsapp', 'WhatsApp integration'),
        ('seo', 'SEO setup'),
    ]

    company = models.CharField(max_length=150, blank=True)

    project_type = models.CharField(max_length=20, choices=PROJECT_TYPE_CHOICES, blank=True)

    timeline = models.CharField(max_length=20, choices=TIMELINE_CHOICES, blank=True)

    features = models.CharField(
        max_length=300, blank=True,
        help_text="Features the client asked for, comma separated."
    )

    reference_url = models.URLField("reference website", blank=True)

    budget = models.CharField(max_length=20, choices=BUDGET_CHOICES, blank=True)

    message = models.TextField()

    # The stored values of the first statuses never change, so old leads keep theirs.
    STATUS_NEW = "new"
    STATUS_REPLIED = "replied"
    STATUS_DISCUSSION = "discussion"
    STATUS_PROPOSAL = "proposal"
    STATUS_WON = "won"
    STATUS_LOST = "lost"

    STATUS_CHOICES = [
        (STATUS_NEW, "New"),
        (STATUS_REPLIED, "Reviewed"),
        (STATUS_DISCUSSION, "In discussion"),
        (STATUS_PROPOSAL, "Proposal sent"),
        (STATUS_WON, "Completed (won)"),
        (STATUS_LOST, "Rejected"),
    ]

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default=STATUS_NEW,
        db_index=True,
    )

    notes = models.TextField(
        blank=True,
        help_text="Private notes: calls, quotes sent, follow-up dates. Only you can see this."
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Lead / Enquiry"
        verbose_name_plural = "Leads / Enquiries"

    def __str__(self):
        return f"{self.name} - {self.subject}"

    @property
    def feature_list(self):
        return [f.strip() for f in self.features.split(",") if f.strip()]


# ================= PROJECT MODEL =================

class PublishedProjectManager(models.Manager):

    def get_queryset(self):
        return super().get_queryset().filter(is_published=True)


class Project(models.Model):

    CATEGORY_CHOICES = [
        ('python', 'Python'),
        ('django', 'Django'),
        ('frontend', 'Frontend'),
    ]

    title = models.CharField(max_length=200)

    slug = models.SlugField(
        blank=True,
        null=True
    )

    description = models.TextField()

    image = models.ImageField(
        upload_to='projects/',
        blank=False,
        null=False
    )

    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES
    )

    KIND_CHOICES = [
        ('business', 'Business Website'),
        ('ecommerce', 'E-commerce'),
        ('webapp', 'Web Application'),
        ('system', 'Management System'),
        ('experience', 'Interactive Experience'),
    ]

    kind = models.CharField(
        "project type",
        max_length=20,
        choices=KIND_CHOICES,
        blank=True,
        help_text="What kind of project this is. Used by the filters on the Projects page."
    )

    technologies = models.CharField(
        max_length=255,
        help_text="Comma separated, e.g. Python, Django, Bootstrap"
    )

    github_link = models.URLField(
        blank=True
    )

    live_demo = models.URLField(
        blank=True
    )

    featured = models.BooleanField(
        default=False
    )

    is_published = models.BooleanField(
        "show on website",
        default=True,
        help_text="Untick to hide this project from the website without deleting it."
    )

    # ----- Case study (all optional; sections only show when filled) -----

    client = models.CharField(
        max_length=150,
        blank=True,
        help_text="e.g. Royal Stitch (Lahore)"
    )

    duration = models.CharField(
        max_length=100,
        blank=True,
        help_text="e.g. 3 weeks"
    )

    problem = models.TextField(
        blank=True,
        help_text="What problem did the client have?"
    )

    solution = models.TextField(
        blank=True,
        help_text="What did you build and how did it solve the problem?"
    )

    result = models.TextField(
        blank=True,
        help_text="What changed after launch? Numbers work best."
    )

    contribution = models.TextField(
        "my contribution",
        blank=True,
        help_text="What you personally did: design, frontend, backend, deployment..."
    )

    features = models.TextField(
        blank=True,
        help_text="Key features, one per line."
    )

    challenges = models.TextField(
        blank=True,
        help_text="What was hard to build, and how you solved it."
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    objects = models.Manager()
    public = PublishedProjectManager()

    def save(self, *args, **kwargs):

        if not self.slug:
            self.slug = slugify(self.title)

        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("project_detail", args=[self.slug])

    @property
    def has_case_study(self):
        return bool(self.problem or self.solution or self.result)

    @property
    def feature_list(self):
        return [line.strip(" -•\t") for line in self.features.splitlines() if line.strip(" -•\t")]

    @property
    def tech_list(self):
        separator = "," if "," in self.technologies else None
        return [tech.strip() for tech in self.technologies.split(separator) if tech.strip()]

    def __str__(self):
        return self.title


# ================= PROJECT GALLERY =================

class ProjectImage(models.Model):

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="gallery"
    )

    image = models.ImageField(upload_to="projects/gallery/")

    caption = models.CharField(max_length=200, blank=True)

    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.caption or f"{self.project.title} image"


# ================= BLOG POST =================

class Post(models.Model):

    title = models.CharField(max_length=200)

    slug = models.SlugField(max_length=220, unique=True, blank=True)

    excerpt = models.CharField(
        max_length=300,
        help_text="1-2 lines shown on the blog list and in Google results."
    )

    cover_image = models.ImageField(upload_to="blog/", blank=True)

    body = models.TextField(
        help_text="Leave an empty line between paragraphs. Use ## for a heading, - for a bullet point and **text** for bold."
    )

    tags = models.CharField(
        max_length=200,
        blank=True,
        help_text="Comma separated, e.g. Django, SEO, Tips"
    )

    is_published = models.BooleanField(default=False)

    is_featured = models.BooleanField(
        default=False,
        help_text="Show this article in the big card at the top of the blog."
    )

    published_at = models.DateTimeField(default=timezone.now)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-published_at"]

    def save(self, *args, **kwargs):

        if not self.slug:
            base = slugify(self.title)[:200] or "post"
            slug = base
            n = 2
            while Post.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base}-{n}"
                n += 1
            self.slug = slug

        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("post_detail", args=[self.slug])

    @property
    def tag_list(self):
        return [tag.strip() for tag in self.tags.split(",") if tag.strip()]

    @property
    def reading_time(self):
        return max(1, math.ceil(len(self.body.split()) / 200))

    def __str__(self):
        return self.title


# ================= TESTIMONIAL MODEL =================

class Testimonial(models.Model):

    name = models.CharField(max_length=100)

    role = models.CharField(
        "designation",
        max_length=150,
        blank=True,
        help_text="e.g. Owner"
    )

    company = models.CharField(max_length=150, blank=True)

    project = models.ForeignKey(
        "Project",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="testimonials",
        help_text="The project this review is about (optional)."
    )

    photo = models.ImageField(upload_to="testimonials/", blank=True)

    is_featured = models.BooleanField(default=False, help_text="Show first on the home page.")

    message = models.TextField()

    rating = models.PositiveSmallIntegerField(
        default=5,
        choices=[(i, i) for i in range(1, 6)]
    )

    is_published = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-is_featured", "-created_at"]

    def __str__(self):
        return f"{self.name} ({self.rating}/5)"


# ================= TIKTOK VIDEOS =================

class TikTokVideo(models.Model):
    """A TikTok video shown in the "From my TikTok" section of the home page.

    Paste the link; the title and thumbnail are fetched from TikTok's official
    oEmbed service when you save, and the thumbnail is stored on this site
    (TikTok's own image links expire after a few hours).
    """

    url = models.URLField(
        "TikTok link",
        max_length=500,
        help_text="Open the video on TikTok and copy its link, e.g. https://www.tiktok.com/@legend765463/video/7312345678901234567",
    )

    video_id = models.CharField(max_length=32, blank=True, editable=False)

    title = models.CharField(
        max_length=200,
        blank=True,
        help_text="Filled in from TikTok automatically. You can change it.",
    )

    thumbnail = models.ImageField(
        upload_to="tiktok/",
        blank=True,
        help_text="Downloaded from TikTok automatically. You can upload your own instead.",
    )

    order = models.PositiveSmallIntegerField(default=0, help_text="Lower numbers show first.")

    is_published = models.BooleanField("show on website", default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order", "-created_at"]
        verbose_name = "TikTok video"
        verbose_name_plural = "TikTok videos"

    def __str__(self):
        return self.title or self.url

    @property
    def player_url(self):
        return f"https://www.tiktok.com/player/v1/{self.video_id}?autoplay=1&music_info=0&description=0&rel=0"



# ================= WEBSITE SETTINGS =================

def validate_cv_size(file):
    if file and file.size > 5 * 1024 * 1024:
        raise ValidationError("The CV must be smaller than 5 MB.")


class SiteSettings(models.Model):
    """Site-wide settings edited from the admin (always row pk=1)."""

    available_for_work = models.BooleanField(
        default=True, help_text="Shows the green \"available\" badges across the site."
    )
    availability_text = models.CharField(max_length=80, default="Available for freelance work")
    hero_headline = models.CharField(
        max_length=160,
        default="Building Modern Digital Experiences That Help Businesses Grow.",
        help_text="The big sentence under your name on the home page.",
    )
    cv_file = models.FileField(
        "CV (PDF)",
        upload_to="cv/",
        blank=True,
        validators=[FileExtensionValidator(["pdf"]), validate_cv_size],
        help_text="Upload a new CV to replace the current one. Leave empty to keep the built-in CV.",
    )
    email = models.EmailField(default="uiux6006@gmail.com")
    whatsapp_number = models.CharField(
        max_length=20, default="923238144826", help_text="Country code and number, digits only, e.g. 923238144826"
    )
    github_url = models.URLField(default="https://github.com/uiux6006-star")
    linkedin_url = models.URLField(blank=True, default="https://www.linkedin.com/in/rana-umar-476b19409")
    tiktok_url = models.URLField(blank=True, default="https://www.tiktok.com/@legend765463")

    class Meta:
        verbose_name = "Website settings"
        verbose_name_plural = "Website settings"

    def __str__(self):
        return "Website settings"

    def clean(self):
        digits = "".join(c for c in self.whatsapp_number if c.isdigit())
        if len(digits) < 10:
            raise ValidationError({"whatsapp_number": "Enter the full number with country code, e.g. 923238144826."})
        self.whatsapp_number = digits

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        pass  # the settings row is permanent

    @classmethod
    def load(cls):
        return cls.objects.filter(pk=1).first() or cls()


# ================= SKILLS =================

class Skill(models.Model):
    """One node of the Skills Universe. No percentages: three honest levels."""

    GROUP_CHOICES = [
        ("frontend", "Frontend"),
        ("backend", "Backend"),
        ("database", "Database"),
        ("concepts", "Programming Concepts"),
        ("tools", "Design & Tools"),
    ]
    LEVEL_CHOICES = [
        ("Building Projects", "Building Projects"),
        ("Working With", "Working With"),
        ("Learning", "Learning"),
    ]

    key = models.SlugField(max_length=40, unique=True, help_text="Short id, e.g. django")
    name = models.CharField(max_length=60)
    group = models.CharField(max_length=20, choices=GROUP_CHOICES)
    icon = models.CharField(max_length=60, default="fas fa-code", help_text="Font Awesome classes, e.g. fab fa-python")
    level = models.CharField(max_length=20, choices=LEVEL_CHOICES, default="Working With")
    about = models.TextField(help_text="What this skill means in your work.")
    builds = models.TextField(blank=True, help_text="What you can build with it, one per line.")
    related = models.ManyToManyField("self", blank=True, help_text="Skills it connects to in the universe.")
    match = models.CharField(
        max_length=200, blank=True,
        help_text="Words to find real projects that use it, comma separated, e.g. django",
    )
    order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField("show on website", default=True)

    class Meta:
        ordering = ["order", "name"]

    def __str__(self):
        return self.name

    @property
    def build_list(self):
        return [b.strip() for b in self.builds.splitlines() if b.strip()]

    @property
    def match_list(self):
        return [m.strip().lower() for m in self.match.split(",") if m.strip()]


# ================= SERVICES =================

class Service(models.Model):

    name = models.CharField(max_length=80)
    icon = models.CharField(max_length=60, default="fas fa-code", help_text="Font Awesome classes, e.g. fas fa-store")
    description = models.TextField()
    deliverables = models.TextField(blank=True, help_text="One per line.")
    technologies = models.CharField(max_length=200, blank=True, help_text="Comma separated.")
    projects_query = models.CharField(
        max_length=80, blank=True,
        help_text="Optional filter for \"Related projects\", e.g. kind=business or category=django",
    )
    estimate_type = models.CharField(
        max_length=20, blank=True,
        help_text="Optional. Opens the Project Planner with this package: landing, business, ecommerce or webapp.",
    )
    order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField("show on website", default=True)

    class Meta:
        ordering = ["order", "name"]

    def __str__(self):
        return self.name

    @property
    def deliverable_list(self):
        return [d.strip() for d in self.deliverables.splitlines() if d.strip()]

    @property
    def tech_list(self):
        return [t.strip() for t in self.technologies.split(",") if t.strip()]


# ================= EXPERIENCE & EDUCATION =================

class TimelineEntry(models.Model):

    KIND_CHOICES = [
        ("experience", "Experience"),
        ("education", "Education"),
        ("certification", "Course / certification"),
    ]

    kind = models.CharField(max_length=20, choices=KIND_CHOICES)
    title = models.CharField(max_length=120, help_text="e.g. Freelance Full Stack Developer, or F.A. (IT)")
    place = models.CharField(max_length=150, blank=True, help_text="Company, school or platform.")
    period = models.CharField(max_length=60, blank=True, help_text="e.g. 2026 — Present")
    points = models.TextField(blank=True, help_text="Achievements or details, one per line.")
    order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField("show on website", default=True)

    class Meta:
        ordering = ["kind", "order"]
        verbose_name = "Experience / education entry"
        verbose_name_plural = "Experience & education"

    def __str__(self):
        return f"{self.get_kind_display()}: {self.title}"

    @property
    def point_list(self):
        return [p.strip() for p in self.points.splitlines() if p.strip()]
