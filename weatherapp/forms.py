from django import forms

class ContinentForm(forms.Form):
    """Formulario para seleccionar continente"""
    CONTINENT_CHOICES = [
        ('Africa', 'Africa'),
        ('Americas', 'Americas'),
        ('Asia', 'Asia'),
        ('Europe', 'Europe'),
        ('Oceania', 'Oceania'),
    ]
    
    continent = forms.ChoiceField(
        choices=CONTINENT_CHOICES,
        label='Select a Continent',
        widget=forms.Select(attrs={'class': 'form-control'})
    )
