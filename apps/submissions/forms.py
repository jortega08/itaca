from django import forms

from apps.destinations.models import Destination
from apps.places.models import Category

from .models import BusinessSubmission


class BusinessSubmissionForm(forms.ModelForm):
    class Meta:
        model = BusinessSubmission
        fields = (
            "destination",
            "business_name",
            "submission_type",
            "category",
            "contact_person",
            "contact_role",
            "phone",
            "whatsapp_number",
            "email",
            "address",
            "neighborhood_or_sector",
            "short_description",
            "description",
            "services_text",
            "price_range",
            "opening_hours",
            "website_url",
            "instagram_url",
            "facebook_url",
            "latitude",
            "longitude",
        )
        labels = {
            "destination": "Destino",
            "business_name": "Nombre del negocio, lugar o experiencia",
            "submission_type": "Tipo de solicitud",
            "category": "Categoria sugerida",
            "contact_person": "Persona de contacto",
            "contact_role": "Rol o cargo",
            "phone": "Telefono",
            "whatsapp_number": "WhatsApp",
            "email": "Correo electronico",
            "address": "Direccion",
            "neighborhood_or_sector": "Barrio, vereda, sector o zona",
            "short_description": "Descripcion corta",
            "description": "Descripcion amplia",
            "services_text": "Servicios o caracteristicas",
            "price_range": "Referencia de precios",
            "opening_hours": "Horarios",
            "website_url": "Sitio web",
            "instagram_url": "Instagram",
            "facebook_url": "Facebook",
            "latitude": "Latitud",
            "longitude": "Longitud",
        }
        help_texts = {
            "destination": "Selecciona el destino donde esta ubicado el negocio o actividad.",
            "category": "Opcional. El equipo de Itaca puede ajustarla durante la revision.",
            "short_description": "Una frase breve para entender la propuesta.",
            "services_text": "Ejemplo: parqueadero, Wi-Fi, piscina, comida tipica, guia local.",
            "latitude": "Opcional. Usa coordenadas solo si las conoces.",
            "longitude": "Opcional. Puedes dejar redes sociales y coordenadas vacias si no aplican.",
        }
        widgets = {
            "description": forms.Textarea(attrs={"rows": 5}),
            "services_text": forms.Textarea(attrs={"rows": 4}),
            "opening_hours": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, fixed_destination=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fixed_destination = fixed_destination
        self.fields["destination"].queryset = Destination.objects.filter(is_active=True).order_by(
            "name",
            "department",
        )
        self.fields["category"].queryset = Category.objects.filter(is_active=True).order_by("name")
        self.fields["category"].required = False

        for name, field in self.fields.items():
            field.widget.attrs.setdefault("class", self._get_widget_class(field))
            if name not in {"destination", "submission_type", "category"}:
                field.widget.attrs.setdefault("placeholder", self._get_placeholder(name))

        if fixed_destination:
            self.fields["destination"].queryset = Destination.objects.filter(
                pk=fixed_destination.pk,
                is_active=True,
            )
            self.fields["destination"].initial = fixed_destination
            self.fields["destination"].required = False
            self.fields["destination"].disabled = True
            self.fields["destination"].widget = forms.HiddenInput()

    def clean_destination(self):
        if self.fixed_destination:
            return self.fixed_destination

        destination = self.cleaned_data.get("destination")
        if not destination:
            raise forms.ValidationError("Selecciona un destino activo.")

        if not destination.is_active:
            raise forms.ValidationError("Selecciona un destino activo.")

        return destination

    def clean(self):
        cleaned_data = super().clean()
        if not any(
            cleaned_data.get(field_name)
            for field_name in ("phone", "whatsapp_number", "email")
        ):
            raise forms.ValidationError(
                "Indica al menos un canal de contacto: telefono, WhatsApp o correo."
            )
        return cleaned_data

    def _get_widget_class(self, field):
        base = (
            "mt-2 w-full rounded-md border border-forest/20 bg-white px-4 text-sm "
            "text-ink outline-none transition focus:border-forest focus:ring-2 "
            "focus:ring-forest/20"
        )
        if isinstance(field.widget, forms.Textarea):
            return f"{base} py-3"
        return f"{base} min-h-12"

    def _get_placeholder(self, name):
        placeholders = {
            "business_name": "Ej. Restaurante local, finca, experiencia o alojamiento",
            "contact_person": "Nombre de quien envia la solicitud",
            "contact_role": "Propietario, administrador, operador...",
            "phone": "+57 300 000 0000",
            "whatsapp_number": "+57 300 000 0000",
            "email": "correo@ejemplo.com",
            "address": "Direccion o referencia del lugar",
            "neighborhood_or_sector": "Centro, vereda, sector rural...",
            "short_description": "Cuenta en pocas palabras que ofrece",
            "description": "Describe la historia, propuesta y experiencia para visitantes",
            "services_text": "Lista servicios, caracteristicas o diferenciales",
            "price_range": "Consultar, desde $30.000, entrada libre...",
            "opening_hours": "Horarios de atencion o disponibilidad",
            "website_url": "https://...",
            "instagram_url": "https://www.instagram.com/...",
            "facebook_url": "https://www.facebook.com/...",
            "latitude": "4.609710",
            "longitude": "-72.929160",
        }
        return placeholders.get(name, "")
