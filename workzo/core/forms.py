from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import UserProfile, WorkerProfile, Service, Booking, Review


# ──────────────────────────────────────────────
#  USER REGISTRATION FORM
# ──────────────────────────────────────────────
class UserRegisterForm(UserCreationForm):
    email      = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=50, required=True)
    last_name  = forms.CharField(max_length=50, required=True)
    phone      = forms.CharField(max_length=15)
    city       = forms.CharField(max_length=100)
    address    = forms.CharField(widget=forms.Textarea(attrs={'rows': 2}), required=False)

    class Meta:
        model  = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email      = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name  = self.cleaned_data['last_name']
        if commit:
            user.save()
            UserProfile.objects.create(
                user    = user,
                phone   = self.cleaned_data.get('phone', ''),
                city    = self.cleaned_data.get('city', ''),
                address = self.cleaned_data.get('address', ''),
            )
        return user


# ──────────────────────────────────────────────
#  WORKER REGISTRATION FORM
# ──────────────────────────────────────────────
class WorkerRegisterForm(UserCreationForm):
    email      = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=50)
    last_name  = forms.CharField(max_length=50)
    phone      = forms.CharField(max_length=15)
    city       = forms.CharField(max_length=100)
    address    = forms.CharField(widget=forms.Textarea(attrs={'rows': 2}), required=False)
    experience = forms.IntegerField(min_value=0, max_value=50, initial=0)
    hourly_rate = forms.DecimalField(max_digits=8, decimal_places=2, initial=200)
    bio        = forms.CharField(widget=forms.Textarea(attrs={'rows': 3}), required=False)

    class Meta:
        model  = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email      = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name  = self.cleaned_data['last_name']
        if commit:
            user.save()
            WorkerProfile.objects.create(
                user        = user,
                phone       = self.cleaned_data.get('phone', ''),
                city        = self.cleaned_data.get('city', ''),
                address     = self.cleaned_data.get('address', ''),
                experience  = self.cleaned_data.get('experience', 0),
                hourly_rate = self.cleaned_data.get('hourly_rate', 200),
                bio         = self.cleaned_data.get('bio', ''),
                status      = 'pending',
            )
        return user


# ──────────────────────────────────────────────
#  USER PROFILE UPDATE FORM
# ──────────────────────────────────────────────
class UserProfileForm(forms.ModelForm):
    class Meta:
        model  = UserProfile
        fields = ['phone', 'address', 'city', 'avatar']
        widgets = {
            'address': forms.Textarea(attrs={'rows': 2}),
        }


# ──────────────────────────────────────────────
#  WORKER PROFILE UPDATE FORM
# ──────────────────────────────────────────────
class WorkerProfileForm(forms.ModelForm):
    class Meta:
        model  = WorkerProfile
        fields = ['phone', 'city', 'address', 'skills', 'experience', 'hourly_rate', 'bio', 'avatar', 'is_available']
        widgets = {
            'address': forms.Textarea(attrs={'rows': 2}),
            'bio':     forms.Textarea(attrs={'rows': 3}),
            'skills':  forms.CheckboxSelectMultiple(),
        }


# ──────────────────────────────────────────────
#  SERVICE FORM (worker adds a service)
# ──────────────────────────────────────────────
class ServiceForm(forms.ModelForm):
    class Meta:
        model  = Service
        fields = ['category', 'title', 'description', 'price', 'duration', 'image']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }


# ──────────────────────────────────────────────
#  BOOKING FORM (customer books a service)
# ──────────────────────────────────────────────
class BookingForm(forms.ModelForm):
    booking_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'}),
        help_text='Select the date for the service'
    )
    booking_time = forms.TimeField(
        widget=forms.TimeInput(attrs={'type': 'time'}),
        help_text='Select the preferred time'
    )

    class Meta:
        model  = Booking
        fields = ['booking_date', 'booking_time', 'address', 'notes']
        widgets = {
            'address': forms.Textarea(attrs={'rows': 2}),
            'notes':   forms.Textarea(attrs={'rows': 2, 'placeholder': 'Any special instructions…'}),
        }


# ──────────────────────────────────────────────
#  REVIEW FORM
# ──────────────────────────────────────────────
class ReviewForm(forms.ModelForm):
    rating = forms.ChoiceField(
        choices=[(i, f'{"⭐" * i} ({i}/5)') for i in range(1, 6)],
        widget=forms.RadioSelect
    )

    class Meta:
        model  = Review
        fields = ['rating', 'comment']
        widgets = {
            'comment': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Share your experience…'}),
        }
