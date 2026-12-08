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

class AsesorForm(forms.Form):
    OPCIONES_JUEGO = [
        ('shooter', 'Shooter Competitivo (Valorant, CS2)'),
        ('rpg', 'RPG / Gráficos (Cyberpunk, The Witcher 3)'),
        ('estrategia', 'Estrategia / Simulación'),
    ]
    OPCIONES_FORMATO = [
        ('sobremesa', 'Sobremesa (Mayor rendimiento)'),
        ('portatil', 'Portátil (Movilidad)'),
    ]
    tipo_juego = forms.ChoiceField(choices=OPCIONES_JUEGO, label="¿Qué tipo de juegos te gustan más?")
    presupuesto = forms.DecimalField(max_digits=10, decimal_places=2, label="¿Cuál es tu presupuesto máximo? ($)")
    formato = forms.ChoiceField(choices=OPCIONES_FORMATO, label="¿Prefieres sobremesa o portátil?")        