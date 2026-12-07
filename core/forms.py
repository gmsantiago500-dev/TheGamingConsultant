from django import forms
from .models import Venta, LineaVenta

class VentaForm(forms.ModelForm):
    class Meta:
        model = Venta
        fields = ['cliente']

class LineaVentaForm(forms.ModelForm):
    class Meta:
        model = LineaVenta
        fields = ['producto', 'cantidad']