from django import forms

class Data_Bases_Forms(forms.Form):
    previous_file = forms.FileField(
        label = 'Razão - Mês anterior',
        widget = forms.FileInput(
            attrs = {
                'class' : 'input-arquivo',
                'accept' : '.csv, .xlsx'
            }
        )
    )

    current_file = forms.FileField(
        label = 'Razão - Mês atual',
        widget = forms.FileInput(
            attrs = {
                'class' : 'input-arquivo',
                'accept' : '.csv, .xlsx'
            }
        )
    )

    taxa_adm = forms.DecimalField(
        label="Taxa Administrativa (%)",
        min_value=0,
        max_value=100,
        initial=10.00,
        widget=forms.NumberInput(
            attrs={
                'class': 'input-taxa',
                'placeholder': 'Ex: 10.50'
            }
        )
    )