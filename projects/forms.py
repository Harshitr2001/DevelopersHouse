from django import forms

from .models import Project, Review, Tag


class ProjectForm(forms.ModelForm):
    tag_names = forms.CharField(
        label="Tags",
        required=False,
        max_length=500,
        help_text="Separate tags with commas, for example: Django, Python",
    )

    class Meta:
        model = Project
        fields = ["title", "featured_image", "description", "demo_link", "source_link"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 6}),
            "demo_link": forms.URLInput(attrs={"placeholder": "https://"}),
            "source_link": forms.URLInput(attrs={"placeholder": "https://"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance._state.adding:
            self.fields["tag_names"].initial = ", ".join(
                self.instance.tags.values_list("name", flat=True)
            )

    def clean_tag_names(self):
        """Return unique tag names, ignoring case and keeping the order typed."""
        names = {}
        for raw_name in self.cleaned_data["tag_names"].split(","):
            name = raw_name.strip()
            if len(name) > 50:
                raise forms.ValidationError("Each tag must be 50 characters or fewer.")
            if name:
                names.setdefault(name.lower(), name)
        return list(names.values())

    def save_for(self, owner):
        project = self.save(commit=False)
        project.owner = owner
        project.save()
        project.tags.set(
            [self._find_or_create_tag(name) for name in self.cleaned_data["tag_names"]]
        )
        return project

    @staticmethod
    def _find_or_create_tag(name):
        return Tag.objects.filter(name__iexact=name).first() or Tag.objects.create(name=name)


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ["value", "body"]
        labels = {"value": "Your vote", "body": "Comment (optional)"}
        widgets = {"body": forms.Textarea(attrs={"rows": 4})}
