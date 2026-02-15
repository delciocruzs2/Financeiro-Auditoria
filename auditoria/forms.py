from django import forms

class Data_Bases_Forms(forms.Form):
    """
    Form used to request data_base files for auditing.
    This form is invoked by the Data_Bases_View to collect the previous
    and current period files, along with the administrative fee (taxa_adm).
    """

    # Form previous
    previous_file = forms.FileField(
        label = 'Razão - Mês anterior',
        widget = forms.FileInput(
            attrs = {
                'class' : 'input-arquivo',
                'accept' : '.csv, .xlsx'
            }
        )
    )

    # Form current
    current_file = forms.FileField(
        label = 'Razão - Mês atual',
        widget = forms.FileInput(
            attrs = {
                'class' : 'input-arquivo',
                'accept' : '.csv, .xlsx'
            }
        )
    )

    # Form tax
    tax_adm = forms.DecimalField(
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